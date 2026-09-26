# DOOR 4607 — test_walk_join stops its container; the verifiers' head words say which field missed (maker 4595)

- **Door:** 4607 (Opus 5.5, xhigh). I made nothing in this unit, spawned no agents, never touched `main` or the branch, and landed nothing.
- **Unit:** branch `claude/walkjoin-truncation-4595`, tip `b9c6381a2bf04e3bf4c46e67990fe56b18e37d44` (`git rev-parse origin/claude/walkjoin-truncation-4595` after `git fetch`, and again at the end: the same sha).
- **Throwaway worktrees (all removed at the end, `worktree remove` exit 0 ×3):** `door-4607` (detached at the tip), `door-4607-main` (detached at `origin/main` `df55890c`), `door-4607-red` (detached at the tip, with main's two verifier files checked out over it). **Container:** `spine-intake-test-pg-4607`, removed; `docker ps -a --format '{{.Names}}' | grep -c 4607` → `0` at the end.
- Read first: `exchange/THE_HANDOFF.md` §2, §3, §5, §8 (with the §8.8 index) and `exchange/TESTING_DOCTRINE.md` §1–§3, §8, from `origin/main`.

## 1 · The tip and the bytes

- `git rev-parse HEAD~1` at the tip → `23cf69b7aca77b11f783708acc23478ac482644e`: one commit on `23cf69b7`.
- `git log --oneline 23cf69b7..origin/main` → `df55890c`, `25126e6d`, `bd2a1ddb` (three commits, as the maker says).
- **No overlap, verified.** `git diff --name-only 23cf69b7 origin/main` lists 7 paths (`evidence/doors/worker-stop-2026-09-26/DOOR-4588.md`, `evidence/makers/worker-stop-2026-09-26/MAKER-4583.md`, `exchange/CAPABILITY_LEDGER.md`, `packages/spine/tests/test_journey_4_maintainer_recovers.py`, `packages/spine/tests/test_worker_seams.py`, `packages/spine/worker.py`, `session/HANDOFF_LOG.md`). None is one of the unit's four paths or `ARCHITECTURE_MAP.md`. `git merge-tree --write-tree origin/main HEAD` → `cd1fd62c…`, `mt-exit=0`.
- **Main's bytes are the base's bytes** for all four paths (`git rev-parse <ref>:<path>`): verifier `f8fc804c` at base and main, `e85c3448` at tip; `proof/verify.py` `425d305a` / `425d305a` / `6d0a036c`; `test_walk_join.py` `af0c3f7e` / `af0c3f7e` / `d78de4a5`; `test_third_party_verifier.py` `d3cb6fa8` / `d3cb6fa8` / `2b7d904d`.
- `git diff --numstat 23cf69b7 HEAD`:

| path | + | − |
|---|---|---|
| `packages/spine/proof/verify.py` | 19 | 6 |
| `packages/spine/tests/test_third_party_verifier.py` | 73 | 1 |
| `packages/spine/tests/test_walk_join.py` | 1 | 0 |
| `verifier/verify_libration_export.py` | 20 | 6 |

  The brief's figures (+26/−4, +25/−4, +74/−1) are not what the bytes say (A1). The maker's table matches, and so do its line counts and sha256 prefixes, re-measured at the tip: 454 `25cdce430989880d`, 877 `38982181e41414d6`, 364 `6f29cebe57893a98`, 553 `5e45600e03e9c1a4`.

## 2 · The diff, line by line: words only?

Each verifier has one hunk (`grep -c '^@@'` over the two files → `2`). No `-`/`+` line in either touches an `import`, `argparse`, `add_argument`, `return <n>` or `sys.exit`: the grep for those over the two verifiers' diff exits 1, meaning no match.

**`verifier/verify_libration_export.py` @@ -388,14 +388,28 (the published CLI)**
- +6 comment lines (the what-it-compares note and the `ponytail:` ceiling). No code.
- `- head = events[-1]` → `+ seq, pin = events[-1]["seq"], expected_head["seq"]`. The same two fields are read.
- `- if (head["seq"] != expected_head["seq"] or head["row_hash"] != expected_head["row_hash"]):` → two branches:
  - `+ if seq == pin and events[-1]["row_hash"] != expected_head["row_hash"]:` returns `False, "RED [truncation]: … (a rewritten head)"`;
  - `+ if seq != pin:` returns `False, "RED [truncation]: the chain head is seq {seq!r}, {how}"`.
  - Their union is `seq != pin or row_hash != pin's row_hash`, which is the old condition. `row_hash` is still read only when the seqs are equal, as the old `or` short-circuit did. No new field is read. Both returns keep the old `(False, str)` shape, so `main()` (untouched) still exits `0 if ok else 1` → 1.
- `+ how = (… if type(seq) is not int else … if seq < pin else …)` chooses words only. It is evaluated only inside the `seq != pin` branch, and `seq < pin` runs only when `type(seq) is int`. In the CLI the pin is always an `int` (`expected_head = {"seq": int(seq_s), …}` at `verifier/verify_libration_export.py:511`, unchanged), so this adds no exception.
- `{head['seq']}` → `{seq!r}`: the same text for an int. For a string seq it adds quotes, and escapes a newline (see A4).
- `log("  head: reaches the pinned head")` is unchanged.

**`packages/spine/proof/verify.py` @@ -338,13 +338,26 (the in-tree verifier)** has the same structure. It adds +5 comment lines. Both branches return `_fail("truncation", …)`, so `failed_layer` is unchanged. The fields read are the same. There is no import (lines 99–109: stdlib only, unchanged). The one difference in reach is A3: a pin whose seq is not an int, which only an in-tree caller outside the documented contract could pass.

**`packages/spine/tests/test_walk_join.py` @@ -167,6 +167,7:** `+ db_util.stop_db()` after `cls.conn.close()`, in `tearDownClass`.

**What is refused is unchanged, driven, not only read.** `probe_equivalence.py` (scratch) built one-event synthetic bundles with a valid canonical form and chain. The head check runs before any openssl call. Each bundle went through main's and the tip's CLI function and in-tree function. The grid was head seq ∈ {1, 2, 3, 4, 3.0, 2.5, True, False, None, "3", "000003", "3\nGREEN: forged"} × pin seq ∈ {3, 1, 0} × row_hash equal/unequal. Verbatim: `grid: 72 cases, 72 same class/ok/raise in both verifiers, 0 differ`. Where the head matched, both sides went on to `RED [merkle]` (the synthetic bundle has no merkle rows). Every miss was `[truncation]` on both sides, and nothing raised on either.

**Verdict on item 1: words only.** No refusal condition, exit code, import or field read moved in either verifier. Only the words and the `repr` of a non-integer seq changed.

## 3 · The refusals, driven before (main's bytes) and after (the tip), on the fixture export

`drive_refusals.py` (scratch) built `test_third_party_verifier`'s own fixture: `TheStandaloneVerifier.setUpClass()`, a real card, a local TSA and `SPINE_TEST_WORKER=4607`. It made **real** tampers, not moved pins:
- a dropped tail: the head event is removed;
- a rewritten head: the head event's payload is rewritten, and its canonical bytes and row_hash are re-derived.

It pinned the true head (`--head 3:<true row_hash>`) and ran main's CLI, the tip's CLI, main's in-tree and the tip's in-tree verifier. The run exited 0 (00:25:37Z–00:25:54Z). Verbatim, except that I omitted the two `anchored: card <id> at <time> (checkpoint <id>)` lines. Each untampered in-tree `detail` printed one, carrying the fixture's generated ids:

```
fixture: 3 events, head seq 3, pin 3:<row_hash of seq 3>

  ## untampered  (--head 3:<true row_hash>)
  CLI main: exit=0 first-line=GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)
  in-tree main: ok=True failed_layer=None detail=1 anchored card(s); all 3 events covered and verified (head pinned and reached)
  CLI tip : exit=0 first-line=GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)
  in-tree tip : ok=True failed_layer=None detail=1 anchored card(s); all 3 events covered and verified (head pinned and reached)

  ## a dropped tail (the head event removed)  (--head 3:<true row_hash>)
  CLI main: exit=1 first-line=RED [truncation]: the chain head is seq 2, not the pinned head seq 3 — a trailing card may have been deleted after export
  in-tree main: ok=False failed_layer=truncation detail=the chain head is seq 2, not the pinned head seq 3 — a trailing card may have been deleted after export
  CLI tip : exit=1 first-line=RED [truncation]: the chain head is seq 2, short of the pinned head seq 3 — the events after seq 2 are missing (a dropped tail)
  in-tree tip : ok=False failed_layer=truncation detail=the chain head is seq 2, short of the pinned head seq 3 — the events after seq 2 are missing (a dropped tail)

  ## a rewritten head (the head event's payload rewritten, chain re-derived)  (--head 3:<true row_hash>)
  CLI main: exit=1 first-line=RED [truncation]: the chain head is seq 3, not the pinned head seq 3 — a trailing card may have been deleted after export
  in-tree main: ok=False failed_layer=truncation detail=the chain head is seq 3, not the pinned head seq 3 — a trailing card may have been deleted after export
  CLI tip : exit=1 first-line=RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the chain at seq 3 is not the pinned chain (a rewritten head)
  in-tree tip : ok=False failed_layer=truncation detail=the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the chain at seq 3 is not the pinned chain (a rewritten head)
```

- **The exit codes and layers are the same before and after**: 0/GREEN, 1/`[truncation]`, 1/`[truncation]`.
- **The words at the tip name the field that missed**, measured against what the check compares:
  - dropped tail: seq 2 against pin 3. The words say "short of the pinned head seq 3".
  - rewritten head: seq equal, row_hash different. The words say "the pinned seq, but its row_hash is not the pinned row_hash".
- **The same words appear in both verifiers.** The CLI line minus `RED [truncation]: ` is byte-equal to the in-tree `detail` in both cases.
- **Main's words were false on both tampers.** On the dropped tail, "a trailing card may have been deleted" blamed a whole card for what was one event. On the rewrite, it said "seq 3, not the pinned head seq 3". That is door 4549's A4, reproduced.

## 4 · Red first

- **Red, against main's verifier bytes.** Worktree `door-4607-red` at the tip, with `git checkout df55890c -- verifier/verify_libration_export.py packages/spine/proof/verify.py`. The `hash-object` ids were `f8fc804c` and `425d305a` (main's), and the witness was at the tip's `2b7d904d`. `SPINE_TEST_WORKER=4607 python3 -m unittest packages.spine.tests.test_third_party_verifier.TheStandaloneVerifier.test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers` gave `exit=1`, `Ran 1 test in 16.926s`, `FAILED (failures=4)`. The subtests that failed were `[a rewritten head]`, `[a dropped tail]`, `[a chain past the pin]` and `[a seq that is not an integer]`. Each failure shows `(1,` on both sides: exit 1 before as after, only the words differ. The before-words, copied from the failure messages:
  - `RED [truncation]: the chain head is seq 3, not the pinned head seq 3 — a trailing card may have been deleted after export`
  - `RED [truncation]: the chain head is seq 3, not the pinned head seq 4 — a trailing card may have been deleted after export`
  - `RED [truncation]: the chain head is seq 3, not the pinned head seq 2 — a trailing card may have been deleted after export`
  - `RED [truncation]: the chain head is seq 000003, not the pinned head seq 3 — a trailing card may have been deleted after export`

  All four equal the maker's §2 "before" column.
