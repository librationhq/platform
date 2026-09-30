*Saved by the orchestrator from door 4712's own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# DOOR 4712 (the bypass door): the second reviewed amendment of 0127's store guards (maker 4706, `77e8455a` and `ca85a7df` on `8e9a12da`)

## Basis
- **Who and how.** I am door 4712, Claude Opus 5.5. My definition pins extra-high effort; the founder asked for high. I ran as defined. I made no byte of this unit. I built nothing, cured nothing and spawned no agent. I wrote only under `S/4712/`.
- **What was judged.** Branch `claude/gh-0127-amendment-2-4706`, tip `ca85a7dfaf1ba5b64058f19e5306095fda300622`, tree `f21a0d83b2666e65820dcb88d9eb52e2fad04ddb` (`git rev-parse`, verbatim).
  - `git diff --numstat 8e9a12da… HEAD` gives exactly three paths: `2 1` migration 0127, `261 33` races module, `14 21` `handoff.py`.
- **Where it ran.** My own detached scratch worktree, `git -C "<W2>" worktree add --detach "S/4712/wt" ca85a7df…` ("HEAD is now at ca85a7dfa"). It was removed at the end. I never touched the maker's worktree or W2. Every test ran with `SPINE_TEST_WORKER=4712` on container `spine-intake-test-pg-4712`, one run at a time.
- **What I read.**
  - Plan v2, whole (C, `…/governed-0127-amendment-2-PLAN-INV-4692/PLAN-V2.md`).
  - Door 4699's re-check, whole.
  - Maker 4706's report and brief, whole.
  - Rulings 64 and 89 (`exchange/RULINGS_2026-09-24.md:78`, `:989`, as selected), ruling 123 and ruling 124 (`C/exchange/RULINGS_2026-09-30.md:15`, `:21`).
  - PR-138 and PR-142 (`C/exchange/PRESUMED_RULINGS.md:1509`, `:1541`).
  - The register `exchange/CHECKER_CHANGES.md` in the product tree (header, and entries 1–8 for their shape).
  - `exchange/TESTING_DOCTRINE.md` §1 and §6.
  - The errors ledger, `exchange/THE_HANDOFF.md` §8.

## The checks, before and after

**1. The test checks.** `S/4712/astcmp.py` compares every method of the races module at base and tip by AST, with docstrings stripped. Verbatim output:
```
TESTS base 47 tip 50
ONLY_BASE ['GovernedHandoffCutCPerformerCure.test_E_W6_a_refused_contact_then_a_seamless_advance_stays_manual']
ONLY_TIP ['…_probe', '…test_AM2_W1_…', '…test_AM2_W2_…', '…test_AM2_W3_…', '…test_AM2_W4_…']
BODY_DIFFERS []
MODULE_ASSIGN_DIFFERS []
CLASSES base True
```
- Every other method of the module (E-W6b and P-W3 included) has an unchanged body.
- Every module-level constant has the same value.
- No other test file changed (numstat above).
- A grep of the unit's added lines for `skip|expectedFailure|acceptance_|SkipTest|session_replication_role|DISABLE TRIGGER|set_clock|freeze|faketime` printed nothing (exit 1).
- The module name is unchanged, so the runner's `GLOB = "test*.py"` (`evals/statespec_shards.py:140`) still sweeps it.

**2. E-W6's assertions, one by one.** E-W6 sits at base `:1885–1925` and has 7 assertion statements (9 executions).

| # | Base line | Assertion | What happens to it |
|---|---|---|---|
| E1 | :1908 | attempts `[(0,'observed','refused')]` after the first seam beat | **Kept verbatim** in AM2-W1 (an unchanged context line in the diff). |
| E2 | :1913 | `('manual_required','adapter_missing',1,1)` after the no-seam beat | **Kept verbatim** (unchanged context line). |
| E3 | :1919, ×3 | each seam beat leaves `('manual_required','adapter_missing',1)` | **Retired.** Its content is inverted by AM2-W1 (a) "restored 1" and (c) `awaiting_human` at index 1. |
| E4 | :1922 | `restored == [0,0,0]` | **Retired.** Inverted by AM2-W1 (a). |
| E5 | :1923 | `'seam_restored'` absent | **Retired.** Replaced by AM2-W1 (b): the exact fact `{adapter_missing, queued, no_intent}` with a null `attempt_id`. |
| E6 | :1924 | store calls `{'refused': 1}` | **Kept** as (e)'s first-store value, beside the second store's `{'accepted': 1}`. |
| E7 | :1925 | pages `[episode]` | **Kept**, asserted before the seam returns and again at (f). |

