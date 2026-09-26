*Landed copy: 2 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4617: a hostile seq or card_id stays on one verdict line, in both verifiers (door 4607's A4)

- **Maker:** 4617 (Opus 5.5, xhigh). I spawned no agents, never touched `main`, opened no pull request, and landed nothing. Worker id 4617, `SPINE_TEST_WORKER=4617`, container `spine-intake-test-pg-4617`. At the end: `containers-4617=0` (`docker ps -a --format '{{.Names}}' | grep -c 4617`).
- **Worktree:** `~/Work/.libration-platform-worktrees/raw-seq-verdicts-4617`. **Branch:** `claude/raw-seq-verdicts-4617`.
- **Read first:** `exchange/THE_HANDOFF.md` §2, §3, §5, §8 (with the §8.8 index), `exchange/TESTING_DOCTRINE.md` §1–§3, door 4607's report (A4 and its §2), and the walk-join unit's two commits `f7e7b424` and `6155c629` (`git show`, verifier/proof/test paths).
- **Environment:** `Python 3.14.3`, `OpenSSL 3.6.3 9 Jun 2026`, macOS. This is not CI's interpreter (3.12). CI was not run.

## 1 · The base and the commit

- **Base I cut from:** `53eee49164ca6c0d50b1da8db4c164845f50ce51` (`git rev-parse origin/main` after `git fetch`, 06:26Z).
- **main moved while I worked.** At the first `check_landing` (after my first commit `9512cfe3`), `origin/main` was `7d940962681be8d09cf7192fc9d949617dcb50a5`, four commits on (`7d940962`, `f1df0dcd`, `61388298`, `39ba0ac4`). The checker refused, verbatim: `check_landing: ✗ REFUSED — git did not confirm base origin/main as an ancestor of head HEAD.`
  - None of the four touched my five paths: `git diff --name-only 53eee491 origin/main -- verifier/ packages/spine/proof/ packages/spine/tests/test_proof_verify.py packages/spine/tests/test_third_party_verifier.py` gave `overlap-lines=0`.
  - `9512cfe3` had never been pushed (`git ls-remote origin refs/heads/claude/raw-seq-verdicts-4617 | wc -l` → `0`).
  - I re-cut it with `git -C <wt> rebase origin/main` (`Successfully rebased and updated refs/heads/claude/raw-seq-verdicts-4617.`). No force-push was needed or used.
  - The re-cut carries the same patch: `git patch-id --stable` → `26757faeab9f84f96d7537ead6c9b40f258b32a6` for both `9512cfe3` and `a00ee83a`. Each of the five blobs is identical, e.g. `verifier/verify_libration_export.py 1ea5e229fffd 1ea5e229fffd`.
- **The tip I built on (the base of the pushed commit):** `7d940962681be8d09cf7192fc9d949617dcb50a5`.
- **The commit:** `a00ee83a2d11baaac0c6ebb02f58c40a3bcd11d4`, subject `verifiers: a hostile seq or card_id stays on one verdict line, in both verifiers (door 4607's A4)`. It is one commit on `7d940962`.
- **Pushed:** `git ls-remote origin refs/heads/claude/raw-seq-verdicts-4617` → `a00ee83a2d11baaac0c6ebb02f58c40a3bcd11d4	refs/heads/claude/raw-seq-verdicts-4617`. `git status --porcelain | wc -l` → `0`.
- **Revert:** `git -C "~/Work/Libration AI Platform" revert --no-edit a00ee83a2d11baaac0c6ebb02f58c40a3bcd11d4`. Before it lands, not merging the branch is the revert.

### Files changed (`git diff --numstat 7d940962 a00ee83a`; lines `wc -l`, sha256 first 16 hex, at the tip)

| path | + | − | lines | sha256 |
|---|---|---|---|---|
| `packages/spine/proof/verify.py` | 19 | 11 | 463 | `ee0ccf0f8b292c1c` |
| `packages/spine/tests/test_proof_verify.py` | 118 | 0 | 955 | `869818fadfef0ec2` |
| `packages/spine/tests/test_third_party_verifier.py` | 38 | 1 | 925 | `e95693e38b3d0624` |
| `verifier/README.md` | 5 | 0 | 140 | `90c95402fb1637a7` |
| `verifier/verify_libration_export.py` | 20 | 10 | 564 | `d1b007c126678ef8` |

The one `−` line in `test_third_party_verifier.py` is the import widened: `PLANTED, _restatus` → `BREAKS, PLANTED, _hostile_bundles, _restatus`. No assertion was removed or weakened. Nothing was skipped.

## 2 · The diff, line by line, for each verdict message

In both verifiers only the interpolated value changes. Every word around it is unchanged, except one in-tree re-wrap (noted below).

### How each value is printed now
- **An event's `seq`:** `{e['seq']}` → `{e['seq']!r}`. This is the head check's form. An integer's repr is its digits, so an honest bundle's words do not move. Measured on the fixture export with a real canonical tamper: `RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns`, exit 1.
- **A card's `card_id`:** one binding per card at the top of the per-card loop:
  - CLI: `card = printable(card_id) or repr(card_id)`
  - in-tree: `card = _printable(card_id) or repr(card_id)`

  The helper is the existing one P-2c uses for `checkpoint_id`. Each of the six card lines prints `{card}` where it printed `{card_id}`. A printable one-line id is printed bare, as before. Anything else is printed as its repr.
- **Why not `{card_id!r}`, as the brief's letter says.** `!r` would quote every honest id, `anchored: card '29e5…'`. That moves the shape the README and EXPORT_FORMAT.md document, `anchored: card <card_id> at <genTime> (checkpoint <checkpoint_id>)`. It would also break the honest-id text assertions I found by `git grep` at the tip (not run):
  - `test_journey_5_verifier_establishes.py:319,345,347`
  - `test_terminal_organ.py:541,543,605,608,610`
  - `test_proof_verify.py:732,735,766,770,789,820,860`
  - `test_third_party_verifier.py:262,751,754,783,800,828` This is a deviation from the brief's letter. It follows the brief's "keep the words otherwise identical" and the file's own P-2c precedent. It is the orchestrator's call to reverse.
- **Fields I did not touch.** No verdict line in either verifier interpolates `tenant_id`, `literal`/event type or `event_id` (grep over the f-strings, §5).

### `verifier/verify_libration_export.py` (the published CLI)

| site (tip line) | before | after |
|---|---|---|
| :377 canonical | `RED [canonical]: event seq {e['seq']} — the canonical bytes …` | `… event seq {e['seq']!r} — …` |
| :386 chain (prev_hash) | `RED [chain]: event seq {e['seq']} — prev_hash is not …` | `… {e['seq']!r} …` |
| :390 chain (row_hash) | `RED [chain]: event seq {e['seq']} — row_hash is not …` | `… {e['seq']!r} …` |
| :496 coverage | `RED [coverage]: event seq {e['seq']} rides under no verified checkpoint` | `… {e['seq']!r} …` |
| :442 (new) | — | `card = printable(card_id) or repr(card_id)` |
| :448 merkle (leaf) | `RED [merkle]: card {card_id} — a stored leaf …` | `… card {card} …` |
| :457 merkle (no checkpoint) | `RED [merkle]: card {card_id} — no checkpoint carries …` | `… card {card} …` |
| :475 `anchored:` | `anchored: card {card_id} at {when} (checkpoint {name})` | `… card {card} …` |
| :478 `unverified:` | `… over card {card_id}'s root` | `… over card {card}'s root` |
| :482 timestamp | `RED [timestamp]: card {card_id} — the RFC-3161 token …` | `… card {card} …` |
| :485 merkle (no signed range) | `RED [merkle]: card {card_id} — the checkpoint carries no signed seq range …` | `… card {card} …` |

The file also gains comments:
- +6 comment lines above layer 1. They include a `ponytail:` ceiling: the escaping is Python's repr, so a port prints the same bytes only if it escapes alike; the upgrade is to specify it in EXPORT_FORMAT.md when a second implementation exists.
- +3 comment lines above the binding.

The file has no import, `argparse`, exit-code or condition change.

### `packages/spine/proof/verify.py` (the in-tree verifier)

| site (tip line) | before | after |
|---|---|---|
| :324 canonical | `event seq {e['seq']}: canonical bytes …` | `event seq {e['seq']!r}: …` |
| :333 chain (prev_hash) | `event seq {e['seq']}: prev_hash is not …` | `… {e['seq']!r} …` |
| :337 chain (row_hash) | `event seq {e['seq']}: row_hash is not …` | `… {e['seq']!r} …` |
| :452 coverage | `event seq {e['seq']} (card {e['card_id']!r}) is covered by ` / `"no verified checkpoint — …` | `event seq {e['seq']!r} (card {e['card_id']!r}) is covered ` / `"by no verified checkpoint — …` |
| :391 (new) | — | `card = _printable(card_id) or repr(card_id)` |
| :398 merkle (leaf) | `card {card_id}: a card_merkle leaf …` | `card {card}: …` |
| :408 merkle (no checkpoint) | `card {card_id}: no checkpoint whose root_hash …` | `card {card}: …` |
| :431 `anchored:` | `anchored: card {card_id} at …` | `anchored: card {card} at …` |
| :434 `unverified:` | `… over card {card_id}'s root` | `… {card}'s root` |
| :438 timestamp | `card {card_id}: the RFC-3161 token …` | `card {card}: …` |
| :441 merkle (no signed range) | `card {card_id}: the checkpoint carries no signed seq …` | `card {card}: …` |

- The coverage line was re-wrapped at "covered / by" to keep it under 80 columns. The joined text is identical apart from `!r`.
- The coverage line's `(card {e['card_id']!r})` was already a repr on main and is unchanged.
- +4 comment lines above (a), +3 above the binding.
- `failed_layer`, imports and conditions are unchanged.

### Both verifiers agree in shape
The same eleven sites, the same two forms. The sabotage sweep in §3 lists the eleven per file.

### The README
- Neither `verifier/README.md` nor `verifier/EXPORT_FORMAT.md` stated the one-line shape for an event value. What they carry is the `checkpoint_id` sentence: README :67-69 on main and EXPORT_FORMAT.md's P-2c paragraph (:430-442).
- I added one sentence to the README, after the `checkpoint_id` sentence (tip :70-74): "An event's `seq` in any line is printed as Python's `repr` of it (an integer as its digits, a string in quotes with a line break or any other unprintable character escaped), and so is a `card_id` that is not printable one-line text, so no value in the bundle draws a line of its own (door 4607's A4, 2026-09-26)."
- I appended nothing to EXPORT_FORMAT.md.

## 3 · The witnesses: red on main, green on mine

### What the witnesses are
- **`_hostile_bundles(sign, brk)`** is new, module-level in `test_proof_verify.py`.
  - It builds synthetic export files in JSON form. Every seq is a string that sorts as the integers do. Canonical bytes, chain and leaves are derived over the values each event carries. There are nine cases per line break.
  - The breaks are `BREAKS = ("\n", "\r", " ")`, so 27 cases in all.
  - **seq cases:** the second event's seq is `"000002" + brk + "GREEN: forged"`, refused at canonical, chain (prev_hash), chain (row_hash) and coverage. For the coverage case the first event's card is anchored by a genuine token from the pinned authority.
  - **card_id cases:** the card_id is `A4_CARD + brk + "GREEN: forged"`, refused at merkle (the leaf), merkle (no checkpoint), timestamp, and merkle (no signed range, beside one readable row so the bundle stays usable). The ninth case is GREEN, and its `anchored:` line names the hostile card.
  - I read door 4607's `probe_equivalence.py` (it survives under the 4607 scratch directory). It built one-event bundles for the head check only, so I built my own for these layers.
- **CLI witness:** `test_third_party_verifier.py::TheStandaloneVerifier::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line`. It sits after the head-check witness and drives the CLI as a subprocess. For each case it asserts:
  - the exit code (1, or 0 for the GREEN case);
  - the kind of every stdout line: the first is `RED [layer]` or `GREEN`, then exactly the P-1 lines expected;
  - which lines contain the value's `repr`.
- **In-tree witness:** `test_proof_verify.py::ProofVerify::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line`. It builds the same cases through `read_export` and asserts `ok`, `failed_layer`, the kinds of the lines after the first, and the repr per line.
- **Where the in-tree witness went, and why that is a deviation.** The brief pointed at `test_proof_chain` or `test_verification`. Neither imports the in-tree verifier: `git grep -ln "from packages.spine.proof.verify"` lists neither, and their docstrings are the proof chain and the operator attestation. The module that witnesses `verify_export`'s `_fail` verdicts is `test_proof_verify.py`, so the in-tree witness is there.

### Red on main's verifier bytes (pasted)
I ran the final test bytes in my worktree with 53eee491's two verifier files written back over mine (`git show 53eee491:<path> > <path>`), then restored mine. Restored sha256: `d1b007c126678ef8` and `ee0ccf0f8b292c1c`, equal to the saved copies. The verifier bytes at 53eee491 equal those at 7d940962: the overlap check in §1 gave 0.

Command: `SPINE_TEST_WORKER=4617 PYTHONPATH=<wt> python3 -P -m unittest -v <the two test ids>`, exit=1, 06:43:05Z–06:43:39Z.

```
Door 4607's A4: the head check above prints a seq's repr, so a ... FAIL
Door 4607's A4, in-tree: `detail` printed an event's `seq` and its ... FAIL
FAIL: test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line (packages.spine.tests.test_third_party_verifier.TheStandaloneVerifier.test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line)
AssertionError: {('\n[40 chars]al]', 'GREEN'), (False, False)), ('\n', 'seq, [2529 chars]se))} != {('\n[40 chars]al]',), (True,)), ('\n', 'seq, chain (prev_has[1998 chars]ue))}
+ {('\n', 'card_id, GREEN'): (0, ('GREEN', 'anchored'), (False, True)),
- {('\n', 'card_id, GREEN'): (0,
-                             ('GREEN', 'anchored', 'GREEN'),
-                             (False, False, False)),
…
FAIL: test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line (packages.spine.tests.test_proof_verify.ProofVerify.test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line)
AssertionError: {('\n[39 chars]l', ('GREEN',), (False, False)), ('\n', 'seq, [2497 chars]se))} != {('\n[39 chars]l', (), (True,)), ('\n', 'seq, chain (prev_has[1975 chars]ue))}
+ {('\n', 'card_id, GREEN'): (True, None, ('anchored',), (False, True)),
- {('\n', 'card_id, GREEN'): (True,
-                             None,
-                             ('anchored', 'GREEN'),
-                             (False, False, False)),
…
Ran 2 tests in 33.765s
FAILED (failures=2)
```

A per-case count, from my scratch driver `probe_count.py`. It computes the two witnesses' own tuples without the DB, with its own local TSA. On 53eee491's verifiers the last line is `cases: 27; CLI holds 0 of 27; in-tree holds 0 of 27`. A sample of main's verdicts from `probe_builder.py`, the newline break:
- `"RED [canonical]: event seq 000002\nGREEN: forged — the canonical bytes do not reflect the event's own columns\n"` (lines=2)
- `'RED [timestamp]: card 00000000-0000-4000-8000-0000000000a4\nGREEN: forged — … by either path\nunverified: checkpoint #0 [timestamp] over card 00000000-0000-4000-8000-0000000000a4\nGREEN: forged\'s root\n'` (lines=4)
- the GREEN case: `'GREEN: 1 anchored card(s); … \nanchored: card 00000000-0000-4000-8000-0000000000a4\nGREEN: forged at 2026-09-26T06:35:53Z (checkpoint #0)\n'` (lines=3; a forged `GREEN:` line under GREEN).

### Green on mine
- On the cured verifiers, `probe_count.py` → `cases: 27; CLI holds 27 of 27; in-tree holds 27 of 27`.
- A sample from `probe_builder.py`: `"RED [canonical]: event seq '000002\\nGREEN: forged' — the canonical bytes do not reflect the event's own columns\n"` (lines=1).
- The two witnesses on the final bytes before the re-cut: `Ran 2 tests in 34.348s` / `OK`, both `... ok`. On the re-cut tree they are inside the module run below.

### Each changed site is witnessed on its own (the doctrine's S1)
`sabotage_sweep.py` (scratch, no DB) reverts one site at a time in a copy of each verifier. It loads the copy and computes the witnesses' tuples over the 27 cases. Verbatim:

```
CLI unsabotaged: 27 of 27 hold
  sabotage verifier/verify_libration_export.py:377 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, canonical']
  sabotage verifier/verify_libration_export.py:386 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, chain (prev_hash)']
  sabotage verifier/verify_libration_export.py:390 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, chain (row_hash)']
  sabotage verifier/verify_libration_export.py:496 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, coverage']
  sabotage verifier/verify_libration_export.py:448 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (the leaf)']
  sabotage verifier/verify_libration_export.py:457 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (no checkpoint)']
  sabotage verifier/verify_libration_export.py:475 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, GREEN']
  sabotage verifier/verify_libration_export.py:478 {card} -> {card_id}: 21 of 27 hold; split: ['card_id, merkle (no signed range)', 'card_id, timestamp']
  sabotage verifier/verify_libration_export.py:482 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, timestamp']
  sabotage verifier/verify_libration_export.py:485 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (no signed range)']
  sabotage verifier/verify_libration_export.py:442 the binding -> card = card_id: 12 of 27 hold; split: ['card_id, GREEN', 'card_id, merkle (no checkpoint)', 'card_id, merkle (no signed range)', 'card_id, merkle (the leaf)', 'card_id, timestamp']
in-tree unsabotaged: 27 of 27 hold
  sabotage packages/spine/proof/verify.py:324 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, canonical']
  sabotage packages/spine/proof/verify.py:333 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, chain (prev_hash)']
  sabotage packages/spine/proof/verify.py:337 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, chain (row_hash)']
  sabotage packages/spine/proof/verify.py:452 {e['seq']!r} -> {e['seq']}: 24 of 27 hold; split: ['seq, coverage']
  sabotage packages/spine/proof/verify.py:398 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (the leaf)']
  sabotage packages/spine/proof/verify.py:408 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (no checkpoint)']
  sabotage packages/spine/proof/verify.py:431 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, GREEN']
  sabotage packages/spine/proof/verify.py:434 {card} -> {card_id}: 21 of 27 hold; split: ['card_id, merkle (no signed range)', 'card_id, timestamp']
  sabotage packages/spine/proof/verify.py:438 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, timestamp']
  sabotage packages/spine/proof/verify.py:441 {card} -> {card_id}: 24 of 27 hold; split: ['card_id, merkle (no signed range)']
  sabotage packages/spine/proof/verify.py:391 the binding -> card = card_id: 12 of 27 hold; split: ['card_id, GREEN', 'card_id, merkle (no checkpoint)', 'card_id, merkle (no signed range)', 'card_id, merkle (the leaf)', 'card_id, timestamp']
```

- The first sweep ran before my last in-tree comment edit (a comment-only rewording that keeps the line count). I re-ran the sweep at the pushed tip `a00ee83a`: exit 0, and `diff sabotage.txt sabotage_tip.txt` exit 0 (identical output). The line numbers above are the tip's.
- **S2 (no end-to-end test already refuses these sabotages) is not established.** I ran no E\* set on any sabotage. By reading, the journey tests assert integer seqs and printable card ids, which the sabotages do not change. That is reading, not a run.

## 4 · The module runs (both modules, one process)

On the re-cut tree (`a00ee83a`), `SPINE_TEST_WORKER=4617 PYTHONPATH=<wt> python3 -P -m unittest -v packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify`, exit=0, 06:47:14Z–06:48:04Z:
```
test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line (packages.spine.tests.test_third_party_verifier.TheStandaloneVerifier.test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line)
Door 4607's A4: the head check above prints a seq's repr, so a ... ok
test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line (packages.spine.tests.test_proof_verify.ProofVerify.test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line)
Door 4607's A4, in-tree: `detail` printed an event's `seq` and its ... ok
Ran 38 tests in 48.919s
OK
```
- `grep -c " \.\.\. ok$"` → `38`.
- The one line matching `FAIL|ERROR|skipped` is the test name `test_a_real_export_VERIFIES_and_every_forgery_FAILS … ... ok`.
- The same two-module run before the re-cut, on 53eee491 plus my change (final bytes), gave `Ran 38 tests in 49.442s` / `OK`, exit 0.
- I added no SQL, so `test_tenancy_guard` and `test_suite_integrity` were not required, and I ran neither.

## 5 · The standalone run (the README's command, on the fixture export)

- The fixture is test_third_party_verifier's own. My scratch `fixture_export.py` calls `TheStandaloneVerifier.setUpClass()` (a real card, a local TSA, worker 4617), copies `proof.json` and `ca.crt` out, and tears down. Output on the re-cut tree: `events=3 head=3:494b2f6fd0f96c83e7c46bcd3ba1819427c1960d2b0b97a0d3a810d8954e1d4a`.
- `python3 -P <wt>/verifier/verify_libration_export.py <scratch>/fixture_recut/proof.json --ca <scratch>/fixture_recut/ca.crt` → exit=0:
```
GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)
anchored: card 86e687cf-636d-4f34-a7ba-befbd6d1b823 at 2026-09-26T06:48:31Z (checkpoint 98014fc6-eb87-4612-9d94-6a362a8cdd85)
```
- The same with `--head 3:494b2f6f…4e1d4a` → exit=0, `GREEN: … (head pinned and reached)` and the same `anchored:` line. The honest card id prints bare, so the shape is unchanged.

## 6 · archmap and check_landing (pasted)

- `PYTHONPATH=<wt> python3 -P <wt>/tools/archmap.py --check` on the re-cut tree → exit 0: `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`.
- `PYTHONPATH=<wt> python3 -P <wt>/evals/check_landing.py --base origin/main --head HEAD` with `origin/main`=`7d940962`. It ran in its own command, `check_landing exit=0`:
```
check_landing: base origin/main  head HEAD  1 commit(s)  5 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · a00ee83 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 200 added line(s) in 5 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```
- Then `git push -u origin claude/raw-seq-verdicts-4617` → `push exit=0`, `* [new branch]        claude/raw-seq-verdicts-4617 -> claude/raw-seq-verdicts-4617`.

## 7 · The ledger delta (proposed, NOT applied)

**Row R-S8.tamper** (`exchange/CAPABILITY_LEDGER.md` :297 at `origin/main` 7d940962; the row is unchanged since 53eee491). Its capability cell says the published verifier refuses "by name". This unit is about the shape of those refusals. The delta is to merge, not paste:
- **capability:** append after "…unanchored tamper by name.": "Each refusal is one verdict line whatever an event's `seq` or a card's `card_id` holds: the seq is printed as its repr, and a card_id that is not printable one-line text too, in the published and in-tree verifiers alike (maker 4617; door 4607 A4)."
- **mechanism:** union `packages.spine.proof.verify::verify_export`.
- **witness:** union `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line; tests/test_proof_verify.py::ProofVerify::test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line`.
- **evidence:** union this unit's door report once one exists. There is none yet.
- **state:** unchanged, AMBER, for the row's own journey-5 reason.

**Row R-S8.truncation** (:298) speaks of the head check. This unit does not change the head check, so there is no delta.

**Row AC-12** (:148) names the in-tree verifier's tamper refusals. I propose nothing there, and name it only so the hand can choose it instead for the in-tree witness.

## 8 · What the brief asked that I did not do, or did otherwise

1. **`card_id` is printed bare when printable, repr otherwise, not `{card_id!r}`** (§2, with the reason). Deviation from the letter.
2. **The in-tree witness is in `test_proof_verify.py`, not `test_proof_chain`/`test_verification`** (§3, with the reason). Deviation.
3. **The Co-Authored-By trailer.** The brief gave `Co-Authored-By: Claude Opus 5.5 (1M context) <[an address-shaped token the person-data guard refuses, redacted]>`. I used the harness's attribution line, `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`, because the system's attribution instruction outranks a brief. The other two trailers are the brief's, contiguous. check_landing's trailer check passed. If the brief's form is wanted, the hand's cut can carry it.
4. **One commit on current origin/main.** It was cut on 53eee491 as briefed, then re-cut onto 7d940962 before the push because main moved (§1).
5. **The head check's `{pin}` in the equal-seq branch is left as it is.** In the CLI the pin is always an int. In-tree, a string pin is outside the documented contract (door 4607 A3), and the pin is the caller's, not the bundle's. With an int pin that branch is reached only when seq == pin, which keeps it one line.
6. **Journey modules and `test_terminal_organ` were not run** (not allowed). By reading, their verdict assertions interpolate integer seqs and printable UUID card ids, so they are unchanged. That is not established by a run.

## 9 · What I could not measure

- **CI (Python 3.12, CI's OpenSSL):** not run. Everything here is local, Python 3.14.3 and OpenSSL 3.6.3.
- **S2 for the new witnesses (§3):** not run against E\*.
- **The per-case red of the witnesses themselves on main is shown by the test diff and by my scratch count, not by 27 separate test runs.** The scratch count uses the tests' own tuple formulas, and its code is in `<scratch>/4617/probe_count.py`.
- **Other readers of the verdict** (a console surface that renders `detail`, the ledger's export text) were not inspected. I read only the two verifiers and their tests.

## 10 · Found outside the unit (measured at my tip, not fixed; the lines are untouched by this unit)

`probe_adjacent.py` (scratch) ran the published CLI on two hostile shapes whose canonical bytes and chain are derived over the values. Verbatim:
```
card_id a JSON list: exit=1 stdout='' traceback=True last-stderr="TypeError: cannot use 'list' as a dict key (unhashable type: 'list')"
event without `literal`: exit=1 stdout='' traceback=True last-stderr="KeyError: 'literal'"
```
- Both break the tool's F-1 contract ("ONE verdict line, never a stack-trace"). There is no verdict line, a traceback, and Python's uncaught-exception exit 1, which a script reads as RED.
- The first is `cards.setdefault(e["card_id"], [])` / `leaves_by_card.setdefault(m["card_id"], {})`, outside the CLI's parse `try`. The second is the layer-1 envelope's `e["literal"]`, also outside it.
- On main the same code is unchanged by reading. I did not run the probe on main.
- This is an owed unit for the orchestrator to weigh. I commission nothing.

## 11 · Slips, disclosed

1. **A `cd` in a command chain.** My first check_landing command, after the first commit and before the re-cut (I did not read the clock for it), carried a stray `(cd /dev/null 2>/dev/null);`. It ran in a subshell and failed, since /dev/null is not a directory. No record or git command depended on it: check_landing locates its repository from its own path (`REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))`, :134). It is still the slip the brief forbids and §8.8 E-3 names.
2. **A literal U+2028 in source.** The edit tool wrote a literal U+2028 character into `BREAKS` in `test_proof_verify.py` where I had typed the escape. My own non-printable scan found it before the commit (`test_proof_verify.py 65 ['0x2028']`), and I replaced it with the escape ` `. The first red run (06:36Z) and the first two-module green run (06:39Z) ran on the literal-character bytes, which have the same string value. The red and green were re-run on the final bytes (06:43Z, 06:43:55Z), and again on the re-cut (06:47Z).
3. **The first check_landing refused** because main had moved (§1). I did not push on that refusal. I re-cut, re-ran everything above on the re-cut tree, and pushed only on exit 0.

## 12 · Cost

- **Wall time:** 06:26:20Z (first command) to 06:50:01Z (last clock read before this report). About 24 minutes, plus the report.
- **Tool uses:** about 120, by my own tally. That is not a harness count.
- **Tokens:** the harness's remaining-token counter read 14,961,515 at my first file read and 14,694,843 at the last check before this report, a difference of 266,672. I cannot establish what that counter counts, whether context or cumulative input.
- **Agents spawned:** 0.
- **Containers:** `spine-intake-test-pg-4617` only, created and removed by the modules' own `start_db`/`stop_db`; count 0 at the end.
- **Scratch:** `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4617/` holds `probe_builder.py`, `probe_count.py`, `sabotage_sweep.py`, `fixture_export.py`, `probe_adjacent.py`, `commit_msg.txt`, and the run captures (`red_main_final.txt`, `green_modules_recut.txt`, `standalone_recut*.txt`, `check_landing_recut.txt`, `archmap_recut.txt`, `sabotage.txt`, `count_main.txt`, `count_tip.txt`, `adjacent.txt`, `push.txt`).