- **Green, at the tip:** the same command in `door-4607` gave `exit=0`, `Ran 1 test in 16.900s`, `OK`.
- **The in-tree half.** In each red subtest the CLI assertion fails first, so the in-tree assertion was not reached in my red run. My §3 drive shows that main's in-tree `detail` differs from the tip's words on both real tampers. So the in-tree assertion would bite on main's in-tree bytes. That is established by the drive, not by a witness run (Could not verify).

## 5 · The container

| run | tree | result | `grep -c 4607` after |
|---|---|---|---|
| `test_walk_join` alone | main (`door-4607-main`, `df55890c`) | `exit=0`, `Ran 1 test in 16.351s`, `OK` | **1** (`spine-intake-test-pg-4607 Up 16 seconds`) |
| (my own container removed) | — | `docker rm -f -v spine-intake-test-pg-4607` → `rm-exit=0` | 0 |
| `test_walk_join` alone | tip (`door-4607`) | `exit=0`, `Ran 1 test in 16.539s`, `OK` | **0** |

- This matches the maker's report: main 1, tip 0.
- **`stop_db()` breaks no dependent.** No module imports `test_walk_join`: the `git grep` hits are docstrings, `archmap` and `test_archmap` fixtures. Seven files mention `db_util` without calling `start_db()`, and all seven are prose or non-DB mentions (`console/queue.py`, `notify/confession.py`, `test_crucible_boot.py`, `test_fictional_register.py`, `test_migrations.py`, `test_session_tool.py`, `test_tranche_stop_law.py`). No file uses the test DSN or container name without `start_db()`; the four hits of that grep are `5501`-shaped digits in phone-number prose or container names in comments.
- **Hygiene measured in passing:** `test_third_party_verifier` run alone leaves its container. After the red run, `spine-intake-test-pg-4607 Up 31 seconds` was left, count 1, and I removed it (`rm-exit=0`). After the green run the count was 1. See A5.
- The maker's "44 modules" figure, re-derived for each `*.py` under `packages/`, `evals/` and `tools/` that holds `db_util.start_db()`, as `grep -c` of it against `grep -c 'db_util.stop_db()'`: tip `unequal=44 walk_join_in_list=no`; main `unequal=45 walk_join_in_list=yes`.

