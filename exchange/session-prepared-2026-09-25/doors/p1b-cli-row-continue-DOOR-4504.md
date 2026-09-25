# DOOR 4504: P-1b, the stranger's CLI names a malformed checkpoint row and continues

**Worker 4504 · Claude Opus 5.5 · door (checker), ruling 89 · 2026-09-24 17:48 IST (12:18 UTC, read with `date` at writing)**
I built none of this unit. I spawned no agents. My scratch is `scratchpad/4504/`: the scripts `enum4504.py`, `inject4504.py`, `explain4504.py`, `drive_worker4504.py`, `sabotage4504.py` and `run_modules.sh`, each with its `.out` files.

## 0. The commit pinned
- `git fetch origin`, then `git rev-parse origin/claude/p1b-cli-row-continue-4503` printed **`096edf1d720224137f1bf916a71220f438263a97`**. That is the pin, so I did not stop. Re-read at the end: still the same.
- `git log --format='%H %P %s' -1 096edf1d` shows the parent is **`a20742df22123758c9722ce1326dc178d84c2356`**. I reviewed exactly `git diff a20742df..096edf1d`: 6 files, +340/−45.
- **The brief's description of the parent does not match the remote.** `origin/claude/base-p12-2026-09-24` is at **`af40ddbc`** (P-2), not a20742df. `a20742df` is the tip of `origin/claude/p2b-imprint-equality-4499`, and it is a child of af40ddbc. The pin and its parent are exactly as the brief states, so this is not a STOP. I record it for the landing (see A9).
- **Worktree.** I made `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4504` at 096edf1d. Scratch states inside it were reverted each time. It was removed with `git worktree remove` (rc=0), and `git worktree list | grep -c door-4504` then printed 0.
- **Container.** `spine-intake-test-pg-4504` was removed after every run. The final `docker ps -a --filter name=spine-intake-test-pg-4504 -q | wc -l` printed 0.
- **Scratch commits.** I made none. The U11e stack was built with `cherry-pick --no-commit` on a detached HEAD. No branch was created.

## 1. The verdict in brief
**SAFE. Nothing blocks.**

**The cure does what it claims.** On a20742df, one INSERT under migration 0002 (a NULL token, token text that is not base64, or a negative seq) made the stranger's CLI refuse every export of the campus as UNUSABLE. That happened even on the exact bundle the U11e-c terminal organ sealed; I drove this on the DB (D1).

On 096edf1d:
- Both verifiers name each malformed row, read on, and decide by any-verifies.
- A malformed row can never anchor a card.
- Only a bundle whose rows are all malformed is UNUSABLE / `unusable`.
- On every row-level shape I tried, both verifiers give the same verdict kind and the same lines: the maker's 46 and my 88, including 10,000 rows. The exceptions are whole-file shapes, which both still refuse, as before.

**Witnesses.**
- The three new tests fail first when the cure is reverted (`FAILED (failures=3)`) and pass on the cure.
- All six of my sabotages turned the tests red.
- The nine named modules are green.
- On a scratch stack (a20742df, plus the U11e chain, plus 096edf1d), ten modules are green, including the terminal organ, walk_join and the rehearsal.

**Checker.** `check_landing` is clean on all five checks.

**Two findings deserve attention; both are advisory.**
- **A1.** Once P-1b lands over U11e-c, the seal's `_checkpoint_over` still decodes tokens leniently while both verifiers now decode strictly. So the seal can name a whitespace-wrapped copy row that the same beat's verdict calls `unverified`, and that the CLI calls `malformed`. No verdict, seal, anchor or refusal changes: before the cure the seal named the same row and the CLI said UNUSABLE.
- **A2.** A newline inside `checkpoint_id` injects forged verdict lines. This dates from P-1. P-1b widens it, and makes the UNUSABLE verdict span more than one line.

