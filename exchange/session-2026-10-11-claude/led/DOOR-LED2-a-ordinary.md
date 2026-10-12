# DOOR-LED2-a — the ordinary door over LED-2 (worker 4867)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** Branch `claude/led2-guard-witness-4861`, tip `5394d7f0e3022df85c1394bbf85b1697bac66e2c`. The branch is three commits (`3ce4f232a` → `30436a3b5` → `5394d7f0e`) on `73280ee01b5b…`. That commit's parent is `a2eed0dfb42a…` (from `git rev-parse 73280ee01^`). I built none of it.

**Where I worked.** W is `/Users/deepankerseth/Work/.libration-platform-worktrees/led2-guard-witness-4861`. Scratch is `…/scratchpad/4867/`. In scratch, `gut/` is `git archive 5394d7f0e` with the walled paths excluded by pathspec, plus its own `git init` index of 1779 files. Python 3.14.3.

**How W stands at the end (04:18 IST by `date`).** `git -C W status --short --ignored` printed nothing, and HEAD is unchanged.

**Report file not saved.** The harness tells sub-agents not to write report `.md` files, and I have no Write tool. Saving through the shell would route around that instruction, so I did not attempt it. This text is the whole report: please save it verbatim at `exchange/session-2026-10-11-claude/led/DOOR-LED2-a-ordinary.md`.

## Mandate, item by item

**1. The delta.** `git diff --numstat 73280ee01 5394d7f0e`:

| added | deleted | file |
|---|---|---|
| 144 | 0 | `…/HANDOFF.md` |
| 28 | 0 | `…/REGISTER-POSTIMAGE.json` |
| 21 | 0 | `…/REGISTER.forward.diff` |
| 21 | 0 | `…/REGISTER.inverse.diff` |
| 89 | 3 | `packages/spine/tests/test_capability_ledger.py` |
| 5 | 3 | `tools/ledger_disposition.py` |
| 5 | 1 | `tools/stranger.py` |

- `--shortstat`: `7 files changed, 313 insertions(+), 7 deletions(-)`.
- **Sealed set.** main's `tools/session.py:108-121` lists 12 sealed paths, and none is touched. No canon file (LAW 3's list) is touched either.
- **The register.** `git diff --quiet 73280ee01 5394d7f0e -- tools/stranger_sources.json` exited 0. At HEAD its sha256 is `288e00212f35ca264750b96dfd89b6c5f5b3607206898dd91031811a2a15e6f3`.

**2. The witness (`3ce4f232`).**
- **Additions only.** numstat is `85 0`.
- **Pre-existing code unchanged.** I compared `ast.get_source_segment` of every method at `73280ee01`, `3ce4f232` and `5394d7f0e`. `setUpClass`, the three existing tests and `_refusals` are byte-identical at both later revisions.
- **The lies are real.** Each planted lie goes through `self._refusals(ledger, id_text)` (`test_capability_ledger.py:1329`). That method hands the in-memory text to `validate_disposition(ledger_text=text, ids_text=ids, …)` (`:1358-1365`).
  - The artifact and source lies patch `disposition._read_fixed`. The loader reaches it as a module global (`ledger_disposition.py:807`), and so does the bound source reader (`:837`). The patch therefore reaches the real path.
  - The `APPROVED_INPUTS` it reads are the real ones: 3 artifacts and 25 sources, every source with `bytes`.