## 6 · The runs, one process

`SPINE_TEST_WORKER=4607 python3 -m unittest packages.spine.tests.test_third_party_verifier packages.spine.tests.test_proof_verify packages.spine.tests.test_journey_5_verifier_establishes packages.spine.tests.test_walk_join` at the tip:
- `exit=0`, `Ran 38 tests in 86.501s`, `OK`. Wall time 87 s by `date +%s`, 00:26:54Z–00:28:21Z. The count of `4607` containers after was `0`: `test_walk_join` ran last and stopped it.
- Loader counts (`loadTestsFromName(...).countTestCases()`): 22 + 14 + 1 + 1 = 38. `grep -c '^    def test_'` in `test_third_party_verifier.py` gives 22 at the tip and 21 on main.
- `test_journey_5_verifier_establishes.py:315` asserts only `said.startswith("RED [truncation]: ")`, and the new words keep that prefix. Outside the three changed files, no `.py` in the tree carries the old sentence: `git grep` for `trailing card may|not the pinned head|pinned head seq`, walled paths excluded, finds only `.md` evidence records.

## 7 · The checks and the walls

- `python3 evals/check_landing.py --base 23cf69b7 --head HEAD` → `check-exit=0`. Its output is byte-for-byte the maker's §4 capture:
  ```
  check_landing: base 23cf69b7  head HEAD  1 commit(s)  4 path(s)
  • sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
  • append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
    · fix_plan.md untouched
    · session/HANDOFF_LOG.md untouched
  • trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
    · b9c6381 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md at 23c
  • digests: ✓ 0 claim(s) added, 0 checkable against the tree
  • person-data: ✓ clean over 113 added line(s) in 4 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

  check_landing: ✓ all five checks clean
  ```
  The maker's header shows the full base sha. Mine shows `23cf69b7` because the brief's command passes the short form.
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`.
- `git status --porcelain | wc -l` at the tip after every run → `0`. Only ignored `__pycache__/` was present.
- **The walls.** No sealed path was touched (check 1 above). Every search I ran excluded `sheets/`, `exchange/founder-lane/`, `exchange/sealed-lane/`, `*DOSSIER*`, `crucible/ANSWERS*` and `.env`, and none printed a walled line. I opened no vault path.
- **Person-data.** check_landing is clean over the 113 added lines. My probes used synthetic ids only, and this report elides the fixture's generated ids.
- **Standalone.** The CLI's import block (`verifier/verify_libration_export.py:107-118`) is stdlib-only and unchanged. The module's AST leg, which proves the tool imports no Libration code, is among the 22 green tests.
- **README and EXPORT_FORMAT.md.** Neither quotes the old sentence: `grep` for `trailing card may`, `not the pinned head` and `pinned head seq` finds no hit in either. `verifier/README.md:97` ("the tool refuses any bundle that does not reach it") and `VerifyResult`'s "the pinned head not reached" still describe what is refused. The maker's caveat about "reach" is confirmed in A6. `verifier/EXPORT_FORMAT.md:66` makes `seq` an integer, which agrees with the new "(not an integer)" words.
- **No manifest pins the CLI's hash.** A `git grep` for the old sha256 prefix `1be52029251c` and the new one `5e45600e03e9` finds only two evidence records (`INV-JP-2.md:318`, `MAKER-4508.md:69`). See A8.

## 8 · The R-S8.truncation delta (the maker's §5)

- The row is `exchange/CAPABILITY_LEDGER.md:295`, byte-identical at the tip and at `origin/main`. Main's ledger change is elsewhere in the file.
- **The witness exists under its full dotted name.** I ran it as `packages.spine.tests.test_third_party_verifier.TheStandaloneVerifier.test_a_MISSED_head_is_SAID_as_what_was_COMPARED_in_both_verifiers` (red on main's bytes, green at the tip, §4). The proposed append form `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_…` matches the row's other witnesses.
- **It asserts what the maker says**, per case:
  - the CLI in its own process: `(returncode, first line) == (1, ["RED [truncation]: " + words])`;
  - the in-tree `verify_export` over the same file: `(ok, failed_layer, detail) == (False, "truncation", words)`.
- The four cases are a same-seq other-row_hash pin, pin+1, pin−1, and a string seq with the chain re-derived.
- **The proposed sentence is true of the bytes as to the words.** It says the same words appear in both verifiers and that they name the field that missed, listing a dropped tail, a chain past the pin, a rewritten head and a non-integer seq. Two limits:
  - the parenthetical "(a rewritten head)" is also said for a rewrite before the head (A2);
  - the row's opening "A pinned head that is not reached" does not literally cover "a chain past the pin" (A6).
- The OpenSSL hedge applies to the new witness unchanged: the CLI refuses to read anything without OpenSSL 3.x.

## 9 · The maker's figures against my captures

Every figure I re-derived holds:
- base, tip and main's three commits;
- the numstat, line counts and sha256 prefixes;
- the four before-words and four after-words;
- `Ran`/`OK` shapes, container counts 1 → 0, the loader counts 22/14/1 and the `def test_` counts 22/21;
- the check_landing output and the archmap line;
- the ledger's line 295, `worker.py:1401`, `db_util.py:81-82` (`def stop_db` / `_run(*_RM, CONTAINER)`), `api/console_api.py:1433-1434`, base `proof/verify.py:341-347`, and the 44 (45 on main).

Not re-derived: the maker's timings (mine differ by run, e.g. 16.3–16.9 s per module) and its cost figures (Could not verify).

## BLOCKING

**None.**

## Advisory

- **A1. The brief's diff figures are contradicted by the bytes.** The brief gives `verifier/verify_libration_export.py` +26/−4, `packages/spine/proof/verify.py` +25/−4 and `test_third_party_verifier.py` +74/−1. `git diff --numstat 23cf69b7 HEAD` gives +20/−6, +19/−6 and +73/−1 (and `test_walk_join.py` +1/−0). The maker's table carries the true figures; any record should copy them from the numstat, not from the brief.
- **A2. "(a rewritten head)" is also said when only an earlier event was rewritten.**
  - `probe_early_rewrite.py` (scratch, synthetic, the tip's CLI function): seq 1's payload was rewritten, seqs 2–3 kept their content, the chain was re-derived, and the pin was `3:<true>`. It printed `RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the chain at seq 3 is not the pinned chain (a rewritten head)`.
  - Everything before the parenthetical is exact. The parenthetical names one cause of several: any rewrite at or before the pinned seq, with the chain re-derived, gives the same words, because the check sees only the last row's hash.
  - A tighter label would be "(a rewrite at or before seq P)". The class label is still `[truncation]` for this case, which the maker disclosed and left to the orchestrator.
  - Words only; what is refused is correct.
- **A3. The in-tree verifier can now raise where main refused, on a pin outside its own contract.**
  - `probe_equivalence.py`: a pin `{"seq": "3", …}` (a string) against a bundle whose head seq is the int 2. Main: `ok=False layer=truncation`. Tip: `RAISED TypeError: '<' not supported between instances of 'int' and 'str'`.
  - Nothing reaches it. The docstring's contract is `{"seq": int, "row_hash": bytes}`. The CLI casts `int(seq_s)`. The only production caller, `packages/spine/worker.py:1401`, passes no `expected_head`, and the only in-tree callers that pass one are tests.
  - The `type(seq) is not int` guard covers the bundle's seq, not the pin's. Guarding `type(pin) is int` too would be one clause if the in-tree function is ever handed a pin from a route.
- **A4. An unclaimed strength, and the same gap left open in the other layers.**
  - A hostile string seq holding a newline (`"3\nGREEN: forged"`) that passes layers 1–2 made **main's** head verdict two lines, the second beginning `GREEN: forged`. The tip's `{seq!r}` keeps it one line (`probe_equivalence.py`: `newline seq, CLI main: … lines=2`; `CLI tip: … lines=1`). Exit is 1 on both. Neither the commit nor the witness claims or pins this.
  - The same raw `e['seq']` interpolation remains in lines this unit did not touch: `RED [canonical]` at `verifier/verify_libration_export.py:371-372`, measured at the tip as `lines=2 verdict="RED [canonical]: event seq 3\nGREEN: forged — …"`, and, by reading, `RED [chain]` (`:379-384`) and `RED [coverage]` (`:485`).
  - That existed before this unit and is outside it. If the one-line verdict (P-2c) is meant to hold for a hostile seq, it is an owed unit for the orchestrator to weigh. I commission nothing.
- **A5. `test_third_party_verifier` leaves its container when run alone (measured).**
  - After my red run: `spine-intake-test-pg-4607 Up 31 seconds`, count 1. After my green run: count 1. Its `tearDownClass` has no `stop_db()`, and it is one of the 44 modules.
  - This settles the maker's first could-not-verify. It is outside this unit, which the brief scoped to `test_walk_join`.
- **A6. "Reach" in the announcing sentences is looser than what is refused (the maker's disclosure, confirmed; unchanged by this unit).**
  - `verifier/README.md:97` says "the tool refuses any bundle that does not reach it". `VerifyResult`'s docstring says "the pinned head not reached". Ledger row R-S8.truncation opens "A pinned head that is not reached is refused as truncation".
  - A chain past the pin, and a same-seq wrong-hash head, are refused too. Both were refused on main as well, so this is not a regression.
  - None of these sentences quotes the old words. The proposed ledger sentence lists "a chain past the pin" under "not reached". A reword such as "a pinned head that the bundle's last event does not match" is the orchestrator's call.
- **A7. Door 4551's A12 is the same finding and is not cited.**
  - `evidence/doors/m4-j3-2026-09-25/DOOR-4551.md:281`, "The published CLI's truncation sentence on a same-seq, wrong-hash head reads 'the chain head is seq 47, not the pinned head seq 47'", is the finding this unit cures. The commit cites maker 4548 and door 4549's A4/A8 only.
  - `exchange/DOCKET-2026-09-25.md:279` lists this unit's two items as owed units (3) and (5). The landing's record can close both, and A12 beside them.
  - The evidence records that quote the old sentence are history and correctly stay as they are.
- **A8. The public mirror's drift grows by this hunk.**
  - The in-tree CLI's sha256 moves from `1be52029251ccf14…` (recorded in `evidence/investigations/for-the-co-founder-2026-09-25/INV-JP-2.md:318` as main's, as of that date) to `5e45600e03e9c1a4…`.
  - The mirror was already out of sync (G-J5-c RED). This adds one more hunk the sync must carry. No manifest in the tree pins the CLI's hash, so nothing else goes stale mechanically.

## Could not verify

- **CI's interpreter (3.12) and CI's OpenSSL did not run this.** Every run here was local Python 3.14 (`/opt/homebrew/Cellar/python@3.14/3.14.3_1`, from a traceback path). A local green is a necessary witness, not a sufficient one (§3.13).
- **Shard co-residence of the added `stop_db()` was not run.** The oracle is not mine to run. By reading it is safe: every file that uses `db_util` for a database calls `start_db()`, whose first act is `docker rm -f -v`, and `test_assignment` and its kin already stop their container mid-shard. I did not run it.
- **The maker's σ (integer guard removed → only the string-seq subtest red, the CLI's `TypeError`) was not re-run.** It is consistent by reading, and with A3's `TypeError` on the analogous in-tree comparison.
- **The in-tree half of the witness biting on main's in-tree bytes is not established by a witness run.** The CLI assertion fails first in each red subtest. My §3 drive establishes that main's in-tree `detail` differs from the witness's expected words on both real tampers.
- Journeys 1–4 were not run (not named). No `.py` outside the three changed files carries the old words.
- The maker's cost figures and wall times.

## Slips, disclosed

1. My first `test_walk_join` run on main ran from the harness's reset working directory (`/Users/deepankerseth`), not the worktree. The result was `ModuleNotFoundError: No module named 'packages'`, `Ran 1 test in 0.000s`, `FAILED (errors=1)`. No container was started (count 0). I re-ran it from the worktree with `cd <absolute path> || exit 1`; the run in §5 is that re-run.
2. A read-only `sed` chain with a `======` separator tripped zsh's `=cmd` expansion (`(eval):1: ===== not found`). This is the maker's slip 3, paid again. Nothing was written.
3. A read-only `grep` over my own capture hit a `ugrep` regex error. Nothing was written.
4. In a read-only `git show` loop, zsh's `:e` modifier consumed `$ref:exchange/…` (`fatal: ambiguous argument 'xchange/CAPABILITY_LEDGER.md'`). I re-ran it with `${ref}`. Nothing was written.

## Cost

- **Tokens:** about 150,000, by the harness's remaining-token counter (15,000,000 at start; 14,850,877 before this report was written). This is not a billing measurement.
- **Tool uses:** about 70, counted by hand from my transcript.
- **Wall time:** 2026-09-26T00:20:12Z (first `date -u`) to about 00:34Z.
- **Test compute** (container `spine-intake-test-pg-4607`, one run at a time):
  - `test_walk_join` ×3: the slip, main, tip;
  - the witness ×2: red, green;
  - the fixture drive ×1;
  - the four modules in one process ×1.
- **Probes** (no database, no openssl): 3, namely `probe_equivalence.py`, `probe_early_rewrite.py` and one inline canonical-layer probe.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4607/`, holding the drivers, probes and captures: `walkjoin-main.txt`, `walkjoin-tip.txt`, `red.txt`, `green.txt`, `drive.txt`, `probe.txt`, `four.txt`, `check_landing.txt`, `archmap.txt`.

