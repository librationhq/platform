*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory and scratchpad paths) are written as `~` / `<user>` in this copy — a person-data class by shape (records door 4537, B4); nothing else differs from what the agent wrote.*

# MAKER 4503: P-1b, the stranger's CLI names a malformed checkpoint row and reads on

**Worker 4503 · Claude Opus 5.5 · maker · 2026-09-24 (UTC clock read at writing)**

## Tip, branch and commit
- **Built on `a20742df22123758c9722ce1326dc178d84c2356`.** I verified it with `git fetch origin claude/p2b-imprint-equality-4499` and then `git rev-parse origin/claude/p2b-imprint-equality-4499`, which printed `a20742df22123758c9722ce1326dc178d84c2356`.
- **Worktree:** `~/Work/.libration-platform-worktrees/p1b-4503`, on branch `claude/p1b-cli-row-continue-4503`.
- **Commit:** **`096edf1d720224137f1bf916a71220f438263a97`**. It is one commit over `a20742df`.
- **Pushed.** `git ls-remote origin refs/heads/claude/p1b-cli-row-continue-4503` printed `096edf1d720224137f1bf916a71220f438263a97	refs/heads/claude/p1b-cli-row-continue-4503`. I opened no pull request.
- **Trailers.** `git log -1 --format=%B | git interpret-trailers --parse` printed:
  ```
  Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
  Co-Authored-By: Claude Fable 5.1 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
  ```

## Files changed (`git diff --numstat a20742df HEAD`; line count and sha256 of the blob at HEAD, first 16 hex)
| file | + | − | lines | sha256 |
|---|---|---|---|---|
| `verifier/verify_libration_export.py` | 72 | 26 | 467 | `7c5dfb3ea7005b45` |
| `packages/spine/proof/verify.py` | 72 | 16 | 400 | `ee075a71af5f79b3` |
| `packages/spine/proof/export.py` | 8 | 2 | 169 | `14a7c9901b654912` |
| `packages/spine/tests/test_third_party_verifier.py` | 159 | 1 | 685 | `badffe27bab60f3c` |
| `verifier/EXPORT_FORMAT.md` | 25 | 0 | 377 | `db8a317970aa8774` |
| `verifier/README.md` | 4 | 0 | 106 | `8f1da50d4865f330` |
- **Total:** 6 files, +340 / −45.
- **Founder's marks:** no deleted line carries ⌁ or ⚑. The count from `git diff a20742df HEAD | grep '^-' | grep -c -e '⌁' -e '⚑'` was 0.

## Item 1: what "malformed checkpoint row" meant on a20742df
**How I measured it.** The script is `scratchpad/4503/enumerate.py`, run as `python3 enumerate.py <worktree>`.
- **The bundle.** I built it offline, with no database. It has 2 events on one card, `card_merkle` leaves, and one good checkpoint. The token comes from a local test TSA, made with `test_proof_verify._generate_local_tsa` and signed with `store/anchor.py`'s `local_tsa_signer(make_query(checkpoint_digest(root, 1, 2)))`. All ids are fictional.
- **What each class was driven through.** Each malformed row is a copy of the good row with one defect. It is run twice: first beside the good row, then alone. Each run goes through the CLI (a subprocess) and through the in-tree path (`verify_export(read_export(path))`, where any raise is recorded).
- **Full output:** `scratchpad/4503/enumerate-a20742df.out`. The table below is condensed from it. It shows the verdict with the row beside a good one, then with the row alone.