## Item 1. The enumeration: COVERED
**The maker's `enumerate.py`, re-run by me on both commits.** I ran it as copied, from `scratchpad/4504/enumerate-maker.py`. I then removed the two `w4503-*` temp dirs my run created, after checking their timestamps against `date`.
```
diff <(sed TIME 4503/enumerate-a20742df.out) <(sed TIME 4504/enum-maker-a20742df.out) && echo IDENTICAL-to-maker-a20742df
IDENTICAL-to-maker-a20742df
diff <(sed TIME 4503/enumerate-cured.out) <(sed TIME 4504/enum-maker-096edf1d.out) && echo IDENTICAL-to-maker-cured
IDENTICAL-to-maker-cured
```
- **Before and after, by verdict kind** (my tabulation of those two outputs): `shapes: 46 cure kinds agree CLI==in-tree: 46`.
- **The 17 test classes.** They are the 22 script classes minus the five that are not malformed: `root_hash` of the wrong length, decodable garbage, `seq_from true`, `checkpoint_id` missing, `checkpoint_id` an int. All 17 match `MALFORMED` in `test_third_party_verifier.py:77-102`.
- **The three one-INSERT denials, confirmed on a20742df.** Each shape is the malformed row beside a good one.
```
## tsa1_ref null — bad+good
  CLI    : exit 2 | UNUSABLE: the bundle cannot be read (ValueError: a checkpoint carries no RFC-3161 token)
  in-tree: ok=True layer=None | 1 anchored card(s); ... / unverified: checkp…
## tsa1_ref not base64 — bad+good
  CLI    : exit 2 | UNUSABLE: the bundle cannot be read (Error: Only base64 data is allowed)
  in-tree: ok=True layer=None | ...
## seq_from negative — bad+good
  CLI    : exit 2 | UNUSABLE: the bundle cannot be read (ValueError: checkpoint seq_from=-1 is out of range)
  in-tree: ok=True layer=None | ...
```
- **Schema.** `db/migrations/0002_sealed_store.sql:241-251` defines `tsa1_ref text` (nullable) and `seq_from/seq_to bigint NOT NULL`, which admits negative values. So all three are writable by a single INSERT. I reproduced them on the DB in D1 (item 2).

**Shapes the maker did not try.** These are in `enum4504.py`. Each ran beside a good row, alone, and after a good row, through the CLI subprocess and through `verify_export(read_export(path))`.

| shape | a20742df CLI / in-tree | 096edf1d CLI / in-tree (every kind and every line equal) |
|---|---|---|
| huge valid range `0..2**64-1`; `seq_to 2**63` | GREEN or RED [timestamp], agree | unchanged; the row is readable and fails [timestamp] |
| `seq_from 10**30` | UNUSABLE / GREEN; alone UNUSABLE / RED [timestamp] | GREEN / GREEN, named `[seq_from] out of range`; alone UNUSABLE / UNUSABLE |
| `seq_from > seq_to` (2,1) | RED [timestamp] alone, GREEN beside | unchanged; readable, [timestamp] |
| duplicate good rows | GREEN | GREEN, one `anchored:` line |
| duplicate malformed rows, alone and beside good | UNUSABLE / RED, UNUSABLE / GREEN | UNUSABLE naming `row #0 …; row #1 …`; GREEN with two `malformed:` lines |
| extra fields (`_token`, `issued_at`, `extra`) | GREEN | GREEN; the CLI overwrites `_token` |
| unicode / RTL-override `checkpoint_id`, null token | UNUSABLE / GREEN | GREEN / GREEN, printed verbatim |
| **newline in `checkpoint_id`** | see A2 | kind and lines equal; the text is split over two or more lines (A2) |
| genuine token, wrapped at 64 columns / urlsafe alphabet / padding stripped | UNUSABLE / **GREEN** (in-tree lenient decode) | GREEN / GREEN, named `[tsa1_ref] not base64`; **alone: UNUSABLE / UNUSABLE**, where the in-tree said GREEN for the wrapped token (see A8) |
| valid base64, not DER | RED [timestamp] / RED [timestamp] | unchanged |
| row is `[]`, `5`, `true` | UNUSABLE / RAISES | GREEN / GREEN `[row] not a JSON object`; alone UNUSABLE / UNUSABLE |
| `checkpoint_id` `""`, `0`, or equal to the good id | UNUSABLE / GREEN | GREEN; `""` and `0` are omitted from the name (A3); an id equal to the good one shares its name, as the maker warned |
| `root_hash ""`, `tsa1_ref ""` | RED [merkle], RED [timestamp] | unchanged (both are valid empty base64) |
| seq NaN, Infinity; `root_hash` a list or non-ASCII; `tsa1_ref` a dict | UNUSABLE / GREEN or RAISES | GREEN / GREEN named; alone UNUSABLE / UNUSABLE |
| `checkpoints` a dict, a string | UNUSABLE / RAISES | UNUSABLE / UNUSABLE (each key or char is `[row] not a JSON object`) |
| `checkpoints` null, a number, empty dict; a 5000-digit seq | UNUSABLE / RAISES; RED [merkle] | **unchanged**: a whole-file refusal (CLI UNUSABLE, in-tree raises), not a row. My comparator printed `AGREE=False` for these three and for the newline case; both sides still refuse, as on a20742df |

