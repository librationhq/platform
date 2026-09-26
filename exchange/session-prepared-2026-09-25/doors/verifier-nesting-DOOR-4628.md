*Saved by the hand from door 4628's hand-back message, verbatim: the harness forbids sub-agents' report files, so the door returned its report as text (its first line says so) and the hand wrote it here unchanged.*

**Returned as text. I did not write the report file.** This harness tells sub-agents not to write report files, so the brief's fallback applies. The path the brief named, not written: /private/tmp/claude-501/-Users-deepankerseth/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/verifier-nesting-DOOR-4628.md

# DOOR 4628: the verifiers under deep nesting and wrong types (maker 4626's unit)

- **Door:** 4628 (Opus 5.5, xhigh). I built none of this unit and spawned no agents. I did not touch `main`, the maker's branch or its worktree.
- **Worker id and container:** `SPINE_TEST_WORKER=4628`, container `spine-intake-test-pg-4628`. The test modules' own `start_db`/`stop_db` created and removed it; the count was 0 at the end.
- **Throwaway worktree:** `/Users/deepankerseth/Work/.libration-platform-worktrees/door-4628`, detached at the tip, now removed.
- **Scratch:** `/private/tmp/claude-501/-Users-deepankerseth/383a960a-882e-476f-8d74-9d1f5fa3fb17/scratchpad/4628/`. Every capture named below is there.
- **Read first:** THE_HANDOFF §2, §3, §5, §8 with its index; TESTING_DOCTRINE §1–§3 and §8; the maker's report and brief; door 4624's report.
- **Clock:** from 14:44:50 IST (09:14:50Z) to 15:11 IST.
- **Environment:** macOS, Python 3.14.3, `/opt/homebrew/bin/python3.12` 3.12.14 (it has no `psycopg`), OpenSSL 3.6.3, Docker 29.8.0. This is not CI.

## 1 · The tip and the bytes (my own)

- **Commits:** `git rev-parse` after my fetch gave `origin/main` = `47c82414f79afe2a290f63de1f1d05cc80a4c60f` and `origin/claude/verifier-nesting-4626` = `3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3`. That is one commit (`rev-list --count` = 1), parent `47c82414`, tree `e6e65bd8133b738fb2bf78b8a43603b574665de5`.
- **Numstat** (`git diff --numstat 47c82414 3dc3a528`). It matches the maker's table line for line, and the lines at HEAD and the sha256 prefixes match it too.

| file | + | − | blob at main | blob at tip | lines | sha256 (16) |
|---|---|---|---|---|---|---|
| packages/spine/proof/export.py | 13 | 2 | 0ce56913 | 9dd3028b | 180 | 066bf280f4b58d33 |
| packages/spine/proof/verify.py | 78 | 9 | 9fb5a007 | 038882d9 | 556 | 8c5def1fddb8d1aa |
| packages/spine/tests/test_proof_verify.py | 182 | 0 | afeae134 | 590a7e21 | 1267 | ea8dc3783fe3d248 |
| packages/spine/tests/test_third_party_verifier.py | 75 | 1 | d23308c1 | 12203a9f | 1037 | 8ebdd39b85d1e240 |
| verifier/EXPORT_FORMAT.md | 54 | 1 | 254ff1eb | ebc666ab | 565 | 1852472c59a560a8 |
| verifier/README.md | 14 | 0 | 01244098 | edd131a0 | 163 | 3b4bd8b70378a307 |
| verifier/verify_libration_export.py | 72 | 6 | fc8a9839 | cb01f897 | 660 | 8efda8b728381e06 |

## 2 · Red first, then green (my own runs, pasted)

