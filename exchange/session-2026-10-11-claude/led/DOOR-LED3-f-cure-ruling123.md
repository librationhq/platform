# DOOR-LED3-f: second door under ruling 123 over the LED-3 cure delta (worker 4890)

*Disclosure by the hand: the agent returned this report as its hand-back text and wrote no file. Extracted by script from the agent's own transcript and saved verbatim on 2026-10-11, unedited below the rule.*

----

**Subject.** `claude/led3-shadow-refusal-4873`, delta `b51c980b4` → `a0b48b8a85ac95f665510397c832ba4a3d88eb2a`. Worktree W = `/Users/deepankerseth/Work/.libration-platform-worktrees/led3-shadow-4873`. I built none of it.
**Clock.** `date` printed `Sun Oct 11 05:08:48 IST 2026` at the start and `05:14:59 IST` at the last check.
**What I wrote.** Nothing in W. `git -C W status --porcelain --ignored` printed nothing after my runs, `find W -name __pycache__` printed nothing, and HEAD is still `a0b48b8a8`. My scratch is `…/scratchpad/4890/`. Door 4886's scripts were copied to `4890/d4886/`; I wrote nothing under 4886's directory. I made a `git archive` copy of `a0b48b8a8` with the walled paths excluded. A `grep -cE` over the walled patterns printed `0` (rc 1). I opened no walled path, and no search printed a line from one.
**Ruling 123's question** (`exchange/RULINGS_2026-09-30.md:15`): does this change "bind unreviewed bytes or weaken the instrument?"

## Answer: NO

### It binds no unreviewed bytes
**(a) The `tools/stranger.py` pin** (`4890/pins.py`):
- b51c980b4's blob `15656906…` plus `git diff b51c980b4 a0b48b8a8 -- tools/stranger.py` through `patch -p1` (rc 0) gives `e8e8c995ede142ce298e6e03a0ad32828b68e92306fc18a02d5205d9b7e9218b`.
- That value is `True` against each of the three: the new postimage value, the HEAD blob and the W file.

**(b) The other 14 postimage values:**
- Old postimage `abda5c06…` against new postimage `63d7cf94…`:
  - `non-files keys equal True`;
  - `file keys equal (order) True 15`;
  - `values changed old->new ['tools/stranger.py']`.
- The checker `66defa4a` and the guard `b990539e` each equal the old postimage, the HEAD blob and the W file (`True` ×3 each).
- Against the current register (`288e00212f35…`, the same at BASE):
  - `top keys equal True`, `reviewed_base equal True` (`ac26388c`), `required_ids equal (order) True 6`;
  - `added ['tools/ledger_disposition.py'] removed [] unchanged 12`;
  - the new postimage's digests that differ from the TIP blob or the W file: `[]` and `[]`.
- Forward diff in the scratch copy: `apply --check` rc 0, `apply` rc 0, and `cmp` against the postimage rc 0. The applied register hashes to `63d7cf94…`.
- Inverse diff: rc 0, `cmp` against `git show a0b48b8a8:tools/stranger_sources.json` rc 0, and the result hashes back to `288e00212f35…`.

**(c) The new assertions bind nothing outside the tree** (`packages/spine/tests/test_stranger.py:419–437`):
- The contract comes from `stranger.check_source()` at run time (`:421`), and the files are copied from `stranger.ROOT` (`:422–426`).
- The plant `tools/ledger_disposition` goes into `self.root/source` (`:429`). `self.root` is a `TemporaryDirectory` with `addCleanup` (`:18–21`).
- The only literals are the two refusal strings (`:432`, `:436–437`). No digest or fixture is pinned.

**(d) Files touched** (`4890/sealed.py`, which reads `SEALED` at `tools/session.py:108`, 12 entries):
- The changed files are the 4 under `exchange/led3-shadow-refusal-2026-10-11/`, plus `test_stranger.py` and `tools/stranger.py`.
- `changed ∩ SEALED []`.
- `changed ∩ current bound ['tools/stranger.py']` and `changed ∩ postimage bound ['tools/stranger.py']`.
- `HANDOFF.md` numstat is `40 0`, so it is append-only.

### It does not weaken the instrument
**(a) `check_source`** (`4890/astcmp.py`):
- **Units:** `tools/stranger.py` has 44 units before and after: `removed [] added [] changed ['check_source']`.
- **Signature:** `args equal True`, no decorators.
- **Statements:** 11 before and 11 after, with `differing stmt indexes [9]`. That one statement is the second loop (`tools/stranger.py:164–171`). `loop iter/target equal True True`, so the verifier exemption (`:164`) is unchanged.
- **Unchanged:** S1–S4 (`:134–154`) and N1 (`:161–163`).
- **Inside the loop:**
  - N2 (`:165–166`, `is_dir`) is now unconditional;
  - N3/N4 (`:168–171`) are unchanged in form but sit under `if root.resolve() == ROOT:` (`:167`).
- The other textual change is the `ponytail:` comment (`:158–160`).

**The production path keeps N3/N4.**
- `ROOT = Path(__file__).resolve().parents[1]` (`:25`), so the condition is true for the default root.
- Every caller other than the drift witness uses that root: `tools/stranger.py:187`, `:203` and `:255` (the default), and `tools/stranger_ceremony.py:91`. The ceremony passes its own `ROOT`, which is the same directory resolved (`stranger_ceremony.py:16`).
- For the import root the set of refusals is unchanged. Only the order moves: `is_dir` is now tested before `find_spec`, with the same message.