**10,000 rows, all malformed** (`enum4504-096edf1d-big.out`):
```
## N7 10000 malformed rows alone (over the root)
  AGREE=True  CLI exit 2 kind='UNUSABLE' lines=1 bytes=768971 t=0.08s | in-tree kind='UNUSABLE' lines=1 t=0.02s
## N7b 10000 malformed rows alone ([root_hash] null)
  AGREE=True  CLI exit 2 kind='UNUSABLE' lines=1 bytes=778971 t=0.14s | in-tree kind='UNUSABLE' lines=1 t=0.07s
## N7c 10000 malformed rows + 1 good
  AGREE=True  CLI exit 0 kind='GREEN' lines=10002 bytes=989204 t=0.16s | in-tree kind='GREEN' lines=10002 t=0.09s
```
- The one-line UNUSABLE is **768,971 bytes** and comes back in 0.08 s. Nothing chokes on it.
- Downstream, on the combined stack, I drove 2,000 all-malformed DB rows (D3, item 2). The held card's detail was 152,920 bytes, and the whole `_terminal` output passed to `json.dumps` was 153,066 bytes. That output is logged each beat by `worker.py:1944` at a49ce80e (A7).

**Could any malformed row anchor?** No, in either verifier.
- CLI: `verifier/verify_libration_export.py:384-388` puts the row in `failed` and `continue`s, and `_token` is `None if defect` (:297).
- In-tree: `packages/spine/proof/verify.py:348-356` does the same.
- The only GREEN rows among all shapes are readable ones. `seq_from true` reads as 1 in both; this is disclosed.

## Item 2. The in-tree verifier's new behaviour and its callers: COVERED
**What changed, and what did not.**
- `read_export` (`export.py:165-168`) no longer raises on a checkpoint row.
- `verify_export` (`verify.py:247-263`) names each malformed row. It returns `_fail("unusable", …)` only when every row is malformed.
- Both still raise on container defects (`checkpoints` null or a number; a 5000-digit int) and on event or `card_merkle` defects. Those are the same whole-file refusals as before (A5).

**Every caller in the tree**, by `grep -rn verify_export|read_export|failed_layer|VerifyResult`:
- **At 096edf1d:** there is no product caller. The callers are tests only: `test_console_ledger.py:527`, `test_proof_export.py:155,166`, `test_proof_verify.py` (many), `test_full_loop_rehearsal.py:973-974,1038`, `test_walk_join.py:330-331,354` and `test_third_party_verifier.py:429`. The console route `console_api.py` serves `export_card` and verifies nothing. `web/src/console/Ledger.tsx:305` is a plain href to that route.
- **Tests that expect a raise.** The only `assertRaises` near export code is `test_proof_export.py:142`, which is `export_card`'s refusal, not `read_export`. No gate, eval or script calls either function (`git grep` over evals, scripts, tools, crucible, infra and .github found records and prose only).

**The U11e chain.**
- **701a7d00 and ec659138.** `worker.py:1231-1238` and `:1257-1264` call `verify_export(read_export(path))`, branch on `.ok`, and use `failed_layer` only as the `layer` label in `held`.
- **a49ce80e (U11e-c)** does the same at `worker.py:1308-1317`. On GREEN it also reads the `unverified:` lines that name a pending card (`:1346-1348`). An exception is caught as `VerifyResult(False, "export", …)`.
- **The `unusable` value.** It is never compared against anywhere. It appears only as a held card's `layer` string. No console, web or test code at a49ce80e reads `held[*].layer` (`git grep` for `failed_layer` and `unusable`).