**Red.** The copy is `git archive 47c82414` with the tip's two test files laid over it. `git hash-object` on the copy gave main's three verifier blobs (0ce56913, 9fb5a007, fc8a9839) and the tip's two test blobs. `red_first.txt`:
```
09:17:42Z
Door 4624's A1, in-tree: a value nested deep enough RAISED — ... FAIL
Door 4624's A5, A2, A6 and A4, in-tree. A5: a `tenant_id`, ... FAIL
Door 4624's A1: F-1 is ONE verdict line, never a stack-trace, and ... FAIL
Door 4624's A5, A2, A6 and A4. A5: a `tenant_id`, `literal` or ... FAIL
Ran 4 tests in 36.182s
FAILED (failures=4)
unittest exit=1
09:18:18Z
```
Each test is red for its own reason, not an environmental one:
- **In-tree depth rows:** 101 and 12,000 give `canonical` where `unusable` was wanted. 200000 gives `RAISES RecursionError: Stack overflow … while decoding a JSON arra`, and "200000, in memory" gives `… while encoding a JSON obje`.
- **In-tree typed rows:** the five A5 shapes give `(True, None, ('anchored',), False)`, i.e. GREEN. `an event without seq` gives `RAISES KeyError: 'seq'`. The mixed-type and object seqs give `RAISES TypeError: '<' not supported …`. The A2 and A6 rows fail on the text they must show.
- **CLI depth rows:** 101, 12000 and 200000 exit 1 where exit 2 and the UNUSABLE line were wanted.

**Green.** Both modules ran in one process on the tip (`modules_tip.txt`), with `SPINE_TEST_WORKER=4628 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=<throwaway> python3 -P -m unittest -v packages.spine.tests.test_proof_verify packages.spine.tests.test_third_party_verifier`:
```
09:18:34Z
Door 4624's A1, in-tree: a value nested deep enough RAISED — ... ok
Door 4624's A5, A2, A6 and A4, in-tree. A5: a `tenant_id`, ... ok
Door 4624's A1: F-1 is ONE verdict line, never a stack-trace, and ... ok
Door 4624's A5, A2, A6 and A4. A5: a `tenant_id`, `literal` or ... ok
Ran 45 tests in 81.819s
OK
unittest exit=0
09:19:56Z
ok-lines=45 bad=0
```
The count checks out: 45 = 17 + 24 test methods at main, plus 4 (19 + 26 at the tip, counted by AST).

## 3 · The sabotages, re-driven by my own hand

- **Method.** I read `4626/sabotage.py`. My own driver is `sabotage_4628.py`, run on a `git archive 3dc3a528` copy in scratch, not on any worktree.
- **Each sabotage** is one hunk. For each one I applied it, ran BOTH whole modules (45 tests, one process), named every red test, restored the bytes, and asserted each restored file's sha256 against its original.
- **Afterwards,** `git hash-object` of all three product files equalled the tip's blobs (9dd3028b, 038882d9, cb01f897).
- **Coverage.** I re-drove seven of the maker's eleven (s2, s3, s4, s7, s10, s11 — s1, s5, s6, s8 and s9 were not re-run) and added four of my own (n1–n4). Both verifiers and both witnesses are among them. `sabotage_4628.txt`, 09:20:54Z–09:30:03Z:

| σ | hunk | result over all 45 tests | red tests |
|---|---|---|---|
| s2 | in-tree `if depth > MAX_DEPTH + 1` | exit=1, failures=1 | in-tree DEEPLY_NESTED only |
| s3 | CLI belt `except RecursionError` removed | exit=1, failures=1 | CLI DEEPLY_NESTED only |
| s4 | `read_export` `except ZeroDivisionError` (stand-in gone) | exit=1, failures=1 | in-tree DEEPLY_NESTED only |
| s7 | CLI A5 `for field in ()` | exit=1, failures=1 | CLI TYPE only |
| s10 | in-tree A4 `except ZeroDivisionError` | exit=1, failures=2 | in-tree TYPE + CLI TYPE (its `_verdicts` compare) |
| s11 | CLI A6 `why = "" if True` | exit=1, failures=1 | CLI TYPE only |
| n1 | in-tree A5 `for field in ()` | exit=1, failures=1 | in-tree TYPE only |
| n2 | in-tree A2 `rows.append((str(k or f"#{i}"), …))` | exit=1, failures=1 | in-tree TYPE only |
| n3 | CLI walk counts `dict` only | exit=1, failures=1 | CLI DEEPLY_NESTED only |
| n4 | CLI A5 null `actor_ref` refused | exit=1, failures=1 | CLI TYPE only |

