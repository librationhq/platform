*Landed copy: 1 address-shaped token(s) the person-data guard refuses (a vendor no-reply address, or a quoted decorator the guard reads as an address; never a person) are written as [an address-shaped token the person-data guard refuses, redacted]; fictional addresses at the registered example domains stay; 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# MAKER 4626: verifiers under a deeply nested or wrongly typed field (door 4624's A1, A2, A4, A5, A6)

- **Maker:** 4626 (Opus 5.5, xhigh). I spawned no agents and did not touch `main`. I opened no pull request and landed nothing. Worker id 4626, `SPINE_TEST_WORKER=4626`, container `spine-intake-test-pg-4626`. The modules' own `start_db`/`stop_db` created and removed it, and `docker ps -a --format '{{.Names}}' | grep -c -- '-4626$'` read `0` at the end.
- **Read first:** the brief whole; door 4624's report whole (the scratch copy, and the landed copy at `evidence/doors/verdict-shapes-2026-09-26/DOOR-4624.md` for the figures I copy); `exchange/THE_HANDOFF.md` §2, §3, §5, §8 with the §8.8 index; `exchange/TESTING_DOCTRINE.md` §1–§3 (and its appends).
- **Environment:** macOS, `Python 3.14.3` (the module runs), `/opt/homebrew/bin/python3.12` = `3.12.14` (DB-free probes only: this machine's 3.12 has no `psycopg`), `OpenSSL 3.6.3 9 Jun 2026`, Docker server `29.8.0`. Not CI.
- **Scratch:** `/private/tmp/claude-501/-Users-<user>/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4626/`. Every capture named below is in that folder.

## 1 · The base and the commit

- `git fetch`; `origin/main` was `52cbd514e51144e439ba25683dc6cea9e56e96a7` at the start (the brief's). I made the worktree with `git worktree add -b claude/verifier-nesting-4626 ~/Work/.libration-platform-worktrees/verifier-nesting-4626 origin/main` and then ran `git branch --unset-upstream`, so the branch does not track `main`.
- **Main moved while I worked.** Before the push, `origin/main` read `47c82414f79afe2a290f63de1f1d05cc80a4c60f` (`records: part 12 of 2026-09-26 …`). Its six files are `evidence/doors/records-part11-2026-09-26/DOOR-4614.md`, `evidence/investigations/shard1-283-2026-09-26/INV-4616.md`, `exchange/DOCKET-2026-09-26.md`, `exchange/RULINGS_2026-09-26.md`, `exchange/digests/cost-ledger-2026-09-26.md` and `session/HANDOFF_LOG.md`, and none of them is in this unit. I committed on `52cbd514` as `113afe11` and then ran `git rebase origin/main` (`rebase exit=0`). **Pushed:** `3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3` (parent `47c82414`, tree `e6e65bd8133b738fb2bf78b8a43603b574665de5`), one commit, branch `claude/verifier-nesting-4626`. `git ls-remote` → `3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3 refs/heads/claude/verifier-nesting-4626`.
- **Every file changed** (`git diff --numstat origin/main HEAD`; lines and sha256 of each file at `HEAD`, the first 16 hex digits):

| file | + | − | lines at HEAD | sha256 (16) |
|---|---|---|---|---|
| `packages/spine/proof/export.py` | 13 | 2 | 180 | `066bf280f4b58d33` |
| `packages/spine/proof/verify.py` | 78 | 9 | 556 | `8c5def1fddb8d1aa` |
| `packages/spine/tests/test_proof_verify.py` | 182 | 0 | 1267 | `ea8dc3783fe3d248` |
| `packages/spine/tests/test_third_party_verifier.py` | 75 | 1 | 1037 | `8ebdd39b85d1e240` |
| `verifier/EXPORT_FORMAT.md` | 54 | 1 | 565 | `1852472c59a560a8` |
| `verifier/README.md` | 14 | 0 | 163 | `3b4bd8b70378a307` |
| `verifier/verify_libration_export.py` | 72 | 6 | 660 | `8efda8b728381e06` |

- **Revert:** `git revert 3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3` once it has landed. Until then nothing is on `main` to revert, and the branch is the whole of it.

## 2 · Failure modes, written before the code

These were written to `failure-modes.md` (08:29Z) before any witness or cure existed:

F1 a value nested past the parser's own recursion limit; F2 a value the parser reads but a layer cannot (CANONICAL's `json.dumps`, `str()`/`repr` of an id, the seq sort); F3 a cap below a legitimate producer depth, which would deny proof for a whole tenant; F4 a cap above some supported interpreter's limit; F5 a recursive guard; F6 a slow walk; F7 different words on the parse-limit path and the walk path, or between the verifiers; F8 `read_export` raising before `verify_export` can refuse; F9 the in-tree seq sort raising (A4); F10 wrong-typed string fields verifying GREEN (A5); F11 enforcing `seq`'s integer type would change #292's witnesses; F12 a printable non-UUID `checkpoint_id` printed bare (A2); F13 the UUID rule applied to a POSITION name (`#0`); F14 `UUID.fullmatch` on a non-string id; F15 A6's field name must keep `card <uuid>` and `leaf`, which #294's witness pins; F16 the type check must come before the canonical compare; F17 a null `actor_ref` must stay GREEN; F18 the walk counts only `dict`/`list`.

## 3 · The diff, site by site (lines at HEAD)

**The published CLI, `verifier/verify_libration_export.py`**
- `:161` `shown(k)`: a card_id or checkpoint_id is bare only as a UUID's text, else its repr (F14: `isinstance` first).
- `:174` `MAX_DEPTH = 100`; `:175` `TOO_DEEP`, the one UNUSABLE line; `:179` `too_deep(value)` is one iterative walk over a to-visit list, counting `dict`/`list` only (F5, F18). The comment above them carries the `ponytail:` ceiling: one fixed cap, widened only with the format. It also says 3.10/3.11 was not measured.
- `:384` in the read block, `if too_deep(export): return None, TOO_DEEP` runs before the sort and every other read (A1, F2).
- `:419` `except RecursionError: return None, TOO_DEEP` is the belt. It sits in the read block, gives the same words as the walk (F7), and is ordered before the existing tuple.
- `:449` in CANONICAL, after the missing-field check and before the bytes compare (F16): a `tenant_id`, `literal` or `actor_type` that is not a `str`, or an `actor_ref` that is neither a `str` nor `None` (F17), gets `RED [canonical]: event seq {seq!r} — [<field>] not a string` (A5).
- `:540` A6. When the leaf's `event_id` is the cause, the existing leaf sentence gains ` (event seq {seq!r}: [event_id] missing)` or `not a string`. `card <uuid>` and `leaf` stay (F15).
- The read block's checkpoint rows use `shown(k) if k else f"#{i}"` for the name and `(checkpoint {shown(k)})` in `malformed:` (A2). Positions are unchanged (F13), and a falsy id is still a position, as `str(k or …)` was. The card line is now `card = shown(card_id)`, the same rule as before, through one helper.
- Header: one sentence appended to the seq/card_id paragraph (checkpoint_id, A2), and one new dated paragraph (A1, A5, A6).

**The in-tree verifier, `packages/spine/proof/verify.py`**
- `:233` `_shown`, `:245` `MAX_DEPTH = 100` (with a `ponytail:` comment), `_TOO_DEEP` (the CLI's words after `UNUSABLE: `), and `:250` `_too_deep`, each the CLI's twin.
- `:338` `if _too_deep(export): return _fail("unusable", _TOO_DEEP)` comes first. `:343` the seq sort sits under `try`, and `except (KeyError, TypeError)` → `_fail("unusable", "the bundle cannot be read (<Type>: <msg>)")`, which is the CLI's line after `UNUSABLE: ` (A4, F9).
- `:394` the A5 check, in the CLI's order and words (`event seq {seq!r}: [<field>] not a string`, layer `canonical`). `:487` A6, with the CLI's parenthetical. The row names and the `malformed:` id go through `_shown` (A2).
- Header: one new dated paragraph. `VerifyResult`'s docstring and its `failed_layer` comment widen `unusable`.

**`packages/spine/proof/export.py`**
- `read_export`: `json.load` sits under `try`. On `RecursionError`, which is past the parser's own limit (F1, F8), it returns `{"nested past the parser's own limit": <a list nested MAX_DEPTH+1 deep>}`, and `verify_export`'s walk refuses that as `unusable` in the CLI's words. The docstring says so. New import: `from packages.spine.proof.verify import MAX_DEPTH` (`verify.py` imports stdlib only, so there is no cycle).

**Docs**
- `verifier/README.md` (+14): sentences appended after the seq/card_id paragraph. They cover the A2 checkpoint rule (so the clause "no value in the bundle draws a line of its own or runs its text into the words around it" is now true of the checkpoint_id too, and the added sentence says it was not before), the A1 cap, the A5 types (`seq`'s is not checked; EXPORT_FORMAT says why) and A6.
- `verifier/EXPORT_FORMAT.md` (+54, −1): four dated paragraphs after #294's A9 paragraph and before *Reading a completion*: A6 (a correction of the A9 paragraph's GREEN count, which leaves that paragraph as written), A5, A2 and A1. There is also one dated insertion in the intro, which names `seq`'s type (and `checkpoint_id`'s "string", which P-2c's paragraph already read as a JSON number) as unenforced. The one `−` line is `paragraph. A bundle that follows`. It was split to insert that dated sentence, and its words are kept on the lines either side.

**Which A5 choice, and why.** I enforced the table's types for `tenant_id`, `literal`, `actor_type` (string) and `actor_ref` (string or null) at CANONICAL, the layer that reads them. I did not enforce `seq`'s integer type. Every bundle in #292's witnesses (`_hostile_bundles`, in `test_a_seq_or_card_id_holding_a_LINE_BREAK_forges_no_verdict_line` ×2 and `test_a_PIN_equal_to_a_hostile_seq_is_said_on_one_line`) carries string seqs. An integer rule would refuse each one at CANONICAL first, which changes what those witnesses pin. So EXPORT_FORMAT's intro and its A5 paragraph now name `seq`'s type as an exception and say why. That is the brief's "narrow instead and say why" applied to the one field. `card_id` and `event_id` stay at MERKLE (#294). `payload` is any JSON value.

**A2 needed no narrowing.** No test pins a printable non-UUID `checkpoint_id` printed bare. `git grep` of the tests' `checkpoint_id` values shows UUIDs (`BAD_ID`, `FOREIGN_ID`, `LATER_ID`) or unprintable ones only. A non-string id prints as before, because `repr` and `str` agree for numbers and lists (probe below).

**A6: the field is named "in the existing form".** It is a parenthetical after the leaf sentence, because #294's witness pins `card <uuid>` and `leaf` for a missing `event_id`.

## 4 · The witnesses: red on main's verifier bytes, green on mine

The witnesses are `test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise` (`test_proof_verify.py:1186`) and `test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback` (`test_third_party_verifier.py:563`). They run on `_deep_file` (`test_proof_verify.py:216`) at depths 100 (a guard: read and judged, RED [canonical]), 101, 12,000 and 200,000, and in-tree also on a dict nested 200,000 deep that no parser made. The CLI twin asserts the exact stdout, exit code and empty stderr.

A second pair is `test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID` (`test_proof_verify.py:1226`, `test_third_party_verifier.py:594`). It runs on `_typed_bundles` (`:229`), which holds 15 cases: 5 A5 refusals plus the null-`actor_ref` guard; A2 with a space and with a UUID, each in a GREEN and a RED; A6 with a missing and a number `event_id`; and A4 with a missing seq, int beside str, and object seqs. For the A4 cases the CLI twin also checks that the in-tree line equals the CLI's word for word, through the module's `_verdicts`.

**Red on main.** I made a detached worktree at `origin/main` (`52cbd514`) in scratch and copied in my two test files only. (In every block below, a `unittest exit=` line is the command's own `echo`, which went to the terminal, not into the capture, except in `modules_readers.txt`, which holds its own; the rest is the capture.) The verifier bytes are main's: `git hash-object` gave `fc8a9839…` (CLI), `9fb5a007…` (verify.py) and `0ce56913…` (export.py), each equal to `git rev-parse origin/main:<path>`. `red_main2.txt`, pasted:
```
08:48:22Z
Door 4624's A1, in-tree: a value nested deep enough RAISED — ... FAIL
Door 4624's A5, A2, A6 and A4, in-tree. A5: a `tenant_id`, ... FAIL
Door 4624's A1: F-1 is ONE verdict line, never a stack-trace, and ... FAIL
Door 4624's A5, A2, A6 and A4. A5: a `tenant_id`, `literal` or ... FAIL
Ran 4 tests in 35.324s
FAILED (failures=4)
unittest exit=1
08:48:58Z
```
The depth rows on main (`-` main, `+` wanted):
```
  {100: (False, 'canonical', "event seq 1: canonical bytes do not reflect the event's columns"),
   101: (False,
-        'canonical',
+        'unusable',
   12000: (False,
-          'canonical',
-  200000: 'RAISES RecursionError: Stack overflow (used 16352 kB) while decoding a JSON arra',
-  '200000, in memory': 'RAISES RecursionError: Stack overflow (used 16352 kB) while encoding a JSON obje'}
CLI:
-  101: (1, 'RED [canonical]: event seq 1 — the canonical bytes do not reflect the event's own columns\n', ''),
+  101: (2, 'UNUSABLE: the bundle cannot be read (it nests more than 100 arrays and objects deep)\n', ''),
-  12000: (1, 'RED [canonical]: …', ''),
-  200000: (1, '', '…RecursionError: Stack overflow (used 16352 kB) while decoding a JSON array from a unicode string\n')}
```
(These are the diff's lines, cut. The whole text is in `red_main2.txt`.) The typed rows on main, in-tree (reformatted from `red_main2.txt`, one case per line; the values are the capture's):
```
-  'a checkpoint_id holding a space, GREEN': (True, None, ('anchored',), False),
-  'a checkpoint_id holding a space, RED': (False, 'timestamp', ('unverified',), False),
-  'a literal that is a JSON array': (True, None, ('anchored',), False),
-  'a seq beside one of another type': "RAISES TypeError: '<' not supported between instances of 'str' and 'int'",
-  'a tenant_id that is a JSON array': (True, None, ('anchored',), False),
-  'a tenant_id that is null': (True, None, ('anchored',), False),
-  'an actor_ref that is a JSON number': (True, None, ('anchored',), False),
-  'an actor_type that is a JSON object': (True, None, ('anchored',), False),
-  'an event without event_id': (False, 'merkle', (), False),
-  'an event without seq': "RAISES KeyError: 'seq'",
-  'an event_id that is a JSON number': (False, 'merkle', (), False),
-  'two seqs that are JSON objects': "RAISES TypeError: '<' not supported between instances of 'dict' and 'dict'"}
   held on main (guards): 'a UUID checkpoint_id, GREEN', 'a UUID checkpoint_id, RED', 'an actor_ref that is null'
```
In the CLI twin the same 12 are red. The five A5 cases go from exit 0 GREEN to wanted exit 1 `RED [canonical]`. The three A4 cases are red only through the in-tree line (`('RAISES KeyError', "UNUSABLE: 'seq'")` against `('UNUSABLE', "UNUSABLE: the bundle cannot be read (KeyError: 'seq')")`), because the CLI's own line was already UNUSABLE on main.

**Green on mine** (`green_witnesses.txt`):
```
08:49:10Z
Door 4624's A1, in-tree: a value nested deep enough RAISED — ... ok
Door 4624's A5, A2, A6 and A4, in-tree. A5: a `tenant_id`, ... ok
Door 4624's A1: F-1 is ONE verdict line, never a stack-trace, and ... ok
Door 4624's A5, A2, A6 and A4. A5: a `tenant_id`, `literal` or ... ok
Ran 4 tests in 34.591s
OK
unittest exit=0
08:49:45Z
```

**S1, the sabotage sweep** (`sabotage.py`, `sabotage.txt`). The sweep ran on a scratch copy of my tree. Each sabotage is one hunk of product bytes, applied, the named witnesses run, and the bytes restored (`cmp` of the three product files against the worktree gave 0 afterwards). Pasted (copied from `sabotage.txt` by a script, not typed):
```
08:59:23Z
s1 CLI cap off by one: unittest exit=1 red=['test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback'] | FAILED (failures=1)
s2 in-tree cap off by one: unittest exit=1 red=['test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise'] | FAILED (failures=1)
s3 CLI belt removed: unittest exit=1 red=['test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback'] | FAILED (failures=1)
s4 read_export stand-in removed: unittest exit=1 red=['test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise'] | FAILED (failures=1)
s5 CLI walk skipped: unittest exit=1 red=['test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback'] | FAILED (failures=1)
s6 in-tree walk skipped: unittest exit=1 red=['test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise'] | FAILED (failures=1)
s7 CLI A5 types unchecked: unittest exit=1 red=['test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID'] | FAILED (failures=1)
s8 in-tree A5 null actor_ref refused: unittest exit=1 red=['test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID'] | FAILED (failures=1)
s9 CLI A2 checkpoint bare again: unittest exit=1 red=['test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID'] | FAILED (failures=1)
s10 in-tree A4 raise again: unittest exit=1 red=['test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID'] | FAILED (failures=2)
s11 CLI A6 field unnamed: unittest exit=1 red=['test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID'] | FAILED (failures=1)
09:02:48Z
```
s10's `red` lists one name for two failures, because both modules' twins share that method name (the driver dedups by name). S2, whether an E\* test already refuses each sabotage, was not run.

## 5 · The module runs

- **Both modules in one process, on the final bytes** (`modules_final.txt`): `SPINE_TEST_WORKER=4626 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<worktree> python3 -P -m unittest -v packages.spine.tests.test_proof_verify packages.spine.tests.test_third_party_verifier`
```
09:03:03Z
Ran 45 tests in 52.452s
OK
unittest exit=0
09:03:56Z
```
  `grep -cE '(\.\.\. ok$|^ok$)'` gave `45` and `grep -cE '^(FAIL|ERROR):|skipped'` gave `0`. That is 41 before this unit plus the 4 new ones. `test_third_party_verifier` ran last, and its `tearDownClass` removed the container (count `0`).
- **The modules that name the verifiers** (`git grep -ln "proof.verify\|verify_libration_export" packages/spine/tests` → 16; the two above plus these fourteen), in one process (`modules_readers.txt`):
```
08:54:31Z
[…test_archmap test_capability_ledger test_console_holds test_console_ledger test_full_loop_rehearsal test_human_act_actor test_journey_1_member_reports test_journey_5_verifier_establishes test_living_loop test_proof_export test_terminal_organ test_tsa_charter test_walk_join test_workorder]
Ran 201 tests in 221.765s
OK
unittest exit=0
08:58:14Z
```
  `grep -cE '(\.\.\. ok$|^ok$)'` gave `201` and `grep -cE '^(FAIL|ERROR):|skipped'` gave `0`. **These ran on bytes before my last edits.** Those edits were README text, EXPORT_FORMAT text (the intro insertion and the A5 paragraph's last sentence) and one comment in `verify.py`. The one test that reads EXPORT_FORMAT (`test_workorder.WorkOrderTest.test_a_MACHINE_DONE_seals_system_job_and_the_VERIFIED_PROOF_says_NO_HUMAN_asserted_it`, which parses the *Reading a completion* section) was re-run on the final bytes: `Ran 1 test in 16.468s` / `OK` / `unittest exit=0`. The journey modules end in the published CLI's GREEN on route-served exports, so their exports nest within the cap. I did not measure their depth.
- **Not run:** `test_tenancy_guard` and `test_suite_integrity`. No SQL statement was added or edited, and the brief names the modules above.

## 6 · The standalone run, as the README shows

`fixture_export.py` calls `TheStandaloneVerifier.setUpClass()` (worker 4626, a real card, a local TSA), copies `proof.json`/`ca.crt` out, measures the depth and tears down (`fixture_export.txt`):
```
events=3 head=3:c269e0e9ac40584d77083e306513ef7098355e9a02fbee6e675c1d9ac6cb5518 card=4171a049-adbc-47b8-9e3c-827dcab2d884
deepest nesting (arrays and objects, the file's object = 1): 5
_too_deep: False
```
`python3 -P <worktree>/verifier/verify_libration_export.py proof.json --ca ca.crt`, then the same with `--head 3:c269…5518`:
```
exit=0
GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (HEAD NOT PINNED — a deleted trailing card is undetectable; pass --head SEQ:ROWHASH_HEX to close it)
anchored: card 4171a049-adbc-47b8-9e3c-827dcab2d884 at 2026-09-26T08:50:14Z (checkpoint b88d8c7e-07b4-4611-9aea-f3304ff661ca)
       0
exit=0
GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)
anchored: card 4171a049-adbc-47b8-9e3c-827dcab2d884 at 2026-09-26T08:50:14Z (checkpoint b88d8c7e-07b4-4611-9aea-f3304ff661ca)
       0
```
(The `0` lines are stderr byte counts.) Main's CLI on the same file and the same two commands: `cmp nohead=0`, `cmp head=0`. The outputs are byte-identical, with sha256 `ea6208b293bb0ceb…` (no head) and `a7b958c04593a43f…` (head).

## 7 · Probes beyond the witnesses (DB-free, both interpreters)

`probe_depth.py` runs both verifiers on files whose `payload` nests to depth D, with a dummy token (every row is refused before a token is read). It ran on main and on mine, under 3.12.14 and 3.14.3. The block is my summary of `probe_depth.txt`, whose 24 lines are the verbatim results:
```
main 3.12.14  D=100 RED[canonical] | D=101 RED[canonical] | D=9990 RED[canonical] | D=12000/116200/200000 cli exit=1 stdout='' traceback RecursionError; in-tree RAISES RecursionError
mine 3.12.14  D=100 RED[canonical] | D=101, 9990, 12000, 116200, 200000: cli exit=2 stdout='UNUSABLE: the bundle cannot be read (it nests more than 100 arrays and objects deep)' stderr_bytes=0 | in-tree (False, 'unusable', 'the bundle cannot be read (it nests more than 100 arrays and objects deep)')
main 3.14.3   D=100..12000 RED[canonical] | D=116200 cli exit=1 stderr_bytes=3034991 "when serializing dict item 'payload'"; in-tree RAISES RecursionError … while encoding a JSON object | D=200000 cli traceback … while decoding; in-tree RAISES
mine 3.14.3   D=100 RED[canonical] | D=101..200000 the same UNUSABLE line, exit 2, stderr 0, and in-tree the same `unusable` detail
```
So on this machine the words are the same whether the parser refused the file (3.12 from 12,000; 3.14 at 200,000) or the walk did.

`probe_shapes.py` (real local TSA, `probe_shapes.txt`) covers shapes my dated paragraphs name. Main and mine agree on each of these:
- One event with seq `[1]`, and one with seq `null`: GREEN in both verifiers.
- `checkpoint_id` `7`: printed `(checkpoint 7)`.
- `checkpoint_id` `''`: printed `(checkpoint #0)`.
- `checkpoint_id` `["cp x"]`: printed `(checkpoint ['cp x'])`.

A `checkpoint_id` nested 150 deep was GREEN on main, with the 150-deep text printed in the `anchored:` line. On mine it is UNUSABLE, exit 2 / `unusable`.

## 8 · archmap and check_landing, pasted

- `PYTHONPATH=<worktree> python3 -P tools/archmap.py --check`, on the rebased tip:
```
archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration
archmap exit=0
```
- `PYTHONPATH=<worktree> python3 -P evals/check_landing.py --base origin/main --head HEAD`, in its own command, before the push:
```
check_landing: base origin/main  head HEAD  1 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
  · fix_plan.md untouched
  · session/HANDOFF_LOG.md untouched
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 3dc3a52 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 488 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)

check_landing: ✓ all five checks clean
check_landing exit=0
```
- The push was `git push origin claude/verifier-nesting-4626:claude/verifier-nesting-4626` → `push exit=0`, `* [new branch]`. `git status --porcelain` was empty before the push and `--ignored` was empty after the cleanup (§11).
- The trailers are contiguous at the end of the message: `Landing-Basis: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md`, `Co-Authored-By: Claude Opus 5.5 <[an address-shaped token the person-data guard refuses, redacted]>`, `Claude-Session: https://claude.ai/code/session_01PuS3uYbJxNCrCLeJoAQQBE`.
- **What the commit removes:** every `−` line in the diff is a line re-expressed by the cure (listed with `git diff … | grep '^-'`), plus the one EXPORT_FORMAT line split for the insertion and the test import widened by three names. No assertion is removed or edited, because the two test files' only `−` line is that import.
- **The added lines:** a scan of every `+` line for categories `Cc`, `Cf`, `Zl`, `Zp`, `Co`, `Cn` or a non-ASCII space gave `[]`. The CLI header's claim that `payload` appears in code exactly once still holds: tokenize finds `"payload"` twice on one line, at `:388` on main and `:441` here.

## 9 · The ledger delta: proposed, not applied

**R-S8.tamper** (`exchange/CAPABILITY_LEDGER.md:297` at `52cbd514`). This is a delta to merge into the base row, not a replacement:
- **Claim, in the sentence "the seq is printed as its repr, and a card_id too unless it is a UUID's text":** append ", and a checkpoint_id by the card_id's rule (maker 4626; door 4624 A2)".
- **Claim, appended at the end:**
  - A bundle nested more than 100 arrays and objects deep, or past the reading Python's own JSON parser, is one UNUSABLE line (exit 2; in-tree `unusable`) before any layer reads it, never a traceback.
  - An event without `seq`, or with seqs the sort cannot order, is `unusable` in-tree, as it is UNUSABLE in the CLI.
  - A `tenant_id`, `literal` or `actor_type` that is not a string, or an `actor_ref` neither a string nor null, is RED [canonical] on one line, however the canonical bytes were derived; it was GREEN. `seq`'s type is not checked.
  - A missing or non-string `event_id` is named in its card's leaf refusal.
  - Attribution: maker 4626; door 4624 A1, A4, A5, A6.
- **Witness, add:**
  - `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_DEEPLY_NESTED_file_is_ONE_UNUSABLE_line_never_a_traceback`
  - `tests/test_proof_verify.py::ProofVerify::test_a_DEEPLY_NESTED_bundle_is_ONE_UNUSABLE_line_never_a_raise`
  - `tests/test_third_party_verifier.py::TheStandaloneVerifier::test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID`
  - `tests/test_proof_verify.py::ProofVerify::test_a_TYPE_the_table_forbids_is_one_line_and_every_id_is_bare_only_as_a_UUID`
- **Evidence:** this unit's door report, once one exists.
- **State:** AMBER, unchanged. The row's OpenSSL and journey-5 reasons are untouched.

**R-S8.truncation:** no delta. The unit changes no truncation behaviour, and its witnesses are green in the 45-test run.

## 10 · What the brief asked that I did not do, and what I could not measure

- **`seq`'s integer type is not enforced** (A5); §3 gives the reason. EXPORT_FORMAT names it as an exception.
- **In-tree `read_export` still raises for a file-level defect other than depth.** A wrong-typed base64 field raises `TypeError`, and bad JSON raises `ValueError`. This is its documented contract and was not in the brief. A deep value placed *in* a base64 field is still a `TypeError` raise there, because the type fails before any depth matters. `verify_export` handed an in-memory dict without `checkpoints` or `card_merkle` still raises `KeyError` (not asked; through a file, `read_export` raises first).
- **The order of `unverified:` lines among checkpoints with mixed id kinds may change.** The names now sort by `shown(k)`, so a non-UUID id sorts by its repr. No test pins such an order and I did not measure one.
- **CI was not run** (ubuntu, Python 3.12, CI's OpenSSL). The test modules did not run under 3.12 here, because this machine's 3.12 has no `psycopg`. The DB-free probe ran both verifiers under 3.12.14 on the depth files (§7). Whether CI's 3.12 refuses the 12,000-deep parse the same way is not established here.
- **Python 3.10/3.11 were not available.** That the cap of 100 sits under their default recursion limit of 1,000 is from their documented default, not measured. The code comment says so.
- **The producer's depth:** measured on the test fixture's export only (5). I did not audit every `event_staging` payload writer. The fourteen reader modules' exports verified GREEN under the cap, which bounds their depth at 100 or less; their actual depth was not measured.
- **S2** (whether an E\* test already refuses each sabotage) was not run.
- **A7** (placement under the 2026-09-24 heading) is not in the brief and was not done. My dated paragraphs sit beside #294's, for the same reason: the intro names *Reading a completion* as the last section.

## 11 · Slips, disclosed

1. **The depth witness first nested `literal`.** My own A5 cure refuses an array `literal` by type, so the witness's depth-100 guard row read `[literal] not a string` on my tree. The cure was right; the witness was aimed at the wrong field. I moved the nesting to `payload` (any JSON value), re-ran red on main's bytes (`red_main2.txt`, the capture pasted above) and green on mine. The first red run (`red_main.txt`) used the `literal` version.
2. **An unmeasured claim in a draft comment.** The CLI's `MAX_DEPTH` comment first said "Libration writes six or fewer" before I had measured anything. I replaced it with the measured "The test fixture's export nests 5" before the commit.
3. **A docstring's red-first claim was wrong in its first draft.** The CLI typed witness said its three A4 cases were not red. They are red, through the in-tree comparison. I corrected it before the red run I paste.
4. **Bytecode caches in the worktree.** One 3.12 import check (`python3.12 -c "from packages.spine.proof.export import …"`) ran without `PYTHONDONTWRITEBYTECODE`. It wrote `packages/__pycache__`, `packages/spine/__pycache__` and `packages/spine/proof/__pycache__` (six `cpython-312.pyc` files, ignored, never staged). I removed them after the push, and `git status --porcelain --ignored` then read 0 lines.
5. **`git worktree remove --force`** on my own scratch overlay (it held my copied files for the red run and the sabotage sweep). It was nobody else's.
6. **The 201-test run preceded my last edits** (README and EXPORT_FORMAT text, one `verify.py` comment). I re-ran the 45 tests and the one test that reads EXPORT_FORMAT on the final bytes. I did not re-run the other 200.
7. **A copy slip in this report, caught before hand-back.** My first paste of the sabotage capture was typed by hand, and it gave s11 `failures=2` where the capture says `failures=1`. I replaced the block with the capture itself, copied by a script (§3.18's rule).

## 12 · Cost

- **Wall time:** 08:29:23Z (the first `date`) to about 09:10Z, when this report was written.
- **Tool uses:** about 80 by my own tally, not a harness count.
- **Tokens:** the harness's remaining-token counter read 14,961,494 at my first turn and 14,589,528 at my last read before writing this report, a difference of 371,966. What it counts is not established.
- **Agents spawned:** 0.
- **Containers:** `spine-intake-test-pg-4626` only, created and removed by the modules' own `start_db`/`stop_db`. The count was `0` at the end.
- **Worktrees:** `~/Work/.libration-platform-worktrees/verifier-nesting-4626` (kept, clean, at `3dc3a528`), and the scratch overlay (removed).