- **The reds, re-driven in `gut/` (never in W).**
  - **Control first:** `Ran 4 tests in 4.599s` / `OK`.
  - **(a)** `validate_disposition = lambda **kw: []` appended. Exit 1, `Ran 4 tests in 2.210s` / `FAILED (failures=5)`, and `test_the_LEDGER_tells_the_truth … ok`. Verbatim:
    - `AssertionError: Lists differ: [] != ['LED1 ROW_CLAIM_MISMATCH [L-S1]']`
    - `AssertionError: Lists differ: [] != ['LED1 STATE_MISMATCH [AC-9]']`
    - `AssertionError: Lists differ: [] != ['LED1 IDS_MISMATCH']`, twice
    - `AssertionError: Lists differ: [] != ['LED1 SOURCE_MISSING [4834]']`
  - **(b)** `ledger_disposition.py:814` replaced by `if False:` (the diff shows that one line). Exit 1, `Ran 4 tests in 5.080s` / `FAILED (failures=3)`, and the truth test `ok`. Verbatim:
    - `['LED1 SCHEMA [baseline]'] != ['LED1 BASELINE_MISMATCH [baseline]']`
    - `['LED1 SCHEMA [map]'] != ['LED1 BASELINE_MISMATCH [map]']`
    - `['LED1 RENDER_MISMATCH'] != ['LED1 BASELINE_MISMATCH [view]']`
  - **(c)** `return refusals` inserted after `:1353`. Exit 1, `Ran 4 tests in 1.377s` / `FAILED (failures=8)`, and the truth test `ok`. All eight read `[] != ['LED1 …']`, one per lie: the five from (a), plus `BASELINE_MISMATCH [baseline]`, `[map]` and `[view]`.
  - Each file was restored by `cp` from a saved original, and `cmp` exited 0 each time.
- **Unsabotaged, in W.** `env -C W PYTHONDONTWRITEBYTECODE=1 python3 -m unittest packages.spine.tests.test_capability_ledger -v` exited 0: `Ran 4 tests in 4.928s` / `OK`.
- **No RED row.** In `gut/` I changed the filter to a state that does not exist. The result was `ERROR … StopIteration`, `FAILED (errors=1)`. It fails closed.
- **Can it pass vacuously? I found no way.**
  - The control requires `[]`, and every other lie requires exactly one code with its id.
  - A `.replace` that matches nothing leaves its lie unplanted, and the expected code is then missing, so the test goes red.
  - The artifacts generator cannot come up empty: the loader's closed schema requires the three `ARTIFACT_PATHS` keys (`:778-784`).
  - A changed `LED1 ` prefix turns every lie red.

**3. The comments (`30436a3b`).**
- **AST check.** I compared `ast.dump` at `3ce4f232` against `30436a3b`.
  - Checker: raw AST equal `True`.
  - Guard: raw `False` and, with docstrings stripped, `True`. The only difference is the module docstring.
- **The pin history is true.**
  - `git show 7bd83e50:exchange/CAPABILITY_LEDGER_IDS.txt` has 212 lines, and they equal the tip's first 212 (`prefix equal True`). The tip has 320.
  - Using `_pin`'s definition (`:760-764`), the first 212 hash to `d32f7bb4d2efb006…`. That equals main's `IDS_PINNED = (212, "d32f7bb4…")` (main `:260`).
  - All 320 hash to `0aebd07356ad0231…`, which is the tip's pin (`:276`). `73280ee01:…:260` already carries 320, so "the LED-1 integration advanced it to 320" is true.
- **The guard's new comment is true.**
  - `ledger_disposition.py:20-22` says all 25 sources carry path, bytes and sha256.
  - `ref` is compared by equality only (`:835`) and is never resolved.
  - None is refused at `:775-776`.

**4. The binding (`5394d7f0`).**
- **The code change.** `tools/stranger.py:144-148` adds `'tools/ledger_disposition.py'` to the set. Coverage goes from 14 to 15: the current register has 14 files, and the cured `check_source` prints 15.
- **The postimage checks out.**
  - All 15 digests equal sha256 of the HEAD blobs (mismatches `[]`). The worktree bytes equal the HEAD blobs.
  - Added: `tools/ledger_disposition.py`. Changed: the checker and `tools/stranger.py`. Removed: none.
  - `reviewed_base` and `required_ids` are equal to the current register's, and the key order is the same.
  - HANDOFF.md's serializer `json.dumps(v, indent=2)+"\n"` (`HANDOFF.md:67`) reproduces the current register byte for byte (2603 bytes) and the postimage (2706 bytes).
  - Note that `stranger_capture.encoded` (sort_keys) reproduces neither file. The register's serializer is HANDOFF's, not capture's.