**Caught by the named witness and by nothing else I know of.**
- In each row, the red set is exactly the named witness or witnesses. No other test of the 45 went red, and those 45 include the E\* members listed in doctrine §8.8 (items 9–19, all in `test_third_party_verifier`).
- For the E\* members outside these two modules (the journeys and rehearsals), I did not run them on any sabotage. My basis that they would stay green is a reading, not a run (§4 below). Every exported event I measured carries only string `tenant_id`/`literal`/`actor_type`/`actor_ref` (2,738 of 2,738), integer seqs, UUID checkpoint ids (378 of 378) and depth at most 6. `spine.events.actor_ref` is `text NOT NULL` (`db/migrations/0002_sealed_store.sql:116`, never altered). So no route-served export carries a shape any of the ten sabotages acts on.
- The maker's S2 remains unrun for the full E\* set. I state it under Could not verify.

## 4 · The cap against the producer

**Reading the writers.**
- **Where payloads come from.** `spine.events.payload` is `jsonb NOT NULL` (0002). Every payload enters through `INSERT INTO spine.event_staging … json.dumps(<dict built in code>)`. No migration seeds events.
- **Request bodies are flat.** I listed every request model in `api/console_api.py` and `api/app.py` by AST, 26 `*In` classes. Each holds only scalars, a `Literal`, a `uuid`, a `datetime`, or `harmed_recipients: list[str]`. None carries a free-form object into a payload.
- **Intake's `provenance`** is server-built (`app.py:_server_provenance`, plus fixed keys on the SMS path, `app.py:779`).
- **The model's output** goes to `ai_runs`. The event payload is flat (`understand/runs.py:692-707`).
- **The foreign work-order status** is a typed word (`workorder/store.py` `record_poll`).
- **The verification `override`** is a dict of strings (`verification.py:392-393`; `AttestIn.evidence: str`, max 2000).
- **The producer path.** `export_card` (`proof/export.py`) writes `str(tid)`, text columns and `str(k)` UUID checkpoint ids. The file's own structure is 3 deep, the payload object is at 4, so file depth = 3 + payload depth.

**Measurement** (`depth_driver.py`). It wraps, read-only, every `export_card` result and every `event_staging` INSERT's JSON parameter, over 24 modules. `depth_driver.out`: `tests run=487 failures=0 errors=0`, `Ran 487 tests in 492.031s OK`.
```
exports measured: 53
  deepest export (file's object = 1): 6; any past the cap: False
  depth histogram: {4: 30, 5: 2, 6: 21}
  the deepest one: 357 events; its deepest payload is 'route.resolved' at payload depth 3
staged payloads measured: 2658 over 51 literals
  route.resolved: deepest payload depth 3 … notice.dispatched: deepest payload depth 3 … (every other literal 2)
```
I tagged the route-served ones separately (`depth_route.out`: test_full_loop_rehearsal, journeys 1 and 5, test_living_loop; 23 tests OK):
```
of them served through console_api (the export route): 8; depths [(6, 8)]; route functions ['console_card_export']; events per served export [44, 47, 71, 121, 268, 357]
```

**Answer.** The deepest export a real bundle carries, as measured, is 6: route-served, up to 357 events. The fixture's is 5; I confirmed that on the maker's `fixture/proof.json`. 100 is safely above both. A legitimate export would need a payload nested 97 deep. No writer I read builds one, and no request body can supply one.

## 5 · The callers of `read_export`