- **Who retires E3–E5:** E-19's lift of R5's restriction (PR-125 (3), PR-138, PR-142). They are a checker change under rulings 64 and 89, and the register entry is drafted.
- **E-W6's failure mode is still refused.** Its failure mode was a parking at `awaiting_human` from a stale refused attempt. The store itself now refuses it: arm 1 at the current index (`M:930–931`). The probe (g) witnesses this.
  - The organ-side half is also refused end to end: I re-ran σ2 and σ1 (below). Each is red at AM2-W1 (a) with the store's `CheckViolation`.

**3. The refusal census, re-run.** `grep -o "eh_refuse('[a-z_]*')"` over the migration at base and tip gives `115` and `115`; `diff` exit 0. A count is not a state proof, so I also diffed the whole file. It differs from base by exactly two lines (`diff M.base M.tip`):
```
883a884
>     OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS DISTINCT FROM OLD.artifact_id)
927c928
<        ORDER BY contact_index DESC LIMIT 1);
---
>        AND x.contact_index=OLD.contact_index);
```
0127 is the only migration that defines `eh_episode_guard`. `git grep` over `db/` names only 0127, and it is the last migration.

**4. The binding branch (`M:875–888`), state by state.**
- The refusal has 8 disjuncts at base and 9 at the tip. The one added is `M:884`.

| State | Base | Tip |
|---|---|---|
| b1: `OLD.artifact_id` null | admitted | same (clause false) |
| b2: pinned artifact = head | admitted | same (clause false) |
| b3: pinned artifact ≠ head, head valid | admitted, re-pinned to the head | **refused** |
| b4: no head | refused | refused |

- **The binding branch is strictly stronger.**
- A caller-supplied `artifact_id` on a pinned row is already refused at `M:813` (`eh_episode_immutable`), so the new clause cannot be dodged through `NEW`.

**5. The restoration branch (`M:922–939`), state by state.**
- **What is unchanged in every state:**
  - the pre-check (`M:923–925`: absorbing reason, `recovery_pending`, a non-null new reason, any accepted attempt);
  - the three arms (`M:930–937`);
  - the epoch check (`M:938`);
  - the permitted-columns check (`M:963`).
- **The states are exhaustive, by these facts:**
  - `UNIQUE(tenant_id,episode_id,contact_index)` (`M:203`);
  - an attempt is inserted only at the episode's current index (`M:1052`);
  - the index moves only by +1, and only past an observed attempt (`M:895–896`);
  - "observed" is set only from a receipt (`M:1145`), whose outcome is `accepted` or `refused` (`M:999`);
  - an accepted attempt fails the pre-check.