**The literal cherry-pick onto a49ce80e does not apply.** a49ce80e carries none of P-1, P-2 or P-2b.
```
git checkout --detach a49ce80e && git cherry-pick --no-commit 096edf1d
CONFLICT (content): Merge conflict in verifier/README.md
CONFLICT (content): Merge conflict in verifier/verify_libration_export.py
UU packages/spine/proof/verify.py  UU packages/spine/tests/test_third_party_verifier.py  UU verifier/EXPORT_FORMAT.md  UU verifier/README.md  UU verifier/verify_libration_export.py
```
I cleaned it with `git reset -q --hard HEAD` inside my own detached scratch worktree.

**So I built the stack the landing will need** (A9): a20742df, then `git cherry-pick --no-commit 701a7d00 ec659138 a49ce80e` (it applied cleanly), then `git cherry-pick --no-commit 096edf1d` (also clean). On that tree:
- `git diff a49ce80e -- worker.py store/anchor.py test_terminal_organ.py test_worker_seams.py` is empty;
- `git diff 096edf1d -- packages/spine/proof verifier test_third_party_verifier.py` is empty.

Modules, one per process, `SPINE_TEST_WORKER=4504` (`scratchpad/4504/combined/`):
```
test_terminal_organ rc=0 Ran 9 tests in 17.604s OK
test_worker_seams rc=0 Ran 12 tests in 16.337s OK
test_living_loop rc=0 Ran 19 tests in 26.451s OK
test_walk_join rc=0 Ran 1 test in 15.172s OK
test_full_loop_rehearsal rc=0 Ran 1 test in 16.185s OK
test_third_party_verifier rc=0 Ran 19 tests in 21.568s OK
test_proof_verify rc=0 Ran 14 tests in 18.218s OK
test_proof_export rc=0 Ran 2 tests in 15.026s OK
test_drain_worker rc=0 Ran 14 tests in 17.156s OK
test_send_worker rc=0 Ran 20 tests in 15.422s OK
container removed:        0
```

**Driving the terminal organ on the DB with that stack** (`drive_worker4504.py`, `drive-combined.out`, `drive-combined-d3.out`). The script reuses `TheTerminalHolds`'s own fixtures. The campuses are fictional.

- **D1: four one-INSERT poison rows beside the card's good checkpoint.** The rows are: a null token over the root, `"not base64!"` over the root, the genuine token with `seq_from=-1`, and a null token over no root.
  ```
  D1 CLI a20742df: (2, ['UNUSABLE: the bundle cannot be read (ValueError: a checkpoint carries no RFC-3161 token)'])
  D1 CLI cured   : 0 ['GREEN: 2 anchored card(s); ...', 'malformed: checkpoint row #2 (checkpoint d375a394-…) [tsa1_ref] null', 'malformed: … #3 … [tsa1_ref] not base64', 'malformed: … #4 … [seq_from] out of range', 'malformed: … #5 … [tsa1_ref] null', 'anchored: …', 'anchored: …', "unverified: checkpoint a70a4698-… [timestamp] over card f3f9df2f-…'s root", …]
  D1 terminal    : {"resolved": 1, "held": [], "unverified": [three lines for the three rows over the root]} errors: {}
  D1 sealed names: ['1c8e5386-5aa8-4e2e-b60e-65cc4ee43fe7'] base: resolved
  ```
  Before the cure, the organ sealed a bundle that the stranger's CLI called UNUSABLE; the in-tree verifier already read on past these rows. After the cure, the CLI says GREEN on the same file. **The "seal while the CLI says UNUSABLE" divergence is gone for every class the DB can hold.**
  The row over no root (`1d49d33e…`) appears only in the CLI's `malformed:` line, never in the beat output (A6).