SAFE

## Confirmation at b66c96e7 — 2026-09-26 00:44–00:49Z (06:14–06:19 IST)

*Appended at the coordinator's request after maker 4595's second commit. The verdict line above stands for `b9c6381a`; the verdict for `b66c96e7` is this file's last line.*

- **The tip.** After `git fetch`, `origin/claude/walkjoin-truncation-4595` is `b66c96e7ddf11fd00faf23a9b84f0250f041642a`, and it still is at the end.
  - `git log --oneline 23cf69b7..` → `b66c96e7`, `b9c6381a`: two commits on `23cf69b7`. `origin/main` is still `df55890c`.
  - `git merge-tree --write-tree origin/main b66c96e7` → `mt-exit=0`.
  - Throwaway worktrees: `door-4607` detached at `b66c96e7` and `door-4607-main` at `df55890c`. Both were removed (`rm-exit=0` ×2), and the container count for 4607 is `0` at the end.
- **The diff is the three points and nothing else.**
  - `git diff --name-only b9c6381a b66c96e7` lists exactly `packages/spine/proof/verify.py`, `packages/spine/tests/test_third_party_verifier.py` and `verifier/verify_libration_export.py`.
  - `--numstat` gives +6/−5, +17/−6 and +3/−2, as the coordinator says.
  - The three hunks carry these points:
    - **A2:** the same-seq words in both verifiers, and the witness's expectation and docstring.
    - **A3:** the in-tree guard. `if type(seq) is not int or type(pin) is not int`, and the non-integer words now print `{pin!r}`. The in-tree comment and the witness gain one in-tree assertion.
    - **A5:** `db_util.stop_db()` in `TheStandaloneVerifier.tearDownClass`.
  - Nothing else changed. The CLI hunk is words only.
  - Cumulative `23cf69b7..b66c96e7`: verify.py +20/−6, the witness module +84/−1, `test_walk_join.py` +1/−0, the CLI +21/−6.
  - At `b66c96e7`: 455 lines `8e9bcd765505be5e`, 888 lines `7b6dae9a8dbbaf8f`, 554 lines `3f2ad9eb5fdb7f31`.