I grepped all tracked files, walls excluded, and read each import.
- **Product: `worker.py:1528`.** `verify_export(read_export(path), …)` sits inside `except Exception`. The stand-in reaches `verify_export`, which refuses it `unusable`, so the card is held at layer `unusable`. On main it was held at layer `export` (`RecursionError: …`). No reader keys on either name: I grepped for `layer == "export"` or `"unusable"` outside tests and found none.
- **Tests.** `test_full_loop_rehearsal:976`, `test_terminal_organ:1577` and `test_walk_join:331` assert `verify_export(...).ok` before they read `events`. `test_proof_verify:855` (`_exported`) feeds DB-made exports. `test_proof_export:133,144`, `test_third_party_verifier:476,481,662,805` and `test_proof_verify:1107,1144,1173,1210,1253` pass straight to `verify_export`.
- **Docs.** `REHEARSAL.md:725` shows `verify_export(read_export(…))`.
- **Answer.** No caller reads the stand-in without `verify_export` in a way that could mislead it. A caller that indexed it first would get `KeyError: 'events'`, which is loud. On whether a typed refusal would be plainer, see A10.

## 6 · The seq-type probe (item 5)

The probe is `seq_probe.py`: DB-free, a local TSA that the verifiers pin, 12 events on 4 cards (A 1–3, B 4–6, C 7–9, D 10–12), each card anchored by a real token over its root bound to its integer range. I ran both verifiers on each variant. `seq_probe.txt` gives identical verdicts in the CLI and in-tree:

| variant | no head | `--head 12:<true row_hash>` |
|---|---|---|
| 1 integer seqs | GREEN (HEAD NOT PINNED) | GREEN (head pinned and reached) |
| 2 same bundle, seqs made strings | RED [canonical] `event seq '1' — the canonical bytes do not reflect…` | the same |
| 3 rebuilt over string seqs in true order, re-signed | RED [chain] at `'10'` (the sort is lexicographic) | the same |
| 4 string seqs chained in lexicographic order, re-signed | GREEN; head read = `'9'` | RED [truncation] `the chain head is seq '9', not the pinned head seq 12 (not an integer)`; also for a pin of `'12'`'s or `'9'`'s own row_hash |
| 5 = 4 with the lexicographically last card C deleted | GREEN (HEAD NOT PINNED): the documented gap, as for integers | RED [truncation] (not an integer) |
| 6 integer bundle, trailing card D deleted | GREEN (HEAD NOT PINNED) | RED [truncation] `short of the pinned head seq 12 — … (a dropped tail)` |
| 7 integer seqs with a string tail | — | UNUSABLE `TypeError: '<' not supported …` (tip). On main the in-tree verifier RAISED, the only difference from main (`seq_probe_main.txt`) |
| 8 float `12.0` head | — | RED [truncation] `… its row_hash is not the pinned row_hash …` |
| 9 bool `true` seq | — | GREEN only with that event's own row_hash pinned |

**Answer.** Nothing forges a GREEN, and no deletion is hidden beyond the documented unpinned gap, which the verdict itself names.
- A genuine bundle re-typed is refused at CANONICAL (CLI `:454-456`; in-tree `:399-401`).
- A rebuilt true-order chain is refused at CHAIN (CLI `:463-466`; in-tree `:408-411`).
- Any pin against a string seq is refused at HEAD's type test (CLI `:489-497`; in-tree `:434-441`).
- A float or bool seq equal to the pin is caught only by HEAD's row_hash compare (CLI `:483-488`; in-tree `:429-433`). The row_hash is bound through CHAIN and CANONICAL to the exact seq literal (see A12).
- `--head` pinned to the true last event can be met only by that event's byte-identical canonical bytes.
- Main behaves the same in every variant except 7.

## 7 · The words (item 6)

The probes are `shapes_build.py` and `shapes_run.py`, DB-free, on the tip, under 3.14.3 (`shapes_tip_314.txt`) and 3.12.14 (`shapes_tip_312.txt`). Under 3.12 both verifiers ran without `psycopg`; the unittest modules could not run there.