**Against LED-2 (`5394d7f0e`):**
- `LED-2 check_source stmts 8; LED-2[:-1] == TIP[:7] True; return equal True`.
- After LED-2's prefix, the tip adds only `[('Assign', 161), ('If', 162), ('For', 164)]`.
- So for a clone root the instrument now has strictly more than at LED-2: N1 and N2, where LED-2 had no shadow clause at all.

**Against b51c980b:**
- For a clone root the instrument has strictly less than at b51c980b: N3/N4 no longer run.
- What N3/N4 did for a clone root there was the refusal of the refused round. It compared `find_spec`'s import-root origin with `clone/name`, so it always refused "shadowed" whatever the clone held. That was door 4886's B1 mechanism.
- It took away nothing that existed at LED-2.

**(b) B1 is cured.** Scratch copy of `a0b48b8a8` with the forward diff applied (`cmp` rc 0):
- **Unsabotaged:**
  - `test_stranger`: `Ran 35 tests in 5.732s` / `OK`.
  - The frozen caller, run verbatim from `POSITIVE-CHECK-SOURCE-CALLER.md:8`: `check_source OK; files bound: 15`, RC 0.
- **Door 4886's `sabotage.py` applied** (diff `154c154`: the `raise` becomes `pass  # SABOTAGE 4886: digest clause gutted`):
  - `test_stranger`: `Ran 35 tests in 5.392s` / `FAILED (failures=1)`.
  - The failure: `FAIL: test_source_drift_and_loader_error_refuse_before_execution` / `AssertionError: 'source is shadowed: tools/ledger_disposition.py' != 'source differs from reviewed contract: packages/[40 chars]s.py'`.
  - At b51c980b the same sabotage was `OK` (door 4886, B1).

**(c) The tests were not weakened** (`4890/asserts.py`):
- Assertion calls went from `103 -> 106` (+3), and `test methods 35 -> 35`.
- `removed methods [] added []`.
- `changed counts {'…test_source_drift_and_loader_error_refuse_before_execution': (3, 6)}`.
- `Try nodes 0 -> 0` and `skip refs 1 -> 1`.
- `git diff -U0 … | grep -nE '(skip|try|except|pass\b|finally|return)'` matched only lines 11 and 16, and only on the substring `except` inside `refused.exception`. It found no `except` clause, skip or pass.

**(d) The other suites in the applied copy:**

| suite | result |
|---|---|
| `test_stranger_namespace` | `Ran 14 tests in 0.014s` / `OK` |
| `test_stranger_ceremony` | `Ran 14 tests in 62.153s` / `OK` |
| `test_suite_integrity` | `Ran 6 tests in 38.876s` / `OK` |
| `test_capability_ledger` | `Ran 4 tests in 4.856s` / `OK` |

For `test_capability_ledger`, `git add -A` in the copy produced an index of 1783 files. That equals the archive's 1783 file entries, and `comm` found no difference.

## BLOCKING
**None.**

## Advisory
- **A1. This answer covers exactly tip `a0b48b8a8` and postimage `63d7cf94…`.**
  - Any later change to `tools/stranger.py` moves its pin.
  - The forward diff applies to register `288e0021…` only. I did not measure main's register.
- **A2. Under the sabotage, the witness turns red through the directory plant left in place** (`test_stranger.py:429`), not through `Refused not raised`.
  - Either way it is red.
  - It depends on S4 (`:152–154`) running before N1/N2. Reordering them would turn it red, which fails closed.
  - It hard-codes the guard's name, as door 4886's A3 already noted.
- **A3. N3/N4 at the import root is still witnessed by the extension plant** (`test_stranger.py:368–382`).
  - That test runs a child whose default root equals its `ROOT` (`:365–366`).
  - I established this by reading only. I did not run a sabotage of the `find_spec` clause (the maker reports it red).
- **A4. Open routes, unchanged by this delta:** the `.resolve()` sub-clause still has no witness, and the routes the maker lists (`.pyc`, a `tools/<stdlib>.py` shadow, the unbound package `__init__`s, `sys.modules`) are still open.
  - A clone root now gets the filesystem clauses only. The `ponytail:` at `:158–160` says so.
- **A5. Disclosure:** I ran `git init` and `git add -A` in my scratch copies, and nowhere else.

## Could not verify
- The full oracle, CI, Python 3.12, Linux and Docker were not run (forbidden or not provided). I ran Python 3.14.3.
- I did not re-run the other rows of the maker's sabotage table.
- I did not read `HANDOFF.md`'s 40 added lines beyond their numstat.
- Main's register, and anything remote (no fetch).
- **The report file was not saved.** I did not attempt it: the harness instructs sub-agents not to write report `.md` files, and that outranks the brief's "also try". The intended path is `/Users/deepankerseth/Work/Libration AI Platform/.claude/worktrees/libration-phase-1-784211/exchange/session-2026-10-11-claude/led/DOOR-LED3-f-cure-ruling123.md`; the hand must save this text there.

SAFE