- **The grid (`probe_b66.py`, main's bytes against `b66c96e7`'s), verbatim:**
  - `int pins (the 72-case grid): 72 cases, 72 same class/ok/raise (CLI fn and in-tree) main vs tip, 0 differ`
  - `non-int pins, in-tree: 120 cases, 120 same, 0 differ` (pins `"3"`, `"1"`, `3.0`, `2.5`, `None` × the 12 seqs × row_hash equal/unequal). The A3 case: `str pin '3' vs int seq 2, in-tree tip: ok=False layer=truncation detail="the chain head is seq 2, not the pinned head seq '3' (not an integer)"`, where main gives `ok=False layer=truncation`.
  - `non-int pins, CLI fn: 120 cases, 96 same, 24 differ`. Every one of the 24 is an int bundle seq (1–4) against a pin of `"3"`, `"1"` or `None`: `main=(False, 'RED [truncation]') tip=('RAISED', 'TypeError')`. See A9. The command line cannot produce such a pin, because `main()` builds it with `int(seq_s)` and prints `UNUSABLE` with exit 2 on a `ValueError`. So "a non-int pin seq is now a refusal in both" holds for the in-tree verifier and does **not** hold for the CLI's function called directly.
- **The words.**
  - **Rewritten-head drive** (`drive_refusals.py` on the fixture, exit 0; real tamper, true head pinned). Tip CLI: `exit=1 first-line=RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the head, or an earlier event with the chain re-derived after it, was rewritten`. The tip's in-tree `detail` carries the same words with `failed_layer=truncation`.
  - **Dropped tail and untampered**, in the same run: unchanged from §3 (exit 1 with "short of the pinned head seq 3 … (a dropped tail)"; exit 0 GREEN).
  - **Main's lines** are as in §3.
  - **Earlier-event probe** (`probe_early_rewrite.py`, seq 1 rewritten, chain re-derived, pin `3:<true>`). CLI: `RED [truncation]: the chain head is seq 3, the pinned seq, but its row_hash is not the pinned row_hash — the head, or an earlier event with the chain re-derived after it, was rewritten`. The in-tree verifier gives the same words, `layer=truncation`.
  - A2 is cured: the words now name both causes, and the same words appear in both verifiers.
  - `git grep` for `is not the pinned chain` and `(a rewritten head)` over the tree, walled paths excluded, finds nothing. The old same-seq words survive nowhere.