| State | Base | Tip |
|---|---|---|
| s1: no attempt at all | none read → `queued`/`no_intent` only | same |
| s2: an attempt at the current index | reads that same row (latest = current) | identical arms |
| s3: index k ≥ 1, no attempt at k, attempt k−1 observed refused | admits `awaiting_human`/`refused`; refuses `queued` (my σ1 run: `CheckViolation`) | admits `queued`/`no_intent`; refuses `awaiting_human` (AM2-W1's probe at the tip) |

- **This is the only relaxation in the unit:** s3 to `queued`.
  - It is TC S2's letter ("queued for no/current unentered intent"), plan §1, and door 4699's E-19 table.
  - Every other guard on that transition stands.

**6. The organ, state by state.**
- **`_BINDABLE`** (`handoff.py:809–817`) is narrowed only for b3. The b3 rows fall to `_INVALID` within `_MOVABLE` (`:868–870`):
  - `eh_invalid_reason` returns `artifact_revoked` for a pinned artifact that is revoked or not the head (`M:1201–1202`);
  - `_state` then manualizes it (`:1015–1034`);
  - so no b3 episode strands.
- **`_RESTORABLE` and `_restore`** (`:900–909`, `:1129`) read the same row as before for s1 and s2, and newly nominate and restore s3 to `queued`, which matches the store.
- **`_CURRENT`** had exactly two uses at base (`handoff.py:910`, `:1148`; `git grep` at `8e9a12da`). Both are gone with it.

## The sabotages
**Control, unsabotaged at the tip.** Seven tests: AM2-W1…W4, E-W6b, C-W4 and `:2450`. Result: `Ran 7 tests in 120.490s` · `OK`.

**Method.** Each sabotage was applied uncommitted in my scratch worktree and then reverted with `git checkout -- .`. After each I printed "restored clean". The maker's diffs went in by `git apply`, and my captured diff was byte-equal to the maker's each time (`same_as_maker_diff_cmp_exit=0`). No run printed an `ERROR:` line (`grep -c "^ERROR:"` gives 0 in every log), and none skipped.

| Sabotage (one hunk) | Source | Tests | Result (verbatim) | Red | Everything else |
|---|---|---|---|---|---|
| AM2-W3 σ-S: `OR (OLD.artifact_id IS NOT NULL)` | maker's diff | 7 | `Ran 7 tests in 121.186s` `FAILED (failures=1)` | AM2-W3 **FAIL** `:2102` `0 != 1` (one `authority_bound`); failures `CheckViolation` | green |
| AM2-W3 σ-O: `" AND (h.artifact_id IS NULL)))"` | maker's diff | 7 | `Ran 7 tests in 121.800s` `FAILED (failures=1)` | AM2-W3 **FAIL** `:2102` `0 != 1`; `'failures': []` | green |
| AM2-W4 σ: `… AND x.status<>'observed');` | maker's diff | 5 | `Ran 5 tests in 89.093s` `FAILED (failures=1)` | AM2-W4 **FAIL** `:2162` `Lists differ: [] != [({'from_reason': 'backend_unavailable', …`; `'recovered': 1, 'restored': 0`; failures `CheckViolation` | green |
| **Mine, X1 (E-17):** `OR (OLD.artifact_id IS NOT NULL AND a.artifact_id IS NULL)`, a replacement refused only when the head is null | own | 7 | `Ran 7 tests in 120.241s` `FAILED (failures=1)` | AM2-W2 **FAIL** `:2068` (the probe) `None != ('23514', 'eh_episode_transition')` | green |
| **Mine, X2 (E-17, wrong column):** `OR (OLD.artifact_id IS NOT NULL AND a.owner_operator_id IS DISTINCT FROM OLD.owner_operator_id)` | own | 7 | `Ran 7 tests in 120.261s` `FAILED (failures=1)` | AM2-W2 **FAIL** `:2068` (the probe), same message | green |
| **Mine, Y1 (E-19):** `AND x.contact_index=OLD.contact_index-1);` | own | 5 | `Ran 5 tests in 88.431s` `FAILED (failures=2)` | AM2-W1 **FAIL** `:1973` `0 != 1` (restored); AM2-W4 **FAIL** `:2162` | E-W6b green: it reads index −1, finds none and requires `queued`, the same as the correct read at index 0 with no attempt |
| AM2-W1 σ2: `_restore` back to the latest-attempt read (re-run for E-W6's parking tooth) | maker's diff | 5 | `Ran 5 tests in 88.583s` `FAILED (failures=1)` | AM2-W1 **FAIL** `:1973`; failures `CheckViolation` | green |
| AM2-W1 σ1: the store read back to the latest attempt (re-run for the s3 "before") | maker's diff | 5 | `Ran 5 tests in 87.980s` `FAILED (failures=1)` | AM2-W1 **FAIL** `:1973`; failures `CheckViolation` | green |

- **Every sabotage I applied reddens a kept witness as a FAIL. No sabotage survived.**
- Each of my three reds lands where my reading predicted.
- **Mutants I considered and did not run, because by reading they are equivalent (a green would carry no signal):**
  - `NEW.artifact_id` for `OLD.artifact_id` in the store clause: equivalent, because `M:813` forces `NEW = OLD` on a pinned row.
  - `artifact_sha256` for `artifact_id`: equivalent, because the snapshot hashed at `M:578` carries `artifact_id` (`M:566`).

## The landing bar
**The bar, as the records state it.**
- The register's header (`exchange/CHECKER_CHANGES.md:3`, ruling 64's condition (c)) says a checker change is "entered here before it merges: what changed, why, the doors (one ordinary review; one door charged only with the bypass question), the revert command, the digest that told the founder".
- Ruling 89, as selected (`RULINGS_2026-09-24.md:997–1001`), asks for green CI, one independent review by a non-builder, "plus one more door charged only with the bypass question, the register, the revert path and your digest".
- Doctrine §6 (`TESTING_DOCTRINE.md:55–60`) says the same, and that no batch lands on a red oracle.

**Each element, checked.**
- **The draft register entry:** present (maker REPORT.md:179–218). It has every line the register's entries 5–8 carry: what changed, why, the control that shows it can fail, disclosed ceilings, commits, the doors (blank), revert, cost (blank) and digest (blank).
  - Its bypass-relevant sentences are true of the bytes: "No other check is touched" (AST above), "47 tests to 50", "E-W6's two pre-return assertions, verbatim" (unchanged context lines), and the one-page assertion made "before … as well as after".
  - Wording points are in A1 and A3.
- **The revert path:** stated (REPORT.md:216, :240–243) and **true, by run.** Each reverse patch applied with `git apply` exit 0.
  - **Lone revert of the fix:** the tree equals `77e8455a` (`git diff --quiet 77e8455a` exit 0). `Ran 5 tests in 89.008s` `FAILED (failures=2)`: AM2-W1 FAIL `:1973`, AM2-W2 FAIL `:2061` (artifact B ≠ A). AM2-W3, AM2-W4 and E-W6b ok.
  - **Lone revert of the tests:** `Ran 2 tests in 77.533s` `FAILED (failures=1)`: E-W6 FAIL `:1919` `Tuples differ: ('awaiting_human', None, 1) != ('manual_required', 'adapter_missing', 1)`. E-W6b ok.
  - **Both, newest first:** the tree equals base (`git diff --quiet 8e9a12da` exit 0). It carries `_CURRENT`, the latest-attempt read and the S5a comment (`git grep -c`: 2 in the organ, 1 in the migration). `Ran 2 tests in 77.017s` `OK` for E-W6 and E-W6b.
- **The doors:** this door answers NO below. Door 4711's verdict is not known to me.
- **The landing's basis:** `Landing-Basis:` is present in both commits, contiguous with the session and co-author trailers.
- **Still to come at the landing, by construction, and the hand's to supply:**
  - the digest line;
  - the ordinary door's verdict;
  - green CI and a green oracle.

**Verdict on the bar:** it holds on everything that can exist before the landing.

## The bypass question, answered
NO

Reasons:
- **The tests.** No test check is weakened, skipped or bypassed. The only test removed is E-W6. Its four kept teeth survive verbatim or in substance. Its three retired teeth asserted the restriction that E-19 lifts, under the recorded checker change. Every other method body is AST-identical. There is no skip, clock override or trigger disablement.
- **The store.** It gains one refusal (b3) and swaps one (s3 now refuses `awaiting_human`). Its single relaxation (s3 to `queued`/`no_intent`) is the reviewed design, pinned by AM2-W1, and still guarded by the pre-check, the epoch and the permitted columns.
- **The organ.** Its lift admits exactly what the store admits. Its narrowing leaves no stranded row.
- **The sabotages.** Every one I applied, the maker's mandatory three and my own three, reddens a kept witness as a FAIL.

## BLOCKING
**None.**

## Advisory
- **A1. An undisclosed hunk that changes no value.** Commit `77e8455a` changes `CUTC_NOT_FICTIONAL = '…'` to `CUTC_NOT_FICTIONAL ='…'` (races `:1606`).
  - The AST value is equal (`MODULE_ASSIGN_DIFFERS []`), and no linter runs in the oracle (a grep of `evals/run_evals.py` and `ai-code-gates.yml` for ruff, flake8, pycodestyle, pylint and black printed nothing).
  - It is in neither the plan's hunk list, nor either commit message, nor the draft entry's "One apparatus method … and dated docstring and comment sentences are added".
  - The hand should name it in the entry, or a later unit should restore the space. The entry's "No other check is touched" stays true.
- **A2. The store clause's replacement leg has one witness: AM2-W2's probe (g).**
  - The maker's clause removal and my X1 and X2 are each red only at `:2068`.
  - The organ clause keeps the end-to-end path from ever asking, which is the designed second layer.
  - The probe's tuple `('23514','eh_episode_transition')` is shared by the migration's 17 `eh_episode_transition` sites. Its specificity rests on the sabotage logs, which exist.
  - A later hand that trims the probe as "apparatus" removes the only witness of `M:884`. The entry could say so.
- **A3. Wording in the draft register entry.**
  - "AM2-W4's σ red at its first assertion" should read "at the first assertion after the lease (`:2162`)". Five earlier assertions stay green; the docstring already says this.
  - "What changed" lists what E-W6 asserted, but omits the per-beat `(manual_required, adapter_missing, 1)` ×3 (E3 above) among the retired teeth.
  - The revert names the maker-branch shas. If the landing cherry-picks or rebases, the entry should say where the landed shas are recorded, as entries 1, 3 and 5 do.

## Could not verify
- **Runs I did not make.** The whole-module runs (races, `test_governed_handoff`, migrations, archmap and the rest), the runtime and shard figures, CI on Linux and the full oracle are not mine to run. Their results are maker 4706's claims and door 4711's mandate.
- **Sabotages I did not re-run:** AM2-W1 σ3 and σ4, AM2-W2's three, A1's and A2's, and E-W6b's re-measured σ. E-W6b's signal after the unit (the maker's F1) and the `:2450` ERROR (F2) are door 4711's to judge.
- **Door 4711's verdict** is unknown to me.
- **D-1's precondition.** 0127 is absent from local `main` (`cc207fd5`) and `origin/main` (`ac26388c`, as last fetched; `git ls-tree` printed nothing), and 12 commits touch it at base. Whether any non-test database applied an earlier 0127 is not established.
- **Readings, not measurements:**
  - that the base store admits `awaiting_human` in s3 (arm 2); I measured only that it refuses `queued` there, by σ1;
  - that the two mutants in "The sabotages" are equivalent.
