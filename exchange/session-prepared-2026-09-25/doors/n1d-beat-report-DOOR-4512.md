# DOOR 4512: N1d — a refused beat keeps its counts; a mid-loop refusal hides no earlier card's anchor; the terminal names its own refusal

*Door (checker) 4512. I built none of this unit. Ruling 89 charter: one non-builder review; only BEHAVIOUR or SECURITY defects block. Written 2026-09-24 ~14:35 UTC (from `date -u` at 14:33 UTC).*

## 0. The commit pinned

- The commit: `9968470eeeba913e8b256500f32f7a276d3bc5e2` on `claude/n1d-beat-report-4509`, parent `bd48f85c`.
- Remote tip, after `git fetch origin`, at the start (14:17 UTC) and again at the end: `git rev-parse origin/claude/n1d-beat-report-4509` → `9968470eeeba913e8b256500f32f7a276d3bc5e2` both times. It matches the pin.
- Diff reviewed: `git diff bd48f85c..9968470e`, three files, `3 files changed, 178 insertions(+), 29 deletions(-)`:
  - `packages/spine/worker.py`;
  - `packages/spine/tests/test_worker_seams.py`;
  - `packages/spine/tests/test_terminal_organ.py`.
- `worker.py` at the pin: sha256 begins `a76a23bc52fa958e`. This matches the maker's table.
- **`origin/main` moved during this review.** It was `6a4ff229` at 14:17 UTC. The shared repo's reflog shows `b20f6ade … fetch -q origin: fast-forward` at 19:50:51 +0530 (14:20:51 UTC), fetched by another session, not by me.
  - `6a4ff229..b20f6ade` holds 8 commits (P-1 to P-2c, the proof chain, plus their evidence). They touch `packages/spine/store/anchor.py` and `packages/spine/tests/test_proof_export.py`, among 20 files.
  - None of the three unit files changed on `main` since `bd48f85c`: `git diff --stat bd48f85c..origin/main -- <the three files>` printed nothing.
  - Item 5 was therefore run on **both** mains.
- Worktree: `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4512`, detached at `9968470e`. It was removed at the end (`git worktree list | grep -c door-4512` → `0`).
- Scratch files: under `…/scratchpad/4512/` only.

## 1. The verdict in brief

**SAFE.** The cure does what it claims, and I drove every leg myself against the store.

- **One refused card.** The refused beat now reports the fold's counts beside the refusal: `sealed: 1, anchored: 0`, with 1 event and 0 checkpoints in the store.
- **Card 1 anchored, card 2 refused** (3 cards). The report says `sealed: 3, anchored: 1`, and the store holds 1 checkpoint.
  - The next clean beat anchors exactly the 2 cards that were not anchored. Per-card checkpoint counts are `[1, 1, 1]`: nothing was re-anchored and nothing was double-counted.
- **The terminal's post-seal refusal** keeps `{"resolved": 1, "held": []}`, and the card's base is `resolved`. It names the refusal by class alone (`CalledProcessError`) or by `sign`'s fixed sentence.
- **Base comparison.** On the base, the same drives write identical store rows but drop the report. The terminal leg on the base leaked openssl's argv (the authority's temp path) into `errors["terminal"]`.
- **Red first, reproduced:** `FAILED (errors=3)` and `FAILED (failures=1)`.
- **Sabotages:** S1, S2 and S4 go red where the maker said they would.
- **The cherry-pick** onto `6a4ff229` and onto `b20f6ade` gives rc 0 and three byte-identical blobs, and all seven modules are OK on both.
- **`check_landing`** is clean on all three ranges.
- **A2** is reproduced as cured: every trust reader in the beat uses the pin read at boot.

**No blocking finding.** Six advisories. The two that matter most are:

- the terminal's own post-seal fold is never counted in any beat line (A1; this predates the unit and the maker named it);
- the sentence rule is a class test, not a provenance test: any plain `ValueError` from an injected signer passes verbatim (A2; not reachable with the repo's only signer).

## Item 1. The counts and the refusal, driven — COVERED

**Command.** From the door worktree at `9968470e`, I ran my own driver (`scratchpad/4512/door_drive.py`). It uses fictional tenants `…d101` to `…d505` and the fixtures imported from the test modules (`_campus`, `_card`, `_generate_local_tsa`).

```
SPINE_TEST_WORKER=4512 PYTHONDONTWRITEBYTECODE=1 python3 …/4512/door_drive.py
→ Ran 5 tests in 16.877s / OK
```

In the output below:
- `store` is a direct `SELECT` of the tenant's rows: `events` = `spine.events` rows; `leaves` = `spine.card_merkle` rows; `checkpoints` = `spine.checkpoints` rows; `per_card_cp` = checkpoints per card (joined on `seq_from = events.seq`), in card-id order.
- `line` is the JSON `_log_beat` actually logs, captured through a logging handler.

The output, verbatim. It is trimmed with `…` where the line repeats other organs' zero reports; the `terminal` key reading `{'unconfigured': …}` is elided in the D1 and D2 lines.

```
[D1 refused] chain={'sealed': 1, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} … errors={'chain': 'ValueError: the pinned authority refused the token'}
[D1 refused] line={… 'chain': {'sealed': 1, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'}, … 'errors': {'chain': 'ValueError: the pinned authority refused the token'}}
[D1 refused] store={'events': 1, 'leaves': 0, 'checkpoints': 0, 'per_card_cp': [0]}
[D1] tsa dir in any error: False
[D2 refused] chain={'sealed': 3, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'} … errors={'chain': 'ValueError: the pinned authority refused the token'}
[D2 refused] line={… 'chain': {'sealed': 3, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'}, … 'errors': {'chain': 'ValueError: the pinned authority refused the token'}}
[D2 refused] store={'events': 3, 'leaves': 1, 'checkpoints': 1, 'per_card_cp': [1, 0, 0]}
[D2] sign calls=2
[D3a keyloss beat2] chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} terminal={'resolved': 1, 'held': []} errors={'terminal': 'CalledProcessError'}
[D3a keyloss beat2] line={… 'chain': {'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'}, 'terminal': {'resolved': 1, 'held': []}, … 'errors': {'terminal': 'CalledProcessError'}}
[D3a keyloss beat2] store={'events': 3, 'leaves': 2, 'checkpoints': 2, 'per_card_cp': [1, 1]}
[D3a keyloss] gate card base=resolved
[D3a keyloss] tsa dir in any error: False
[D3b pinswap beat2] chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} terminal={'resolved': 1, 'held': []} errors={'terminal': 'ValueError: the pinned authority refused the token'}
[D3b pinswap beat2] store={'events': 3, 'leaves': 2, 'checkpoints': 2, 'per_card_cp': [1, 1]}
[D3b pinswap] gate card base=resolved
[D3b pinswap] tsa dir in any error: False
```

What each leg shows:

- **D1: one card, the whole authority swapped after boot** (`tsa.crt`, `tsa.key`, `ca.crt`). The report, the error and the line all agree with the store: 1 event sealed, 0 checkpoints.
- **D2: 3 cards; card 1 is signed, then the other authority's `tsa.crt` and `tsa.key` are swapped in.**
  - `sign calls=2`: card 1 was signed, card 2 was refused, and card 3 was never attempted (the marked ceiling).
  - `anchored: 1` equals the store's 1 checkpoint, and `sealed: 3` equals its 3 events.
- **D3a: the terminal, where `tsa.key` is deleted after a good beat 1.**
  - The card is `resolved` in the store, and the report says `resolved: 1`.
  - `checkpoints` is unchanged at 2 (the post-seal anchor was refused).
  - The error is the class alone.
- **D3b: the terminal, where the other authority's signer is swapped in.** The same as D3a, with `sign`'s fixed sentence.
- **The store `events` 2→3 in D3a and D3b beat 2 is the terminal's own post-seal fold.** No beat line counts it (advisory A1). This predates the unit.

**Other refusal classes on the chain organ** (D4). Each is a 1-card tenant. Verbatim, trimmed to the error and the store:

```
[D4 keyloss] errors={'chain': 'CalledProcessError'}        store={'events': 1, 'leaves': 0, 'checkpoints': 0, …}  a path in any error: False
[D4 no-openssl] errors={'chain': 'FileNotFoundError'}      store={'events': 1, …}  a path in any error: False
[D4 timeout] errors={'chain': 'TimeoutExpired'}            store={'events': 1, …}  a path in any error: False
[D4 ValueError-subclass] errors={'chain': 'UnicodeDecodeError'}  store={'events': 1, …}  a path in any error: False
[D4 plain-ValueError-injected] errors={'chain': 'ValueError: reply refused for <TMPDIR>/libration-4512-…/tsa'}  a path in any error: True
```

- In every D4 row, `chain` was present, `{'sealed': 1, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'}`, and the line matched `out`.
- In the last row I redacted the temp path; the run printed it in full.
- How each refusal was made:
  - no-openssl: `PATH=/nonexistent-4512` during the beat;
  - timeout: `anchor._TIMEOUT` patched to 1e-6, a real `subprocess.TimeoutExpired` from `make_query`;
  - ValueError-subclass: a signer raising `UnicodeDecodeError` over bytes carrying a fictional path;
  - plain-ValueError-injected: a signer I wrote, raising a plain `ValueError` that carries the authority directory.

**Does any path still record a report OR an error, but not both?** On the unit's paths, no:
- `organ()` records both for `_Partial` (`worker.py:1450-1452`);
- `_seal` wraps `_unanchored_cards` and every `checkpoint_card` in the `try` (`worker.py:1169-1176`);
- the terminal wraps its post-seal `_seal` whole (`worker.py:1378-1384`).

The paths that remain are these, by reading and not run:
- (i) `fold_staging` raising in the chain organ records the error only. That is true: the fold is one transaction and nothing moved.
- (ii) The terminal's first loop (`worker.py:1312-1326`) commits `active → resolved_pending_proof` per card outside any `try`, so a raise at card k records the error only. This predates the unit (advisory A4).
- (iii) Every other organ keeps the generic either/or. This is outside the unit.

**Does any refusal sentence carry a value?** With the repo's own signer (`assemble_signer`'s `sign`, `worker.py:1948-1956`), no: every class above is its name alone, and the one kept sentence is fixed text (`worker.py:1955`).