**A1.** On the walk path and on the parser-limit path, under both interpreters, the CLI's line is exactly `UNUSABLE: ` plus the in-tree detail: `the bundle cannot be read (it nests more than 100 arrays and objects deep)`, exit 2, 0 bytes of stderr.
- Depth 100 is RED [canonical] in both.
- 101, 1,000, 9,997, 9,998, 12,000, 116,212, 116,213, 116,214 and 200,000 are UNUSABLE.
- The parse raised from 9,998 under 3.12 and from 116,213 under 3.14 (this file's mix of objects and arrays). Both paths give the same words.
- The non-depth rows are identical between 3.14 and 3.12: `diff` exit 0.

**A4.** Word for word: `UNUSABLE: the bundle cannot be read (KeyError: 'seq')` against in-tree `the bundle cannot be read (KeyError: 'seq')`. The same holds for `(TypeError: '<' not supported between instances of 'str' and 'int')` and `'NoneType' and 'int'`, exit 2.

**A5.** CLI `RED [canonical]: event seq 1 — [tenant_id] not a string` against in-tree `event seq 1: [tenant_id] not a string`. It holds for array or null `tenant_id`, array `literal`, object `actor_type`, and number or `true` `actor_ref`, exit 1. A null `actor_ref` is GREEN. A missing `tenant_id` stays `[tenant_id] missing`. Each verifier keeps its own separator convention (see A11).

**A6.** CLI `… a stored leaf does not equal sha256(0x00 ‖ row_hash) (event seq 1: [event_id] missing)` against in-tree `… a card_merkle leaf does not match sha256(0x00 ‖ row_hash) (event seq 1: [event_id] missing)`. The same holds for `not a string`. The parenthetical is identical; the leaf sentences differ, as they did before.

**A2.** A checkpoint id that is a UUID prints bare. `'… GREEN: forged'` is quoted in `anchored:` and `unverified:` lines. `7`, `True` and `['cp x']` print as their repr. `''` and `false` print as `#0`. All of this is identical in both verifiers.

**Stderr and exit codes.** Nothing spilled to stderr in any row except the one in A8, which is not this unit's doing. Exit codes are 0 GREEN, 1 RED, 2 UNUSABLE, as documented.

## 8 · The docs (item 7)

**EXPORT_FORMAT, the intro insertion.**
- "`seq`'s [type] … the verifier does not check" is true (§6; `[1]`/`null` probes).
- "the dated paragraph on that table's types, after P-2d" is true: A5 is at `:491`, P-2d at `:449`.
- "Nor is `checkpoint_id`'s "string" checked: P-2c's paragraph already reads a JSON number there" is true: `:440-441` says "a JSON number prints as its digits", and my probes printed 7, True and a list.
- *Reading a completion* is still the last section.

**The A6 paragraph (`:482`).**
- My own count on the pre-#294 verifiers (`git archive 3bd11065`, the parent of #294's verifier commit 854e3f75; `shapes_a9.txt`), over the eight A9/A6 shapes: GREEN in both verifiers were a `card_id` of 4, a `card_id` of `true`, and an `event_id` of 7 on the event and on its leaf. That is 3. The other five were tracebacks or raises.
- The A9 paragraph named one of the three. The correction names the other two, which makes three. On main all three are RED [merkle]. The paragraph is true.
- The words it quotes for a missing or non-string `event_id` match the CLI's output exactly.

**The A5 paragraph (`:491`).**
- It is true as a whole: the types, the layer, "derived over such a value, it verified GREEN before" (the red-first rows), and "a string `seq` … never reaches a pinned head" (§6).
- "one event whose `seq` is `[1]` or null still verifies" is true of a one-event bundle: GREEN in my probe. Two events `[1],[2]` are also GREEN; `1,null` is UNUSABLE.
- The reason given, that the #292 witnesses carry string seqs, is true: `_hostile_bundles` uses `"000001"` and `f"000002{brk}{FORGED}"` for every case.
- The clause "values it cannot order, make the bundle UNUSABLE" is not true of a card's own sort (A8).

**The A2 paragraph (`:508`)** is true (§7).

**The A1 paragraph (`:515`).**
- The words, the exit code and "refused in the same words" past the parser are true (§7).
- Its figures are copied from door 4624, whose `depth.py` reads "the deepest array nesting `json.loads` accepts is `9997` under 3.12.14 and `116213` under 3.14.3". Mine agree at 3.12. At 3.14 my mixed nest broke at 116,213 itself. The paragraph says this "depends on the interpreter and its stack", and it does.
- "the test fixture's export nests 5 deep" is true, and route-served exports measured 6 (A14).

**README (+14).** Each sentence is true by §7. The universal clause now covers `checkpoint_id` too.

**Nothing rewritten above a dated line.** The diff's only `−` line in the docs is `paragraph. A bundle that follows`, split for the insertion, with its words kept on either side. README is +14/−0.

## 9 · The ledger delta (item 8; the maker's §9)

**Sentences that hold.**
- "…and a checkpoint_id by the card_id's rule": true.
- The A5 sentence ("…is RED [canonical] on one line, however the canonical bytes were derived; it was GREEN. `seq`'s type is not checked."): true.
- The A6 sentence: true.
- The four witness names exist as written, with class and method (`TheStandaloneVerifier` / `ProofVerify`), and all four ran green in my 45-test run.
- "State: AMBER, unchanged" holds: the delta touches only the claim and witness columns. The row's other reasons, OpenSSL at 3.0.13 under emulation and journey 5 absent from door 4579's run (`exchange/CAPABILITY_LEDGER.md:297`), are left untouched.

**Sentences that overstate.**
- "A bundle nested more than 100 … is one UNUSABLE line (exit 2; in-tree `unusable`) … never a traceback" is too wide for the in-tree reader path (A9).
- "An event without `seq`, or with seqs the sort cannot order, is `unusable` in-tree, as it is UNUSABLE in the CLI" is true of the first sort only (A8).

## 10 · The runs and the walls (item 9)

- **`tools/archmap.py --check`:** `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration` / `archmap exit=0`.
- **`evals/check_landing.py --base 47c82414 --head 3dc3a5283ca0be13fbf3dfd7bee9c157ff52fcf3`,** in its own command:
```
check_landing: base 47c82414  head 3dc3a5283ca0  1 commit(s)  7 path(s)
• sealed set: ✓ none of the 12 sealed paths touched, no never-open lane touched
• append-only: ✓ 2 path(s) checked; 2 standing, 0 declared by this landing's landing-append-only trailer
• trailers: ✓ 1 commit(s), parsed by `git interpret-trailers --parse`
  · 3dc3a52 declares: unattended · rulings 89 99 110 · exchange/RULINGS_2026-09-25.md
• digests: ✓ 0 claim(s) added, 0 checkable against the tree
• person-data: ✓ clean over 488 added line(s) in 7 file(s) (packages/spine/pii.py; exemptions: 1 row(s) from packages/spine/tests/test_fictional_register.py)
check_landing: ✓ all five checks clean
check_landing exit=0
```
- **Trailers:** `git interpret-trailers --parse` gives three, contiguous: Landing-Basis, Co-Authored-By, Claude-Session.
- **Sealed set untouched:** none of the brief's sealed or walled paths appear in `git diff --name-only`; the `grep -x` exit was 1, meaning none.
- **The `−` lines:** all 19 are re-expressed by the cure: the `read_export` docstring tail and `json.load`, the `VerifyResult` docstring and comment, the seq sort, two P-2c comments, the `malformed`/`rows`/`checkpoints` name lines, the two `card =` lines, the two leaf-sentence tails, the test import widened by exactly three names, and the one EXPORT_FORMAT split. No assertion was removed.
- **Hidden characters:** none in the `+` lines; the categories Cc, Cf, Zl, Zp, Co, Cn and non-ASCII spaces gave `[]`.
- **The CLI header's "`payload` appears … exactly once"** still holds: tokenize finds both tokens on `:441`.
- **The throwaway:** `git status --porcelain` in it was empty (0 lines) before removal. The container count was 0. The throwaway was removed (`worktree remove exit=0`; path gone; `worktree list` 0).
- **The standalone run the README shows,** on the maker's fixture `proof.json` + `ca.crt` copied to my scratch: main's CLI and the tip's CLI give exit 0 twice each, stderr 0 bytes, `cmp nohead=0`, `cmp head=0`. The sha256 prefixes are `ea6208b293bb0ceb` (no head) and `a7b958c04593a43f` (head pinned), the maker's figures.
- **Door 4624's A3.** The ledger row at `47c82414` already carries the narrowing ("door 4624 A3 narrowed the sentence: a missing `seq` is UNUSABLE, and a leaf row of the wrong shape is passed over, not refused"). The new delta does not reopen it. A3 is closed.
- **Door 4624's A7** stands and widens (A13).

## BLOCKING

**None.**

## Advisory

- **A8. A card's own seq sort can still raise, in both verifiers, on main and at the tip alike. So the unit's new sentences about "seqs the sort cannot order" are true of the first sort only.**
  - A bundle whose seqs are `[1,"x"]`, `[NaN]`, `[1,5]` in chain order, with the first and third on one card: the global sort orders them without comparing the first with the third. The card's own `card_events.sort` does compare them and raises. NaN is non-standard JSON, but Python's `json` reads it. No token is needed.
  - The CLI at `:533` sits outside the read block's `try`: exit 1, empty stdout, 795 bytes of stderr ending `TypeError: '<' not supported between instances of 'int' and 'str'`. The in-tree verifier at `:479` raises the same `TypeError`. On main the result is identical (903 bytes of stderr) (`percard_probe.txt`). F-1's "never a stack-trace" is open for this input. There is no forged verdict.
  - Sentences it contradicts: EXPORT_FORMAT `:491` ff. "an event without one, or values it cannot order, make the bundle UNUSABLE", and the maker's proposed ledger claim. `verify.py`'s header parenthetical ("a missing `seq`, seqs of two types") is true as scoped.
  - The cure looks small. `cards` is filled by iterating the already seq-sorted `events`, so each card's list is already in order and the per-card sort is redundant. Drop it in both verifiers, or catch it. This is the orchestrator's to owe; I commission nothing.
- **A9. The proposed nesting claim is too wide for the in-tree reader path.**
  - A value nested more than 100 deep inside an event's `canonical_bytes`, `prev_hash` or `row_hash`, or a leaf's `leaf_hash`, never reaches `verify_export`. `read_export` raises `TypeError: argument should be a bytes-like object or ASCII string, not 'list'` first, on main and at the tip alike. The CLI gives the TOO_DEEP line (`percard_probe.txt`).
  - The maker disclosed this in its §10, but the ledger sentence does not carry it. Narrow it. One way: "through the published CLI; in-tree, `verify_export` on any export, and `read_export` except where the depth sits in a base64 field, which it refuses by raising, as it refuses any non-string there".
  - Also pre-existing: `read_export`'s docstring names KeyError/ValueError, and it raises `TypeError` too.
- **A10. `read_export`'s stand-in misleads no caller (§5). A typed refusal would be plainer.**
  - The stand-in is a dict that is not an export. The in-tree path already raises for every other file-level defect, including A9's. A `ValueError` in the CLI's words would match the function's documented contract.
  - Against that, the worker would then hold such a card at layer `export` rather than `unusable`. Only an export nested past the parser's own limit reaches this path, and none from the database does (depth 6 measured).
- **A11. "In the CLI's words" (the maker's report on A5 and A6) holds only after each verifier's own conventions.**
  - The A5 separator differs: `—` in the CLI, `:` in-tree. The A6 leaf sentence differs as it did before; the field words and the parenthetical are identical.
  - The CLI twin compares the in-tree line word for word only for the three A4 cases. This is not a behaviour matter.
- **A12. Pre-existing, not this unit: a float or bool seq equal to the pin passes HEAD's seq comparison.**
  - `12.0 == 12`, `true == 1`. Only the row_hash compare refuses it, and a pin carrying that event's own row_hash is GREEN "head pinned and reached" (§6 variants 8 and 9). There is no forgery: the row_hash binds the exact seq literal.
  - The code comments "a seq that is not an integer … is refused as before, never ordered" (CLI `:477-478`; in-tree `:423-424`) are not literally true for these values. The unit's new EXPORT_FORMAT sentence, scoped to strings, is true.
- **A13. Door 4624's A7 stands and widens.**
  - This unit adds four more 2026-09-26 paragraphs under `## Added 2026-09-24, later — a malformed checkpoint row is named, and the rest is read`. That makes six 2026-09-26 paragraphs under a heading dated 2026-09-24, plus the intro insertion.
  - Each one is dated, and the maker gives its reason. Cosmetic.
- **A14. The figure the unit gives for "the producer's" depth is the fixture's, and route-served exports are one deeper.**
  - The CLI comment says "The test fixture's export nests 5", and EXPORT_FORMAT says "the test fixture's export nests 5 deep". Both are true and labelled as the fixture's.
  - I measured route-served exports at 6 (8 of 8), from payload depth 3 in `route.resolved` and `notice.dispatched`. If a producer figure is ever wanted, 6 is the measured one.

## Could not verify

- **CI** (ubuntu, Python 3.12 from `actions/python-versions`, CI's OpenSSL) was not run. The two unittest modules did not run under 3.12 because this machine's 3.12 has no `psycopg`. My 3.12.14 evidence is the DB-free matrix only (§7).
- **Python 3.10/3.11** were not available. That the cap sits under their default recursion limit rests on the documented default, not a measurement.
- **S2 over the full E\* set.** My sweep ran all ten sabotages against both whole modules. I ran no journey, rehearsal, terminal-organ or living-loop test on any sabotage. That they would stay green is an inference from the measured shapes and the schema (§3), not a run.
- **The producer's depth.** Measured over 487 tests in 24 modules: 53 exports, 8 of them served by `console_card_export`, and 2,658 staged payloads over 51 literals. Writer paths those tests do not reach were covered by my reading only.
- **The standalone comparison** used the maker's fixture file. I verified it with both CLIs myself but did not re-create it.
- **The origin tips** were read from my fetch at 14:44 IST and not re-fetched at the end.
- **The 3.14 parse limit.** I measured it on my mixed nest only; door 4624 measured pure arrays. The one-level difference is not reconciled; it depends on the stack.

## Slips, disclosed

- **Bytecode caches in my throwaway.** A test subprocess spawned during my depth-driver run wrote 61 `cpython-314.pyc` files into my throwaway worktree, although `PYTHONDONTWRITEBYTECODE=1` was set in my environment. They were ignored files, never staged, and I deleted the `__pycache__` directories before `git worktree remove`. `git status --porcelain` was empty throughout.
- **Two refused commands.** A `sleep`-then-read command was refused by the harness, and a read-only `echo '====='` failed under zsh's `=` expansion. Neither had any effect.

## Cost

- **Tokens:** the remaining-token counter read 14,986,938 at my first tool result and 14,672,556 at my last read, a difference of 314,382. What it counts is not established.
- **Tool uses:** about 80, by my own tally, not a harness count.
- **Wall time:** 14:44:50 IST to about 15:12 IST, roughly 27 minutes. The longest runs were the sabotage sweep (09:20:54Z–09:30:03Z) and the 487-test depth driver (09:30:47Z–09:39:00Z).
- **Agents spawned:** 0.
- **Container:** `spine-intake-test-pg-4628` only; the count was 0 at the end.
- **Worktree:** `door-4628`, removed.

SAFE