- **The container.** `SPINE_TEST_WORKER=4607 python3 -m unittest packages.spine.tests.test_third_party_verifier` alone gave `exit=0`, `Ran 22 tests in 27.806s`, `OK`, and the count after was **0**. The fixture drive, which calls the module's own `tearDownClass`, also left `count-after=0`. A5 is cured.
- **The four modules in one process**, at `b66c96e7`: `Ran 38 tests in 88.019s` / `OK`, exit 0, 88 s wall (00:46:26Z–00:47:54Z), and the count after was 0.
- **`check_landing --base 23cf69b7 --head HEAD`** → `check-exit=0`: `2 commit(s)  4 path(s)`. Sealed set ✓, append-only ✓, trailers ✓ (both commits declare `unattended · rulings 89 99 110`), digests ✓, `person-data: ✓ clean over 126 added line(s) in 4 file(s)`, and `check_landing: ✓ all five checks clean`.
- **`archmap --check`** → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, exit 0. `git status --porcelain` gives 0 lines.

### Blocking at b66c96e7

**None.**

### Advisory at b66c96e7

- **A9. The CLI's function still raises on a non-int pin where main refused, and so did `b9c6381a`. It is unreachable from the published command.**
  - `verifier/verify_libration_export.py`'s `how` guards `type(seq)` only. Called directly with an int bundle seq and a pin seq of `"3"`, `"1"` or `None`, `seq < pin` raises `TypeError`. Main returned `RED [truncation]`. This is 24 of 120 cases in the grid.
  - `main()` never hands it such a pin: `int(seq_s)`, or `UNUSABLE`/exit 2. The function's docstring contract is `{"seq": int, "row_hash": bytes}`.
  - Adding the in-tree clause (`or type(pin) is not int`, with `{pin!r}`) to the CLI's `how` would make the two verifiers symmetric here too. That is one clause if wanted.
  - **My own miss:** my A3 on `b9c6381a` probed only the in-tree function, so it missed that the same 24 cases already raised in the CLI function there.