- **Apply and revert in `gut/`.**
  - `git apply --check` exited 0, then `apply` exited 0, then `cmp` against the postimage exited 0. The sha256 was `6802d3fd…`.
  - The frozen caller exited 0 and printed `check_source OK; files bound: 15`.
  - `test_stranger`: `Ran 34 tests in 4.342s` / `OK`.
  - The inverse diff exited 0, gave back sha256 `288e00212f35…`, and `cmp` against W's register exited 0.
- **The binding bites.** With the postimage applied plus sabotage (a), the caller exits 1 with `Refused: source differs from reviewed contract: tools/ledger_disposition.py`.
- **At HEAD, without the register.**
  - The frozen caller in W exits 1, and its last line is `packages.spine.tests.stranger_capture.Refused: source contract coverage changed`.
  - `test_stranger` in `gut/`: `Ran 34 tests in 1.350s` / `FAILED (errors=44)`. All 44 errors end in that one Refused line (`uniq -c` gives 44).
  - They fall in 8 methods (2 + 18 + 1 + 1 + 16 + 4 + 1 + 1), exactly as HANDOFF.md:98-105 lists them.
  - This red is honest. The coverage-set check (`stranger.py:149-150`) comes before the digest loop, and the register is untouched.
- **Is it the only red? In the modules I could find, yes.**
  - `test_suite_integrity`, run in W: `Ran 6 tests in 34.029s` / `OK`.
  - Three test modules import the stranger tools (`git grep`). `test_stranger` is the red one. `test_stranger_ceremony` and `test_stranger_namespace` (in `gut/` at HEAD) give `Ran 28 tests in 52.642s` / `OK`.
  - `stranger_ceremony.source_identity` calls `check_source`, but only from the CLI verify path (`tools/stranger_ceremony.py:321`).

**5. Disclosure.**
- **The 313 added lines.** I extracted them hunk-aware (exactly 313) and ran main's `packages/spine/pii.py` over them. `non_fictional_pii` returned `[]`, with EMAIL 0, PHONE 0 and dialling 0.
- **Other shapes.** I regex-scanned the added lines for absolute paths, URLs, hostnames, IPs, AWS/GitHub/`sk-` keys, private keys, bearer tokens and secret assignments. I also scanned for vault names, walled paths, the ⌁/⚑ glyphs and the account's name and handles. Zero hits. HANDOFF.md therefore carries no private coordinate.
- **The commit messages.** They give `['email']` from three hits, and all three are `noreply@anthropic.com` in the standard `Co-Authored-By` trailer. That trailer appears 94 times in main's last 60 commit messages. The author email is ordinary git metadata. It is not added content, and I do not print it.

**6. Facts the landing message may claim, each re-derived above.**
- The range: 3 commits on `73280ee0`, `7 files changed, 313 insertions(+), 7 deletions(-)`.
- The witness is +85/−0, and the module goes from 3 tests to 4: `Ran 4 tests … OK`.
- The reds are failures 5, 3 and 8, with the truth test green in each.
- The comments are AST-equal (the checker raw; the guard outside its docstring).
- The pin moved 212→320, from `d32f7bb4…` to `0aebd073…`.
- Coverage moved 14→15, and the postimage's 15 digests equal the HEAD blobs.
- The register sha256 moves from `288e0021…` to `6802d3fd…`.
- The red at HEAD is 44 errors in 8 of 34 methods, and the cure gives `Ran 34 … OK` and `files bound: 15`.
- Lines, bytes and sha256 prefixes of all 7 files match the maker's list, e.g. checker `1376 76403 66defa4a48d8d23f`. `CODES` has 26 members, and the witness plants 5 distinct codes across 8 lies plus a control.
- **Carry no timings.** The 5394d7f0 commit message says suite-integrity took 35.322 s; the maker's report says 36.797 s; I measured 34.029 s.

## BLOCKING

**None.**

## Advisory