The rule is `type(exc) is ValueError` (`worker.py:1175`), so the sentence of **any** plain `ValueError` is kept.
- `checkpoint_card`'s own `ValueError` names a card id (`store/anchor.py:169-172`). It is unreachable here: `_unanchored_cards` selects only cards that carry rows in the INSERT-only `spine.events`, the same rows `checkpoint_card` reads.
- An injected signer's plain `ValueError` passes verbatim (the D4 last row). See advisory A2.
- The generic branch of `organ()` still records `f"{type}: {exc}"` for a fold failure (a driver's DETAIL). This predates the unit (advisory A4).

## Item 2. The `_Partial` shape — COVERED

**What it carries.** `_Partial(report, sentence)` (`worker.py:1136-1143`).

- In `_seal`, `report` is the dict built from the committed fold plus `anchored`, which is incremented only after `checkpoint_card` returns (`worker.py:1161-1173`). `checkpoint_card` signs outside the transaction, then inserts the leaves and the checkpoint in one `conn.transaction()` (`store/anchor.py:175-188`).
- A raise before or inside that transaction leaves the card uncounted and unwritten. A return leaves it counted and committed.
- In the terminal, `report` is the terminal's own `{"resolved", "held"[, "unverified"]}`, and the sentence is the inner `_Partial`'s text or the class name (`worker.py:1383`).

**Retry after a partial write** (D2, continued), verbatim:

```
[D2 clean] chain={'sealed': 0, 'quarantined': 0, 'anchored': 2, 'anchoring': 'on'} … errors={}
[D2 clean] store={'events': 3, 'leaves': 3, 'checkpoints': 3, 'per_card_cp': [1, 1, 1]}
[D2 idle] chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} … errors={}
[D2 idle] store={'events': 3, 'leaves': 3, 'checkpoints': 3, 'per_card_cp': [1, 1, 1]}
[D3a keyloss beat3] chain={'sealed': 0, 'quarantined': 0, 'anchored': 1, 'anchoring': 'on'} terminal={'resolved': 0, 'held': []} errors={}
[D3a keyloss beat3] store={'events': 3, 'leaves': 3, 'checkpoints': 3, 'per_card_cp': [1, 2]}
```

- Card 1, anchored in the refused beat, is **skipped** on the retry: its checkpoint count stays 1.
- The 2 cards not anchored are anchored once each.
- Summed over the three beats, the counts equal the store: `anchored` 1 + 2 + 0 = 3 checkpoints.
- Neither a lost count nor a double count was observed.
- After the terminal's refusal, the next beat's chain organ anchors the resolved card's new event. That card now has 2 checkpoints: its first, and the one over the proof event.

**Starvation behind a permanently refused card** (D5). I simulated a card-shaped refusal by patching `worker.checkpoint_card` so that it always raises `sign`'s fixed `ValueError` for the first card it is asked about, and delegates for every other card. Three cards, four beats, verbatim:

```
[D5 beat1] attempted=['BAD'] chain={'sealed': 3, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} errors={'chain': 'ValueError: the pinned authority refused the token'}
[D5 beat2] attempted=['BAD'] chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} errors={'chain': 'ValueError: the pinned authority refused the token'}
[D5 beat3] attempted=['BAD'] …
[D5 beat4] attempted=['BAD'] chain={'sealed': 0, 'quarantined': 0, 'anchored': 0, 'anchoring': 'on'} errors={'chain': 'ValueError: the pinned authority refused the token'}
[D5 beat4] store={'events': 3, 'leaves': 0, 'checkpoints': 0, 'per_card_cp': [0, 0, 0]}
```

- The refused card came first in 4 of 4 beats (`_unanchored_cards` has no `ORDER BY`, `worker.py:1128-1132`), and the 2 good cards were never anchored.
- **On the base the store is identical** (`drive_base.txt`: `[D5 beat4] store={'events': 3, 'leaves': 0, 'checkpoints': 0, 'per_card_cp': [0, 0, 0]}`). The base also aborted the loop at the first raise.
- So this is the marked ceiling (`worker.py:1165-1168`), not a regression, and the report is honest about it: `anchored: 0`, and the refusal is named.
- **No card-shaped refusal is reachable today**, by reading:
  - `sign`'s refusals are authority-wide: the pin and the openssl run;
  - `checkpoint_card`'s own `ValueError` is excluded by `_unanchored_cards`' join;
  - `spine.checkpoints` and `spine.card_merkle` carry no per-card constraint beyond the PK, FKs and the insert-only triggers (`db/migrations/0002_sealed_store.sql:228-256`).

**Disposition:** not a BEHAVIOUR defect of this unit. See advisory A3.

## Item 3. A2 on the landed chain — COVERED

**Command.** From the door worktree, `PYTHONDONTWRITEBYTECODE=1 python3 …/4512/a2_door.py`. It boots `assemble_signer` over a copy of authority `a`, then copies `b`'s `tsa.crt`, `tsa.key` and `ca.crt` over it. Verbatim:

```
boot: ok
sign after whole swap: refused (ValueError: the pinned authority refused the token)
raw reply vs directory's NEW ca.crt: True
raw reply vs boot pin (a/ca.crt): False
sign.pin == a/ca.crt bytes: True
sign.pin == dir/ca.crt (now b) bytes: False
temp removed: True
```

- The swap is real: `b`'s reply verifies against the directory's new `ca.crt`. The booted `sign` refuses it against the boot-time pin.
- The suite's witness `test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored` also passes on the pin (`test_worker_seams` → `Ran 13 tests in 17.151s` / `OK`).

**Does the pin cover every reader the beat uses?** Yes, by reading every trust reader in non-test `packages/spine`. The search was `git grep -n "ca\.crt\|SPINE_TSA_CA\|SPINE_LOCAL_TSA_DIR\|trusted_ca_pem\|\.pin\b" -- packages/spine ':!packages/spine/tests'`.

- The pin is read once, as bytes (`worker.py:1937-1945`).
- The chain organ's `sign` verifies each reply against those bytes (`worker.py:1948-1956`).
- `main` hands `sign.pin` to the beat as `trusted_ca_pem` (`worker.py:2104`, then `2140`), and the terminal uses it for both of its trust decisions: `verify_export` (`worker.py:1337-1338`) and `_checkpoint_over` (`worker.py:1358-1360`, which writes those bytes at `1242`).
- The terminal's post-seal `_seal` uses the same `sign`.
- No beat path re-reads the directory's `ca.crt`.
- `local_tsa_signer` still reads `tsa.cnf`, `tsa.crt` and `tsa.key` from the directory on every sign. That is the signer, not a trust reader, and its output is checked against the pin.

## Item 4. The changed assertion — COVERED

- **Old** (`git show bd48f85c:…/test_worker_seams.py`, in `_swapped_after_boot`): `self.assertNotIn("chain", out)`, under the comment "no count claims an anchor that is not there."
- **New** (`test_worker_seams.py:360-370` at the pin), in place of that one line:
  - the old comment struck through with `~~ ~~`;
  - `assertEqual(out["chain"], {"sealed": 1, "quarantined": 0, "anchored": 0, "anchoring": "on"})`;
  - the unchanged `assertEqual(self._stored(conn, tenant), [])`;
  - the logged line's `(chain, errors)` equal to `out`'s;
  - `spine.events` count equal to the line's `sealed`.
- **Nothing is weakened.**
  - The old line's intent (no count claims an anchor) is now asserted twice: as an exact `anchored: 0`, and as zero stored checkpoints.
  - The exact-dict equality is stricter than `assertNotIn`.
  - The error assertion above it and the whole restore leg below it are byte-unchanged; I compared the base and pinned bodies side by side.
  - It is exercised by both callers: the signer swap and the whole-authority swap.
- `_campus`'s refactor keeps the default `cards=1`. Its three callers are `test_worker_seams.py:257`, `:316` and `:471`, and only `_booted` passes `cards`.
- The new tenants `…0000aa` and `…0000eb` each occur once in their modules.

## Item 5. The cherry-pick onto current `origin/main` — COVERED (on both mains)

I used branch names `scratch-door-4512` and `scratch-door-4512-6a` rather than the brief's `scratch`, so that no other worktree's branch could collide in the shared repository. Both were local only and deleted (`git branch --list 'scratch-door-4512*' | wc -l` → `0`).

**Onto `b20f6ade`** (the `origin/main` of 14:20 UTC). `git checkout -q -b scratch-door-4512 origin/main && git cherry-pick 9968470e`:

```
cherry-pick rc=0
unmerged=       0
packages/spine/worker.py e62626a78cd943e0ba3bec6558b923ed742dfb42 e62626a78cd943e0ba3bec6558b923ed742dfb42 IDENTICAL
packages/spine/tests/test_worker_seams.py 1b47230b547fdf8a643bdb034ffbb0a5a9f30611 1b47230b547fdf8a643bdb034ffbb0a5a9f30611 IDENTICAL
packages/spine/tests/test_terminal_organ.py b0700e083c020b3c838ffb408fce1ca8029b3222 b0700e083c020b3c838ffb408fce1ca8029b3222 IDENTICAL
test_tenancy_guard rc=0 | Ran 11 tests in 15.868s | OK
test_suite_integrity rc=0 | Ran 6 tests in 25.726s | OK
test_worker_seams rc=0 | Ran 13 tests in 16.796s | OK
test_terminal_organ rc=0 | Ran 10 tests in 18.117s | OK
test_walk_join rc=0 | Ran 1 test in 15.454s | OK
test_full_loop_rehearsal rc=0 | Ran 1 test in 16.957s | OK
test_living_loop rc=0 | Ran 19 tests in 27.268s | OK
```

`python3 evals/check_landing.py --base origin/main --head HEAD` (rc 0):

```
check_landing: base origin/main  head HEAD  1 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · abf90da declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 178 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

**Onto `6a4ff229`** (the brief's main). `git checkout -q -b scratch-door-4512-6a 6a4ff229 && git cherry-pick 9968470e`:
- `cherry-pick onto 6a4ff229 rc=0`, `unmerged=0`, and the three blobs `IDENTICAL` (the same three hashes as above);
- `python3 evals/check_landing.py --base 6a4ff229 --head HEAD` → `check_landing: ✓ all five checks clean` (`person-data: ✓ clean over 178 added line(s) in 3 file(s)`).

The seven modules there:

```
test_tenancy_guard rc=0 | Ran 11 tests in 15.915s | OK
test_suite_integrity rc=0 | Ran 6 tests in 25.548s | OK
test_worker_seams rc=0 | Ran 13 tests in 16.579s | OK
test_terminal_organ rc=0 | Ran 10 tests in 17.464s | OK
test_walk_join rc=0 | Ran 1 test in 15.274s | OK
test_full_loop_rehearsal rc=0 | Ran 1 test in 16.327s | OK
test_living_loop rc=0 | Ran 19 tests in 26.925s | OK
```

**The unit's own tree.** `python3 evals/check_landing.py --base bd48f85c --head 9968470e` (rc 0):

```
check_landing: base bd48f85c  head 9968470e  1 commit(s)  3 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 9968470 declares: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 178 added line(s) in 3 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
```

## Item 6. Red-first honesty — COVERED

**Setup.** `git checkout bd48f85c -- packages/spine/worker.py` in the door worktree (`git status --porcelain` → `M  packages/spine/worker.py`), with the pinned tests.

`test_worker_seams` (rc 1):

```
ERROR: test_ANOTHER_signer_after_boot_stores_NOTHING_until_restored (…)
KeyError: 'chain'
ERROR: test_a_WHOLE_other_authority_after_boot_stores_NOTHING_until_restored (…)
KeyError: 'chain'
ERROR: test_card_1_ANCHORED_card_2_REFUSED_card_1_STAYS_COUNTED (…)
KeyError: 'chain'
Ran 13 tests in 16.547s
FAILED (errors=3)
```

`test_terminal_organ` (rc 1):

```
FAIL: test_the_ANCHOR_REFUSED_after_the_SEAL_keeps_RESOLVED_and_NAMES_it (…)
AssertionError: {'terminal': "CalledProcessError: Command '['openssl',[344 chars] 1."} != {'terminal': 'CalledProcessError'}
Ran 10 tests in 17.833s
FAILED (failures=1)
```

Both match the maker's claim exactly.

**My drive on the base** (`drive_base.txt`, `Ran 4 tests` / `OK`) confirms directly what the maker only inferred, that the base dropped the terminal's report. Verbatim, with temp paths redacted:

```
[D1 refused] chain=None … errors={'chain': 'ValueError: the pinned authority refused the token'}
[D1 refused] store={'events': 1, 'leaves': 0, 'checkpoints': 0, 'per_card_cp': [0]}
[D2 refused] chain=None … errors={'chain': 'ValueError: the pinned authority refused the token'}
[D2 refused] store={'events': 3, 'leaves': 1, 'checkpoints': 1, 'per_card_cp': [1, 0, 0]}
[D3a keyloss beat2] … terminal=None errors={'terminal': "CalledProcessError: Command '['openssl', 'ts', '-reply', '-config', '<TMPPATH>', '-section', 'tsa', '-queryfile', '<TMPPATH>', '-out', '<TMPPATH>']' returned non-zero exit status 1."}
[D3a keyloss] gate card base=resolved
[D3a keyloss] tsa dir in any error: True
[D3b pinswap beat2] … terminal=None errors={'terminal': 'ValueError: the pinned authority refused the token'}
```

- The store rows on the base equal the pinned run's in every leg. The unit changes the report, not the writes.
- Restored with `git checkout 9968470e -- packages/spine/worker.py`: `git status --porcelain | wc -l` → `0`, and sha256 → `a76a23bc52fa958e`.

## Item 7. Sabotages — COVERED (3 of the maker's 5: S1, S2, S4)

**Method.** Each sabotage was applied by `scratchpad/4512/sabotage_4512.py`, which asserts that its pattern occurs exactly once. I then ran the two modules and restored with `git checkout 9968470e -- packages/spine/worker.py`. Verbatim:

```
S1 applied            (organ keeps exc.report, the error line deleted: the swallow restored)
S1 test_worker_seams rc=1   Ran 13 tests in 16.680s   FAILED (failures=3)
   3 AssertionError: {} != {'chain': 'ValueError: the pinned authority refused the token'}
S1 test_terminal_organ rc=1 Ran 10 tests in 17.425s   FAILED (failures=1)
   1 AssertionError: {} != {'terminal': 'CalledProcessError'}
restored porcelain=       0
S2 applied            (organ records the error only: the counts dropped)
S2 test_worker_seams rc=1   Ran 13 tests in 16.770s   FAILED (errors=3)
   3 KeyError: 'chain'
S2 test_terminal_organ rc=1 Ran 10 tests in 17.273s   FAILED (errors=1)
   1 KeyError: 'terminal'
restored porcelain=       0
S4 applied            (_seal's sentence → f"{type(exc).__name__}: {exc}" for every class)
S4 test_worker_seams rc=0   Ran 13 tests in 16.869s   OK
S4 test_terminal_organ rc=1 Ran 10 tests in 17.676s   FAILED (failures=1)
   1 AssertionError: {'terminal': "CalledProcessError: Command '['openssl',[344 chars] 1."} != {'terminal': 'CalledProcessError'}
restored porcelain=       0
```

(The parenthesised descriptions are my annotations; the other lines are the output.)

- Every sabotage turns at least one witness red.
- S4 is caught only by the terminal leg; `test_worker_seams` stays OK (advisory A5). This is the same as the maker's table.
- The final state: `git status --porcelain | wc -l` → `0`.

## Item 8. The marks rule and the walls — COVERED

Commands over `git diff bd48f85c..9968470e`, verbatim:

```
minus-lines with marks: 0
plus-lines with marks: 0
SEALED entries: 12
changed ∩ SEALED: []
added lines matching person-data probes: 1
+    @staticmethod
```

- The person-data probe was the regex `@|555|https?:|\.edu|\.com|NNN-NNN-NNNN`. Its only hit is a decorator.
- The new test tenants are fictional uuids (`00000000-0000-4000-8000-0000000000aa`, `…eb`).

**Trailers.** `git log -1 --format=%B 9968470e | git interpret-trailers --parse`:

```
Landing-Basis: unattended · ruling 89 · exchange/RULINGS_2026-09-24.md at c96283f3
Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Az16BvjZgmM8v6eUn1D1Bc
```

There are three trailers, contiguous, with no blank line between them (`cat -e` shows a `$` only before the first).

**My own walls.**
- I opened no walled path, no `.env` and no vault path.
- The only network was `git fetch origin`.
- There was no push, no pull request and no commit to any remote branch. The two local cherry-pick commits were deleted with their branches.
- No agents were spawned.
- Container `spine-intake-test-pg-4512` is absent: `docker ps -a --filter name=spine-intake-test-pg-4512 | wc -l` → `0`.
- No `libration-4512-*` temp directory remains (`find … | wc -l` → `0`).
- The door worktree has been removed.

## BLOCKING

**None.**

## Advisory

- **A1. The terminal's own post-seal fold (and any anchor it achieves) is counted in no beat line.** This predates the unit; the maker named it as F11 and it stays uncured.
  - Measured (D3a and D3b, beat 2): the store's `events` went 2→3 in that beat (the `card.proof_finalized` fold). The line said `chain.sealed: 0` and the terminal report carries no fold count.
  - On success the terminal ignores `_seal`'s return. On refusal the inner `_Partial.report` is dropped in favour of the terminal's own (`worker.py:1379-1384`).
  - So "the beat line matches the store" holds for the chain organ, but not for a beat in which the terminal seals.
  - Recommendation: a separate unit, as the maker proposed. Five tests pin the terminal report's exact dict.
- **A2. The kept-sentence rule is a class test, not a provenance test.**
  - `type(exc) is ValueError` (`worker.py:1175`) keeps the text of any plain `ValueError` raised inside the loop, not only `sign`'s fixed one.
  - Measured (D4): an injected signer's plain `ValueError` put an absolute directory path into `errors["chain"]` and the beat line.
  - This is not reachable with the repo's only signer (`assemble_signer`). The production signer anticipated by `local_tsa_signer`'s docstring would inherit it.
  - The exact cure is door 4465 A6's line: `sign` raises a private `ValueError` subclass, and `_seal` keeps the text only for that class.
- **A3. Stop-at-first can starve good cards behind a permanently refused one.**
  - Measured with a simulated card-shaped refusal (D5): the refused card came first in 4 of 4 beats, and 2 good cards stayed unanchored.
  - The store is identical on the base, so this is not a regression. It is the `ponytail:` ceiling (`worker.py:1165-1168`).
  - No card-shaped refusal is reachable today (Item 2).
  - The upgrade path is skip-and-continue, or an `ORDER BY` that rotates past a card that refused. Note that `_unanchored_cards` has no `ORDER BY`, so "first" is whatever the planner returns.
- **A4. Either/or recording remains outside the unit** (by reading; not driven):
  - the terminal's first loop commits `active → resolved_pending_proof` per card outside any `try` (`worker.py:1312-1326`). A raise at card k records only the error, and drops that beat's `held` guard entries;
  - a chain-organ fold failure still reaches `errors["chain"]` through `organ()`'s generic `f"{type}: {exc}"` (`worker.py:1453-1454`), which can carry a driver's DETAIL;
  - every other organ keeps that generic branch.
- **A5. Two branches of the cure have no witness of their own:**
  - the chain organ's class-only branch for a non-`ValueError` refusal. S4 stays green on `test_worker_seams`; it is caught only via the terminal leg. My D4 drove `CalledProcessError`, `FileNotFoundError`, `TimeoutExpired` and `UnicodeDecodeError` on the chain organ, and all came out class-only;
  - the terminal's `type(exc).__name__` branch for a non-`_Partial` from `_seal`, i.e. a fold failure (`worker.py:1383`).
  - A one-assertion witness on `errors["chain"] == {"chain": "CalledProcessError"}` would pin the first.
- **A6. `origin/main` moved to `b20f6ade` during this review.** That range (P-1 to P-2c) touches `store/anchor.py` and `test_proof_export.py`, the witnesses' CA fixture.
  - The unit cherry-picks cleanly onto both `6a4ff229` and `b20f6ade`: rc 0, identical blobs, seven modules OK, `check_landing` clean.
  - A landing branch must still be cut from the `main` of that moment, per the landing-branch rule.

## Could not verify

- A real hung openssl, or a hung third-party authority, giving `TimeoutExpired`. I induced a real `subprocess.TimeoutExpired` by shrinking `anchor._TIMEOUT`, which fires in `make_query`, not in the authority's reply.
- A checkpoint transaction whose COMMIT succeeds but whose acknowledgement is lost (a connection drop at commit). Such a card could be anchored but never counted. Not driven.
- A card-shaped refusal from the real signer. None is reachable by reading (Item 2), so starvation was shown only with a patched `checkpoint_card`.
- The maker's S3 and S5 sabotages. Not re-run; I ran S1, S2 and S4.
- The full oracle, `scripts/land.sh`, CI, and the doctrine's end-to-end sabotage sweep. All are outside this brief and none was run.
- The text of rulings 87 and 88. I applied the brief's statement of them ("the class and the cure, never the value") and did not read the rulings file.

Cost: this worker only, about 160k tokens.
- 0 agents.
- 29 test-module processes: 2 on the pin, 2 red on the base, 6 sabotage runs, 7 on `b20f6ade`+pick and 7 on `6a4ff229`+pick. The drive (2 runs) and the A2 script (1 run) make 3 more processes, outside the 29.
- 3 `check_landing` runs, all clean.

SAFE