- **D2: a whitespace-wrapped copy of the card's genuine token, inserted as the newest row over its root.** This is A1.
  ```
  D2 wrapped row: 303d93c8-f8a9-4148-8b60-25c46b3a2bf2 | _checkpoint_over picks: 303d93c8-f8a9-4148-8b60-25c46b3a2bf2
  D2 CLI a20742df: (2, ['UNUSABLE: the bundle cannot be read (Error: Only base64 data is allowed)'])
  D2 CLI cured   : 0 ['GREEN: 2 anchored card(s); ...', 'malformed: checkpoint row #2 (checkpoint 303d93c8-…) [tsa1_ref] not base64', 'anchored: … (checkpoint 6842fff6-…)', 'anchored: … (checkpoint 2b3170b0-…)', "unverified: checkpoint 303d93c8-… [timestamp] over card a71a5fd8-…'s root"]
  D2 terminal    : {"resolved": 1, "held": [], "unverified": ["unverified: checkpoint 303d93c8-… [timestamp] over card a71a5fd8-…'s root"]} errors: {}
  D2 sealed names: ['303d93c8-f8a9-4148-8b60-25c46b3a2bf2'] == wrapped row? True
  ```

- **D3: a campus whose only checkpoint rows are 2,000 NULL-token rows over the card's root.** The chain was folded but not anchored, and I called `_terminal` directly.
  ```
  D3 held layers: [(True, 'unusable', 152920)] errors: {}
  D3 detail head: no checkpoint row can be read — row #0 (checkpoint 000744f0-…) [tsa1_ref] null; row #1 …
  D3 json.dumps(beat output) bytes: 153066
  D3 CLI cured exit/lines/bytes: 2 1 152970
  D3 CLI a20742df: 2 ['UNUSABLE: the bundle cannot be read (ValueError: a checkpoint carries no RFC-3161 token)']
  ```
  The card holds at `unusable` exactly where the CLI says UNUSABLE.

**Can U11e-c seal a bundle the CLI calls UNUSABLE, or the reverse?**
- **Not for any checkpoint-row shape.** `_defect` and `row_defect` gave the same verdict on every row shape above. In-tree `unusable` coincides with CLI row-UNUSABLE, and a non-ok verdict is a hold (`worker.py:1315`).
- **The CLI's other UNUSABLE causes** (bad event or leaf base64, missing keys, bad JSON) are raises in `read_export` or `verify_export`, which the organ holds as `export`.
- **The reverse** (the CLI says GREEN while the organ holds) would need `_checkpoint_over` to find nothing. That cannot happen when a strictly readable row verified, because a lenient decode of the same text gives the same bytes.
- **The one residue is which row the seal names (A1).** The card is sealed either way.

## Item 3. The CLI's stricter seq reading: COVERED
**Producers in the tree.** I grepped every `seq_from`/`seq_to` in `.py/.json/.sql/.ts/.tsx/.sh`:
- `store/anchor.py:176-193` writes the DB's `bigint` ints.
- `export.py:127-128` passes them through unchanged (psycopg ints), and `write_export` stores them with `json.dump`.
- The console route returns the `export_card` dict through FastAPI (ints stay ints). `Ledger.tsx:305` links to the route directly and does not re-serialize.
- The rehearsal and walk_join use `write_export`.
- **No checked-in bundle exists** (`git grep -l '"checkpoints"' -- '*.json'` found nothing).
- The only string or float seqs in the tree are the new tests (`test_third_party_verifier.py:96,99`).
- **Tokens.** The only writer is `anchor.py:182`, `base64.b64encode(...).decode("ascii")`. There is no `encodebytes` anywhere. So strict token decoding refuses nothing a producer writes.