- **A1. This tip cannot land alone, and the gate enforces that.** At HEAD, `test_stranger` is red with 44 errors and the frozen caller refuses. The `spine-statespec` sweep runs `test*.py`, so a landing of `5394d7f0` without `REGISTER.forward.diff` goes red. That fails closed.
  - My SAFE covers the branch landing **together with** the prepared register, exactly as verified in item 4.
  - Under ruling 123 (`exchange/RULINGS_2026-09-30.md:15`) the re-binding also owes a second door's written NO (whether it binds unreviewed bytes), one digest per file (HANDOFF's table supplies these), a register entry, a revert path and his digest.
  - Ruling 64(b) (`RULINGS_2026-09-24.md:78`) owes a third door of bypass vantage, because the checker and `tools/stranger.py` are instruments.
  - Ruling 64(c) owes the `CHECKER_CHANGES.md` entry. The maker rightly left it to the hand.
- **A2. The binding doubles the re-pin cost that the earlier doors named (4845 A2, 4847 A4).** Any edit to one of the 25 pinned sources (e.g. `PRESUMED_RULINGS.md`, `ARCHITECTURE.md`) forces an `APPROVED_INPUTS` re-pin. That re-pin changes a file that is now bound, so `check_source` refuses (`stranger.py:151-153`) until the register is re-bound under ruling 123 and ruling 194's permission rule. Nothing is weakened; this is an availability and review-load cost for the orchestrator to weigh.
  - In the other direction it is a security gain. Door 4847 A2's "re-pin in the same tree satisfies the guard" now also needs a register re-binding with two doors.
- **A3. The "external" wording remains (door 4847 A2).** The `_refusals` docstring at `test_capability_ledger.py:1350` still says "externally pinned", byte-identical to the base. The guard keeps similar phrases at `:165`, `:424-427`, `:773`, `:780` and `:815`.
  - Unit 3's new sentences are true. These are out of its list, and they are cosmetic.
- **A4. The witness's ceiling is 5 of 26 codes.** It is marked `ponytail:` in rule 25 (`:139-141`). On the doctrine's signal test: once the register is applied, `check_source` refuses any byte change to the guard or the checker, sabotages included.
  - The witness's distinct signal is behavioural. It turns red on a gutting that arrives inside a lawful re-binding, and the digest refuses lawful and unlawful changes alike. On that reading it keeps its signal; it is not decoration.
- **A5. HANDOFF.md's authority line is incomplete.** `HANDOFF.md:123-127` cites ruling 194 through `exchange/HANDOFF-2026-10-01-usage-limit-stop.md:152` ("his act, not yet made"). It does not cite the ruling's own record (`RULINGS_2026-09-30.md:444-446`) or name ruling 123's five conditions, which ruling 194 leaves unchanged.
  - The base `73280ee0` re-bound the same register under the Q93 founder release, not under ruling 194. Whether the permission rule exists today is not established by me (see Could not verify).
- **A6. A brief citation is wrong.** The brief places ruling 123 in `RULINGS_2026-09-24.md`. It is in `RULINGS_2026-09-30.md:15`; ruling 64 is at `RULINGS_2026-09-24.md:78`.
- **A7. My own slips, none of which changed content.**
  - One read-only command began with a `cd` into W, in a chain (the §8 E-3 class). Every git call in it used `-C` anyway.
  - One `echo ====` failed under zsh `=` expansion.
  - I did not open `DOOR-LED2-c-ruling123.md`, which sits beside the reports; I kept this judgment independent.

## Could not verify

- Python 3.12 (CI's) was not run; every run here was Python 3.14.3. The full oracle, CI and Docker were not run (forbidden).
- The whole `packages/spine/tests` sweep at HEAD was not run, so other modules that scan tracked files (e.g. `test_fictional_register`, `tools/archmap.py --check`) are not observed on this tip. My item-5 scan used main's patterns directly.
- Whether ruling 194's permission rule exists on 2026-10-11. I read no harness settings file; that is outside this brief.
- `check_landing` over the eventual landing message: no such message exists yet, and these commits carry no `Landing-Basis` trailer.

SAFE