- **E-17's windows** (one worker or two) are not measured.
- **My token cost.** The harness figure is not visible to me.

## Closure
- **Container:** `docker ps -a --filter name=spine-intake-test-pg-4712` printed nothing.
- **Volumes:** 8 before my first run and 7 after my last. One volume is new, and `docker ps -a --filter volume=…` attributes it to `spine-intake-test-pg-4711`, door 4711's live container, not mine. Two are gone, and neither was mine. None of mine remains.
- **Processes:** `pgrep -fl scratchpad/4712` gave exit 1.
- **Scratch worktree:** clean (`git status --short` empty) at `ca85a7df`, then `git worktree remove` exit 0. No 4712 worktree is listed.
- **W2 and the branch:** W2 is at `8e9a12daa1a1e827421a13e04ec698b807828b31` with an empty status. The branch is unchanged at `ca85a7df…`.
- **Scratch files, all under `S/4712/`:**
  - scripts: `astcmp.py`, `own.py`, `sig.sh`, `run.sh`;
  - census: `M.base`, `M.tip`, `census.base`, `census.tip`;
  - sabotages: `sigma_<name>.diff` and `.log` (×8);
  - control: `control_tip.log`;
  - reverts: `revert_*.diff` and `revert_*.log`;
  - volumes: `volumes.*`.

SAFE