**Which verdicts move for an older export** (from the maker's 46 shapes plus mine, a20742df → 096edf1d, for the CLI):
- **UNUSABLE → GREEN, or RED over the readable rows:** every poison row beside a good row. This is the intended cure, and it is honest.
- **GREEN → UNUSABLE, when the only row carries a numeric-string or float seq** (`seq_from numeric string — bad alone | GREEN RED [timestamp] -> UNUSABLE UNUSABLE`). Beside a good row it stays GREEN, but it now anchors on the good row, not the bad one. The token signed int ranges, so the old GREEN was cryptographically right over a non-canonical encoding. No producer writes one. The in-tree reference always refused it, and the dated section discloses the narrowing. It is honest, but it narrows what EXPORT_FORMAT's earlier paragraph told re-implementers (A8).
- **RED [merkle] → UNUSABLE (exit 1 → 2), when every row's `root_hash` is null.** Both verifiers still refuse; only the exit code and label move. This is not stated in the doc (A3).
- **Unchanged:** a producer-made export. The good-row-alone output of the maker's script hashes identically before and after: `a599ce69a84e35dca4aa2b15bfb7f71d` twice, with times masked. walk_join and the rehearsal are green on both.

## Item 4. Witnesses: COVERED
**Red first, cure reverted:** `git checkout a20742df -- verifier/verify_libration_export.py packages/spine/proof/verify.py packages/spine/proof/export.py` (output in `red-reverted.out`).
```
FAIL: test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones
FAIL: test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE
FAIL: test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both
Ran 19 tests in 23.266s
FAILED (failures=3)
AssertionError: 'UNUSABLE' != 'GREEN'
porcelain after restore: []
```

**Green on 096edf1d**, the nine modules one per process, `SPINE_TEST_WORKER=4504` (`green-096edf1d/`):
```
test_third_party_verifier rc=0 Ran 19 tests in 23.741s OK
test_proof_verify rc=0 Ran 14 tests in 19.164s OK
test_tsa_charter rc=0 Ran 6 tests in 1.476s OK
test_suite_integrity rc=0 Ran 6 tests in 24.358s OK
test_proof_export rc=0 Ran 2 tests in 15.876s OK
test_console_ledger rc=0 Ran 9 tests in 16.537s OK
test_walk_join rc=0 Ran 1 test in 15.898s OK
test_full_loop_rehearsal rc=0 Ran 1 test in 16.665s OK
test_human_act_actor rc=0 Ran 10 tests in 15.954s OK
container removed:        0
```

**Sabotage.** Each was one text replacement asserted to hit exactly once, then `test_third_party_verifier` in its own process, then `git checkout HEAD --` (`sabotage4504.py`, `sabotage-S*.out`). Every one printed `porcelain after restore: ''`.

| sabotage | result |
|---|---|
| S1: the CLI's whole-bundle abort restored (the maker's) | `FAILED (failures=3)`: (a), (b), (c) |
| S2: the in-tree token strictness removed (`if k == "tsa1_ref":` becomes `if False:`) | `FAILED (failures=2)`: (b), (c) |
| S3: the CLI's `int()` coercion of a string or float seq restored | `FAILED (failures=2)`: (b), (c) |
| S5: the in-tree all-malformed → `unusable` branch removed | `FAILED (failures=1)`: (c) |
| S6: the CLI drops every malformed row (no double naming over a root) | `FAILED (failures=2)`: (a), (b) |
| S7: the CLI names no malformed row | `FAILED (failures=2)`: (a), (b) |

**What each new test asserts** (`test_third_party_verifier.py:437-516`):
- **(a)** asserts `cli[0] == "GREEN"`, the exact `malformed: checkpoint row #{at} (checkpoint BAD_ID) [tsa1_ref] null` line, the good row's `anchored:` lines, and `(tree kind, tree lines) == (cli kind, cli lines)`, at both positions.
- **(b)** asserts for each of the 17 classes `("GREEN", [the exact malformed line with its defect words], True)`. The `True` means in-tree (kind, lines) == CLI (kind, lines).
- **(c)** asserts, for each class alone and for two rows together, `("UNUSABLE", 0 extra lines, every named row in the CLI's line, "UNUSABLE" in-tree, every named row in the in-tree detail)`. It also asserts that no rows at all gives `("RED [merkle]", "RED [merkle]")`.

**Existing tests.** No existing assertion changed. The only `-` line in the test diff is the import that was widened.

## Item 5. Docs: COVERED (three imprecisions, advisory)
**`EXPORT_FORMAT.md`:** a new dated section at :354-377. It was appended: +25/−0, with no earlier line edited.
- **Matches the code:** the classes and their order; the defect words; `true`/`false` read as 1/0; the double naming over a root; `[merkle]` when a seq is missing or null; no rows is RED [merkle]; `int()` retired.
- **Imprecise (A3):**
  - :376-377, "Before this change, any one malformed row made the whole bundle UNUSABLE". That is false for `root_hash: null`, which a20742df skipped silently (RED [merkle] alone, GREEN beside). It is also false for the numeric string and float, which were coerced and anchored; the section's own previous sentence says so. The null-root verdict move is not stated.
  - :367, "omits `(checkpoint …)` when the row carries no id". The code omits it for any falsy id (`if k`), so `""` and `0` are omitted too (measured, N9 and N9b).
  - :372, "on one line": this breaks when the id contains a newline (A2).