| row class | CLI on a20742df | in-tree on a20742df | before the cure |
|---|---|---|---|
| row not an object (string, null) | UNUSABLE (TypeError) both | **RAISES** TypeError (`read_export`) | both refused, nothing named |
| `root_hash` missing | UNUSABLE (KeyError) | **RAISES** KeyError (`read_export`) | both refused |
| `root_hash` not base64 | UNUSABLE (binascii Error) | **RAISES** (`read_export`) | both refused |
| `root_hash` a number | UNUSABLE (TypeError) | **RAISES** TypeError | both refused |
| `root_hash` null | GREEN / RED [merkle] | GREEN / RED [merkle] | agree; row silently ignored |
| `root_hash` wrong length (16 bytes) | GREEN / RED [merkle] | same | agree; not malformed (over no card's root) |
| `tsa1_ref` missing | UNUSABLE (KeyError) | **RAISES** KeyError from `verify_export` itself (uncaught) | both refused |
| `tsa1_ref` null *(door's bundle (c))* | **UNUSABLE** | GREEN, named `[timestamp]` / RED [timestamp] | **DIVERGE** |
| `tsa1_ref` not base64 | **UNUSABLE** | GREEN named / RED [timestamp] | **DIVERGE** |
| `tsa1_ref` a number | **UNUSABLE** | GREEN named / RED [timestamp] | **DIVERGE** |
| `tsa1_ref` decodable garbage | GREEN named / RED [timestamp] | same | agree (P-1); not malformed |
| `seq_from` missing, `seq_to` null | **UNUSABLE** | GREEN named `[merkle]` / RED [merkle] | **DIVERGE** |
| `seq_from` `"not-a-number"` | **UNUSABLE** | GREEN named / RED [timestamp] | **DIVERGE** |
| `seq_from` its own value as `"1"` or `1.0` | **GREEN, anchored ON the bad row** (int() coercion), alone too | GREEN named `[timestamp]` / **RED [timestamp]** alone | **DIVERGE** (CLI GREEN vs in-tree RED) |
| `seq_from` −1, `seq_to` 2**64 | **UNUSABLE** (out of range) | GREEN named / RED [timestamp] | **DIVERGE** |
| `seq_from` `true` | GREEN (read as 1) | GREEN (`True.to_bytes`) | agree; left as it is |
| `checkpoint_id` missing, or `5` | named `#0`, or `5` | same | agree; a name only |
| no checkpoint rows | RED [merkle] | RED [merkle] | agree |

**Not malformed classes:**
- **Row order.** P-1 made every verdict independent of order, and P-1's both-orders witnesses cover it.
- **An "unknown" `checkpoint_id`.** It is a transport name only; any value, or none, is named as-is or as `#i`.

**Reachable by one INSERT.** Migration `0002` defines `tsa1_ref` as nullable `text`, the seqs as `bigint NOT NULL` and `root_hash` as `bytea NOT NULL`. So a NULL token, any non-base64 token text, and a negative seq can each be inserted in a single row. On a20742df each of those made every export of the campus UNUSABLE in the CLI.

## Item 2: the cure (the same rule set in both verifiers)
**The row reader.** The CLI's `row_defect(c)` and the in-tree's `_defect(cp)` ask the same questions, in the same order, and answer in the same words:
```
not a dict → "[row] not a JSON object"
for k in root_hash, tsa1_ref, seq_from, seq_to:
    None → "[k] null" | "[k] missing"
    root_hash/tsa1_ref: strict base64 (validate=True) else "[k] not base64"
        (in-tree: root_hash must be bytes, i.e. read_export decoded it)
    seq: isinstance(v, int) else "[k] not an integer";  0 <= v < 2**64 else "[k] out of range"
```
**What each verifier does with a row.**
- **A malformed row is named.** It gets the line `malformed: checkpoint row #I (checkpoint K) [field] defect`. The `(checkpoint K)` part appears only when the row is an object that carries an id. The line comes right after the verdict's first line.
- **Rows with no root to read are set aside.** A `[row]` or `[root_hash]` defect leaves no root, so the row can lie over no card's root.
- **A malformed row whose root reads stays in the list.** Over a card's root it fails exactly as the in-tree verifier already failed it: `unverified: checkpoint K [merkle]` when a seq is missing or null, `[timestamp]` otherwise. So it is named twice: once for what is wrong with the row, and once under the card. The existing P-1 assertions stay untouched.
- **The verdict is any-verifies over the readable rows.** If no readable row anchors a card, the verdict is RED [timestamp], or RED [merkle] "no signed seq range" when every row over the root lacks one. That second branch is the in-tree's existing message, now mirrored in the CLI.
- **All rows malformed.** If there are rows but not one is readable, the CLI raises `ValueError("no checkpoint row can be read — row #0 …; row #1 …")`. That becomes a one-line UNUSABLE, exit 2. The in-tree verifier returns `failed_layer="unusable"` with the same sentence.
- **No rows at all.** Unchanged: RED [merkle] in both.

**In-tree changes, and why.** On a20742df the in-tree path raised on four classes:
- a row that is not an object;
- a `root_hash` that is missing, not base64 or not a string (`read_export` refused the whole file);
- a missing `tsa1_ref` (an uncaught KeyError in `verify_export`).

The CLI now reads on past these rows, so for the two to agree:
- `read_export` leaves an undecodable checkpoint `root_hash`, or a non-object row, as it came;
- `verify_export` names it and reads on.

The in-tree token decode is now strict. That keeps a whitespace-wrapped token from verifying in-tree while the CLI refuses it. The in-tree's existing per-row rules (strict seq type, name-and-continue) are unchanged in outcome. Its try/except now reads from `_defect`, so there is one source of truth.

**Output after the cure.** `enumerate-cured.out`, run on the cure before commit: all 45 shapes (the good row alone, 22 classes × {beside good, alone}, and no rows) give the same verdict kind and lines in both verifiers.

## Item 3: docs
- **`EXPORT_FORMAT.md`** gains an appended section, `## Added 2026-09-24, later — a malformed checkpoint row is named, and the rest is read`. It is one paragraph and says exactly what the CLI now does:
  - the classes and the order they are checked in;
  - the line shape and the defect words;
  - the double naming over a card's root;
  - all rows malformed → UNUSABLE; no rows → unchanged;
  - `int()` coercion retired;
  - JSON `true`/`false` still read as 1/0.

  No earlier text was edited. Its UNUSABLE sentences are superseded by the new section, which says so.
- **`README.md`** gains one sentence: a third line kind, `malformed: checkpoint row #<n> …`. The tool reads on past such a row, and only a bundle with no readable checkpoint row is unusable.
- **Docstrings.** One short P-1b paragraph each in the CLI header and in `proof/verify.py`. `read_export`'s docstring notes the checkpoint-row exception.

## Item 4: witnesses (in `test_third_party_verifier.py`, beside the F-1 witness, which is unchanged)
**The three new tests:**
- **(a) `test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones`.** A NULL-token row, which is the door's bundle (c), placed at #0 and then at #1 beside the good row.
  - The CLI is GREEN, and its first line equals the first line for the good row alone.
  - `malformed: checkpoint row #N (checkpoint BAD_ID) [tsa1_ref] null` is present.
  - The good row's `anchored:` line is present.
  - The in-tree verifier's (kind, lines) equal the CLI's.
- **(b) `test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE`.** All 17 classes in `MALFORMED`, each inserted first beside the good row. It checks a whole table: GREEN, exactly the expected `malformed:` line, and in-tree == CLI.
- **(c) `test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both`.**
  - Each class alone, plus two malformed rows together: the CLI gives UNUSABLE on one line naming every row, and the in-tree verifier gives `unusable` naming every row.
  - No rows: RED [merkle] in both.
- **(d)** is inside (a), (b) and (c). The verdicts are compared as (kind, lines after the first). The first lines word the HEAD note differently by design, and they did so before this unit.

**Red first, before the cure was written** (product files at a20742df, new tests added): `Ran 19 tests in 21.203s` / `FAILED (failures=3)`. The three failures are the three new tests. For example, (a) failed with `AssertionError: 'UNUSABLE' != 'GREEN' : row #0: one malformed row denied the stranger the bundle: ('UNUSABLE', 'UNUSABLE: the bundle cannot be read (ValueError: a checkpoint carries no RFC-3161 token)', ())`. Output: `scratchpad/4503/red-tpv.out`.

**Red again after the commit, by reverting the cure** (`git checkout a20742df -- verifier/verify_libration_export.py packages/spine/proof/verify.py packages/spine/proof/export.py`, run, then `git checkout HEAD -- …`):
```
Ran 19 tests in 21.308s
FAILED (failures=3)
FAIL: test_a_MALFORMED_row_beside_a_good_one_is_NAMED_and_the_verdict_is_the_good_ones
FAIL: test_a_MALFORMED_row_of_EVERY_class_is_NAMED_and_both_verifiers_AGREE
FAIL: test_a_bundle_whose_EVERY_row_is_MALFORMED_is_UNUSABLE_in_both
```
Afterwards `git status --porcelain` printed nothing. Output: `scratchpad/4503/red-reverted.out`.

**Green on the cure.** One module per process, `SPINE_TEST_WORKER=4503`, container `spine-intake-test-pg-4503`. Outputs are in `scratchpad/4503/green/`. The cure's bytes are identical to commit `096edf1d`; the run happened just before committing.
```
test_third_party_verifier   Ran 19 tests in 21.486s  OK
test_proof_verify           Ran 14 tests in 19.089s  OK
test_tsa_charter            Ran 6 tests in 1.466s    OK
test_suite_integrity        Ran 6 tests in 23.800s   OK
test_proof_export           Ran 2 tests in 15.823s   OK
test_console_ledger         Ran 9 tests in 16.432s   OK
test_walk_join              Ran 1 test in 15.568s    OK
test_full_loop_rehearsal    Ran 1 test in 16.699s    OK
test_human_act_actor        Ran 10 tests in 16.041s  OK
```
- **Why the last five were run.** They are the modules that exercise `read_export` and `verify_export`, which this unit changed.
- **Why the tenancy guard was not run.** No SQL statement was added or edited.
- **Container.** Removed with `docker rm -f -v spine-intake-test-pg-4503`. Afterwards `docker ps -a --filter name=spine-intake-test-pg-4503 -q` listed none. My offline temp directories (`w4503-*`, 4 of them) were removed too.

## Item 5: sabotage
- **What I changed.** In the CLI only, I made the whole-bundle abort come back: `if defect: raise ValueError(f"checkpoint row #{i} {defect}")` right after `row_defect(c)`.
- **Result:**
  ```
  Ran 19 tests in 21.015s
  FAILED (failures=3)
  ```
  - (a) and (b) failed with `'UNUSABLE' != 'GREEN'`.
  - (c) failed as well. The aborting line names only the first row and drops its id, so for every leg except the two `[row]` classes `all(n in cli[1] …)` became False.
- **Restored** with `git checkout HEAD -- verifier/verify_libration_export.py`. Afterwards `git status --porcelain` printed nothing (`porcelain= 0`). Output: `scratchpad/4503/sabotage.out`.

## Item 6: landing check
`python3 evals/check_landing.py --base a20742df --head HEAD` printed:
```
check_landing: base a20742df  head HEAD  1 commit(s)  6 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 096edf1 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 340 added line(s) in 6 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
```

## Beyond the brief (each one needed for "agree on every row class")
1. **The in-tree `read_export` and `verify_export` changed** (item 2 says why). This is a new `failed_layer` value, `unusable`. `verify_export` returns it and never raises for a row defect, so any caller that checks `.ok` holds safely.
2. **The CLI no longer coerces a seq with `int()`.** The in-tree verifier was the stricter one and refused `"1"` and `1.0`, where the CLI anchored on them. `EXPORT_FORMAT`'s permissive-coercion sentence (older section) is superseded by the new section, which says so.
3. **A null `root_hash` is now a malformed row**, named `[root_hash] null`. Both verifiers used to ignore it silently. The only verdict that moves is a bundle where every row has a null root: RED [merkle] becomes UNUSABLE, in both.
4. **The CLI gained the in-tree's RED [merkle] "no signed seq range" branch**, for a card whose only rows over its root lack a seq.
5. **Two `ponytail:` marks**, one per verifier. The one-line UNUSABLE names every malformed row. Upgrade path: cap it at the first few plus a count if a bundle ever carries thousands.

## Not done, and why
- **JSON `true`/`false` as a seq still read as 1/0 in both.** Both verifiers agreed on this, and the brief limits in-tree changes to the alignment. The new doc paragraph says so explicitly. It is harmless, because the signed digest refuses any range the authority did not sign.
- **I added no separate witness in `test_proof_verify.py`.** The in-tree verifier is driven on the same bundle files in (a), (b) and (c). No existing assertion in any file was changed, weakened, skipped or deleted.
- **The public mirror** (`github.com/librationhq/libration-export-verifier`, door 4483 A5) is not synced. It is outside this repository and needs network access.
- **Commit attribution.** The trailers are exactly the brief's block, including `Co-Authored-By: Claude Fable 5.1`. This session's harness reminder asked for `Co-Authored-By: Claude Opus 5.5 (1M context)`. I did not add that line, because the brief fixed the block "EXACTLY". The orchestrator may want to note that the commit was written by Opus 5.5.

## Problems outside the unit
- **The CLI header still says a skeptic audits "~300 lines".** The file is 467 lines; it was 421 before this unit. This is old drift.
- **Line references into `verify_libration_export.py` in other docs may have moved.** I checked none outside the two verifier docs.
- **A malformed row that claims the good row's `checkpoint_id` gets the same name as the anchoring row** in the `unverified:`/`anchored:` lines. The `malformed:` line tells them apart by position. This comes from P-1, which treats `checkpoint_id` as a name only.
- **Door 4483 A2** (P-1 × U11e-b seal coupling) is untouched by this unit. If U11e-c's organ ever branches on `failed_layer` rather than `.ok`, it will meet the new `unusable` value.

## Revert
- **Before landing:** do not land `claude/p1b-cli-row-continue-4503`.
- **After landing:** `git revert --no-edit 096edf1d720224137f1bf916a71220f438263a97` on a fresh branch. This commit is its only commit.

## Walls
- **Hold-close and sealed files.** I read no `sheets/`, lane, `DOSSIER`, `ANSWERS`, `.env` or vault path. I edited no sealed file.
- **Data and network.** Fictional ids only. No network beyond git.
- **Scope.** I wrote only in my worktree, `scratchpad/4503/` and this report. I touched only my own container, and it is removed. No pkill, no `&` chains. I spawned no agents.

Cost: this worker only, about 240k tokens.