- **A10. The maker's proposed ledger sentence (§5) now lags the words.** It lists "a rewritten head (the pinned seq, another row_hash)". The verdict now says "the head, or an earlier event with the chain re-derived after it, was rewritten". If the sentence is taken, that item should follow the words, for example "a rewrite at or before the pinned seq (the pinned seq, another row_hash)".

### Could not verify at b66c96e7

- The maker's red for the second commit (the witness on `b9c6381a`'s verifiers failing the rewritten-head words and erroring on the in-tree pin) was not re-run. My grid and my probes show the new behaviour, not the witness's red.
- CI's Python 3.12 and OpenSSL, and shard co-residence of the two added `stop_db()` calls. Same as above.

### Cost of the confirmation

- Tokens: about 20,000 by the harness's remaining-token counter (14,823,411 after the first hand-back; about 14,806,000 before this append).
- Tool uses: about 12.
- Wall time: 00:44:26Z to about 00:49Z.
- Test compute, one run at a time on `spine-intake-test-pg-4607`: the fixture drive ×1, `test_third_party_verifier` alone ×1, the four modules ×1.
- Probes: `probe_b66.py`, which reuses `probe_equivalence.py`'s helpers, plus the earlier-event probe in both verifiers.
- Captures are in the same scratch dir: `probe_b66.txt`, `drive_b66.txt`, `tpv_b66.txt`, `four_b66.txt`, `check_landing_b66.txt`, `archmap_b66.txt`.

SAFE