**`README.md:42-44`:** "only a bundle with no readable checkpoint row is unusable". This is too broad in both directions:
- a bundle with zero rows has no readable row, but is RED [merkle];
- a bundle with a corrupt event base64 is UNUSABLE even though its rows are readable.

It is true of checkpoint rows, which is its context (A4).

**Docstrings.** The CLI header :70-76 and `verify.py` :64-74 describe the code. The `read_export` docstring is accurate.

## Item 6. The deterministic checker and the walls: COVERED
**`python3 evals/check_landing.py --base a20742df --head 096edf1d`**, run in the worktree at 096edf1d:
```
check_landing: base a20742df  head 096edf1d  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 096edf1 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 340 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
rc=0
```

**Other checks:**
- **Marks.** `git diff a20742df 096edf1d | grep '^-' | grep -c -e '⌁' -e '⚑'` printed `0`; on added lines it also printed `0`.
- **Person-data.** My own grep of added lines for email or phone shapes printed nothing. The ids are fictional uuids.
- **Never-open and sealed.** The touched paths are the six named above. None matches the never-open set or `SEALED` (`tools/session.py:108-121`, 12 entries); `1_Vision.md` and `CAMPAIGN_CONTRACT.md` are untouched too.
- **I opened no never-open path.**

**The `ponytail:` comments** (`verify.py:260-261`, CLI :300-303): each names a real ceiling and an upgrade path. The CLI's "ONE verdict line" is false only under A2. Advisory.

## BLOCKING
**None.**

## Advisory
- **A1. Once P-1b lands over U11e-c, the seal can name a row both verifiers call malformed.** Measured in D2 on the combined stack.
  - `worker._checkpoint_over` decodes each candidate leniently (`worker.py:1216` at a49ce80e: `der = base64.b64decode(token)`). Its docstring (:1189) promises "Each candidate is checked as the verifier checks it". P-1b makes both verifiers decode strictly (`verify.py:176-180`, CLI :122-126).
  - So a whitespace-wrapped copy of the card's genuine token, inserted as the newest row over its root, is the checkpoint `card.proof_finalized` names (`303d93c8…`). The same beat's verdict reports it `unverified: … [timestamp]`, and the stranger's CLI reports it `malformed: … [tsa1_ref] not base64`.
  - No verdict, seal, anchor or refusal moves. Before the cure the seal named the same row, and the CLI refused the whole bundle, which was worse. The token's DER is genuine.
  - It needs INSERT on `spine.checkpoints`. This has the same class as door 4483 A2 and door 4481 A1: the pointer is misleading, the resolution is legitimate.
  - **Cure:** `base64.b64decode(token, validate=True)` in `_checkpoint_over`, plus a `test_terminal_organ` witness for this case. It belongs on whichever of U11e-c and P-1b lands second, which on the stated order is P-1b's landing branch. Until then, the docstring sentence at :1189 is false for this input.
- **A2. A `checkpoint_id` containing a newline forges verdict lines.**
  - **It dates from P-1.** Reproduced on a20742df: a readable junk-token row over the root prints `unverified: checkpoint x` / `anchored: card CARD at 2001-01-01T00:00:00Z (checkpoint forged)` / … even under a `RED [timestamp]` first line (`inject4504.out`).
  - **P-1b widens it.** Any malformed row anywhere in the list now prints its id. The forged `anchored:` line lands before the genuine one under GREEN. The UNUSABLE verdict becomes multi-line (exit 2 still), which contradicts CLI :67 "UNUSABLE stays one line", :300 "ONE verdict line" and EXPORT_FORMAT :372 "on one line".
  - The first line and the exit code stay honest. It cannot be reached from the DB (`checkpoint_id` is `uuid`).
  - **Cure:** render ids with `repr`, or treat a non-printable id as `[checkpoint_id]` malformed, in both verifiers.
- **A3. `EXPORT_FORMAT.md` precision:**
  - :376-377 overstates what came before: `root_hash` null was skipped silently, and the numeric string and float were coerced.
  - The null-root move (RED [merkle] exit 1 → UNUSABLE exit 2) is unstated.
  - :367 "carries no id" should read "carries no id, or a falsy one (`""`, `0`)".
- **A4. `README.md:42-44` is too broad.** Scope it to checkpoint rows: zero rows is RED [merkle]; other parse faults are still UNUSABLE with readable rows.
- **A5. The "no longer raise" framing is too wide.**
  - The brief's "`read_export`/`verify_export` no longer raise" is broader than the code. They no longer raise on a checkpoint row; they still raise on container and event defects (N12 and N13), as before. U11e-c catches those as an `export` hold.
  - The `VerifyResult` docstring (`verify.py:107-108`) still lists five layers, without `truncation` or `unusable`. The field comment at :114-115 has them.
- **A6. A malformed row over no card's root is silent in the beat output.** It is named only in the CLI (D1 `1d49d33e…`). The organ surfaces only `unverified:` lines (`worker.py:1346-1348`). Such a row was ignored in-tree before, so this is not a regression. Surfacing `malformed:` lines would finish door 4481 A2's "a stray row is never silent".
- **A7. Size.**
  - 10,000 all-malformed rows give a 768,971-byte UNUSABLE line. 2,000 DB rows give a 152,920-byte held detail per pending card, logged every beat (`worker.py:1944`).
  - It needs a campus whose rows are ALL malformed. The ponytail notes name the cap.
  - 10,000 malformed rows plus a good one give 10,002 lines (989 KB) under GREEN, in 0.16 s.
- **A8. Narrowings a re-implementer must read.**
  - `EXPORT_FORMAT.md:147-154` (the old section) told third-party verifiers to "match the coercion too". A bundle whose only row carries `"1"` or `1.0` moves CLI GREEN → UNUSABLE.
  - The in-tree verifier moves GREEN → `unusable` on a bundle whose only token is base64 wrapped with whitespace (N6 alone).
  - Both are disclosed (the dated section; the `verify.py` header's "A token is now decoded strictly"), and no producer writes either shape (`anchor.py:182`; the seq grep in item 3). They are honest.
- **A9. Landing shape.**
  - The unit's parent is P-2b's branch (`origin/claude/p2b-imprint-equality-4499`), not `base-p12` (at af40ddbc).
  - The U11e chain (701a7d00, ec659138, a49ce80e) sits on d6693095 and carries none of P-1, P-2 or P-2b. The literal pick of 096edf1d onto a49ce80e conflicts in 5 files, but a20742df + the U11e chain + 096edf1d applies cleanly and is green (item 2).
  - `origin/main` is at `bd1f50a9`, two commits past 829dc8de. Its 26 changed files share no path with 829dc8de..096edf1d.
- **A10. Leftovers the maker disclosed.**
  - The CLI header's "~300 lines" (:8 and :49; the file is 467 lines).
  - A malformed row that copies the good row's `checkpoint_id` shares its name in `unverified:`/`anchored:` lines.
  - The commit trailer says `Co-Authored-By: Claude Fable 5.1` though an Opus 5.5 maker wrote it (disclosed).

## Could not verify
- **Real-authority tokens.** I did not drive a real authority's tokens (for example, Sectigo's ESS-fallback path) with malformed rows; I used only the local test TSA. This unit does not touch `verify_token`/`_verify_rfc3161`.
- **Python version.** Everything ran on python 3.14.3 and OpenSSL 3.6.3, not CI's Python 3.12. The int-string digit limit behind N12 has existed since 3.11; I did not run it on 3.12.
- **The full oracle, the shards and `scripts/land.sh`** were not run (the never-line). Landing onto current `main` (bd1f50a9) was not run; I checked only that the file sets are disjoint.
- **The pre-cure hold on D3.** I did not measure which layer the combined stack held D3's campus at before the cure. By reading the code it is a hold either way: RED at `merkle` or `timestamp` in-tree.
- **The public mirror** (`librationhq/libration-export-verifier`) was not checked: it needs the network.

Cost: this worker only, about 265k tokens.

SAFE
