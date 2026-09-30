*Saved by the orchestrator from bypass door 4773 (the two-digest re-binding for the held verifier fix)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# BYPASS DOOR 4773: the two-digest re-binding of `tools/stranger_sources.json` for the held per-card verifier fix `1496ba3c` (ruling 123; rulings 64 and 89)

*Returned as text because the harness refuses a sub-agent's report file. In this report `<S>` means the session scratchpad and `~` means the home directory.*

## Basis

- **Who judged.** Door 4773, Claude Opus 5.5, run at the effort my definition pins (extra-high). The founder asked for high. I cannot see any served-model metadata beyond the harness's own statement.
- **What I made.** None of what I judge. Maker 4630 wrote the fix. The hand made the re-cut. Door 4755 did the ordinary review. Maker 4772 is making the landing and the re-binding commit. I spawned no agent, pushed nothing and used no `gh` or network. I edited no tree except my own detached scratch worktree, which I restored after each probe and have removed.
- **Tips**, all read from W2's local refs with no fetch:
  - judged: `1496ba3c6d05c10418930c747eb89c40ec85267a`, whose parent is `aec4670ba83f7613a85f83a33628e2034ffa5c3e`;
  - `origin/main` = `85434a0e40a8baea4ca094a29e73f407a55e47ff`. All 12 paths it changes since `aec4670b` lie under `exchange/`, `evidence/` or `session/`, so the product tree is the same;
  - C (records, read only) at `1c65504b14bc2a7999819c3e463f827d1d08fa9f`, holding door 4755's report.
- **The re-binding commit does not exist yet.** When I looked, no branch in W2 carried maker 4772's re-binding. I therefore built the change the brief describes from the tip's own contract, and judged those bytes (finding 3 gives their sha256).
- **Read whole:**
  - both briefs;
  - `THE_HANDOFF.md` §2, §3 up to §3.11, and §8 with its §8.8 index;
  - `TESTING_DOCTRINE.md`;
  - `STANDING_AUTHORITY.md` rules 20 and 27–38;
  - `CHECKER_CHANGES.md` entries 12, 14, 22, 23 and 24 and the list of all entries;
  - ruling 123 in `RULINGS_2026-09-30.md`;
  - door 4755's report;
  - `tools/stranger.py`, `packages/spine/tests/stranger_capture.py`, `packages/spine/tests/test_stranger.py`, `tools/STRANGER_STAGE1.md` and `tools/stranger_sources.json`;
  - both bound files whole at the tip (`verifier/verify_libration_export.py`, 666 lines; `packages/spine/tests/test_third_party_verifier.py`, 1082 lines), and the unit's whole diff against the base.
- **Clock.** `date` read `Wed Sep 30 23:37:02 IST 2026` at the start and `Wed Sep 30 23:54:18 IST 2026` (18:24:18Z) at closure.
- **Environment.** macOS; Python 3.14.3; OpenSSL 3.6.3; Docker 29.8.1. This is not CI.

## Findings

**1. The four digests, computed by me** (`git show <c>:<path> | shasum -a 256`):

| commit | `test_third_party_verifier.py` | `verify_libration_export.py` |
|---|---|---|
| `aec4670b` and `85434a0e` | `823143676d9b60593d9012948f98d7e8912676b9a8b1fb76faf46a8c05ca8e4a` (blob `70e4bd5b`) | `8efda8b728381e0602aee9b0dbe945efe72a585383ced30d453ef57af5d5f049` (blob `cb01f897`) |
| `1496ba3c` | `4898fc2db945da7440281507b30f735baedbdf66279c2ef0238f8a3b359c51a6` (blob `afa135a6`) | `c612822961be3a03930286ceb3d69c66378800e31d35fec0a796164f91fa3dac` (blob `12c5e23a`) |

- All four equal the brief's values and the values door 4755 signed in its finding 8.
- The original commit `4b28f9a3` holds the same two blobs.
- `git patch-id --stable` gives `a726e0b2a6d6431ba46f4d70e217554534bab573` for both `1496ba3c` and `4b28f9a3`.
- The instrument's own code and contract are identical at base, main and tip:
  - `tools/stranger.py`, blob `99e3cb4d`;
  - `stranger_capture.py`, blob `03dcee25`;
  - `tools/stranger_sources.json`, blob `9ea3d6a3`.

**2. The two bound files, base against tip.**
- Numstat is `9 3` for the verifier and `29 2` for the test file. The unit's six files sum to +114 −10.
- I compared syntax trees (`<S>/4773/probes/ast_4773.py`):
  - **The verifier.** No definition is added or removed, and all 18 module-level statements are equal. Only `verify_export` differs, and by exactly one removed statement: `card_events.sort(key=lambda e: e['seq'])`. The rest of the diff is comments.
  - **The test file.** Its only module-level difference is the import from `test_proof_verify`, which gains `A4_CARD` and `_percard_bundle`. `TheStandaloneVerifier` goes from 37 methods to 38 (26 `test_` to 27). No method is removed and no existing method's tree changed. The one added method is `test_a_CARDS_seqs_the_first_sort_never_compared_are_one_line_never_a_traceback`.
- **No existing assertion or bound in either file is weakened.**

**3. The re-binding, built by me from the tip's contract by exact string substitution** (`<S>/4773/probes/contract_4773.py`, output in `contract_4773.txt`):
- Lines differ at 23 and 25 of 27, the two digest lines.
- The keys are unchanged (`reviewed_base`, `required_ids`, `files`).
- `reviewed_base` is unchanged (`ac26388c7d8173a6d0942dbbfb351a58ace913b3`).
- `required_ids` is unchanged (6).
- The 14 file names are the same and in the same order. 12 digests are unchanged, and the 2 moved digests equal the tip files' sha256.
- sha256 of the contract: old `c11193524e013f9d8552cded3bcd8f1329a6a5029dbc5fb989255245eb3f2968`, new `430252678ce2ef94706e8f52b311c54db1a5a3048c28dc5f2f944b97f4e6161d`.
- No other file in the tree pins either old digest or blob. My grep for `8efda8b7`, `823143676d`, `cb01f897` and `70e4bd5b` hits only this contract and dated evidence prose. No census anchor, allowance or count names these modules (the ledger's `HEDGED` is empty).

**4. Every check the instrument performs, before and after.** Code line numbers are for the unchanged files at the tip.

| check | where | changed by the re-binding? |
|---|---|---|
| selection equals `capture.REQUIRED` | `stranger.py:134-135` | no |
| coverage: the 14 names equal the required set | `:137-146` | no |
| each bound file's sha256 equals the contract | `:147-149` | **2 of 14 expected values move**; the rule is unchanged |
| exact ordered selection | `:30-39` | no |
| one lifecycle per store | `:105-107` | no |
| lifecycle validation | `:124`; `stranger_capture.py:69-178` | no |
| child: `check_source` before the run | `:165` | no |
| child: shell-safe openssl | `:167-169` | no |
| child: loader errors refuse | `:174-175` | no |
| child: `tests_complete` | `:178-179` | no |
| child: source unchanged after the replay | `:181-182` | no |
| child: store audit | `:183` | no |
| `validate_child`: report fields, the files set, per-file path, symlink and digest, the event stream, lifecycle, blob identity, `check_source` again | `:198-233` | no |
| `validate_child`: provenance `verifier_sha256` equals the contract's verifier digest | `:234-237` | its expected value moves with the verifier line |
| `validate_child`: `audit_exports` | `:238` | no |
| supervisor: timeout, and exit 0 is not proof | `:256-262` | no |
| capture checks | `stranger_capture.py:302-431` | no |

The capture checks in that last row are:
- head bracketing and head reach;
- CLI source path at start and at completion;
- the verifier's digest unchanged during the run;
- trust, head and mode against the unchanged `CONTROLS`;
- 10/14 coverage;
- the verdict grammar;
- primary identity;
- at most 5 additional pinned GREEN checks.

- **Cross-runs of `check_source` on planted roots** (the 14 files and the contract taken from each commit):

  | tree + contract | result |
  |---|---|
  | tip + old | `REFUSED - packages.spine.tests.stranger_capture.Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py` |
  | tip + new | `PASS, 14 files bound` |
  | base + old | `PASS, 14 files bound` |
  | base + new | `REFUSED - … packages/spine/tests/test_third_party_verifier.py` |

- **`test_stranger` in one process, my worktree first on `sys.path`, worker 4773:**

  | tree + contract | result |
  |---|---|
  | tip + old | `Ran 34 tests in 1.557s` / `FAILED (errors=44)`; all 44 are `Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py` |
  | tip + new | `Ran 34 tests in 5.168s` / `OK` |
  | base + old | `Ran 34 tests in 4.711s` / `OK` |
  | base + new | `Ran 34 tests in 1.588s` / `FAILED (errors=44)`, the same message |

- **Sabotages over tip + new; every one is refused:**
  - s1, the test digest reverted alone → `…: packages/spine/tests/test_third_party_verifier.py`.
  - s2, the verifier digest reverted alone → `…: verifier/verify_libration_export.py`.
  - s3, one hex digit of the verifier digest changed → the verifier named.
  - s7, the verifier digest in upper-case hex → the verifier named.
  - s4, a fifteenth bound file added → `source contract coverage changed`.
  - s5, the verifier entry dropped → `source contract coverage changed`.
  - s6, `required_ids` reordered → `source contract has another selection`.
  - s8, the unit's verifier reverted with the re-binding kept → `source differs from reviewed contract: verifier/verify_libration_export.py`.
- **Two sabotages of my own on the instrument's code:**
  - I made `check_source` skip the verifier's digest and left the verifier at its old digest. `test_stranger` gave `FAILED (errors=44)`, all `…: tools/stranger.py`: the instrument binds its own source.
  - I then also re-bound `tools/stranger.py`'s digest to the sabotaged bytes, a third moved line. `test_stranger` gave `FAILED (errors=18)`, all `Refused: child verifier is not the bound published source`: the provenance check binds the verifier a second time.
  - A JSON-only re-binding cannot widen anything: each file has exactly one expected string, and it is compared by equality.
- My worktree was restored with `git checkout -- <paths>` after each probe: `status --porcelain` printed 0 lines, and the blobs equalled the tip's.

**5. The instrument end to end, at the tip.**
- **Under the new contract.** `python3 -B tools/stranger.py replay --output <S>/4773/replay-tip-new --reserved-worker 4773`, 18:14:04Z–18:16:11Z, exit 0: `{"ceremony_complete": false, "child_exit": 0, "evidence_complete": true, "resource_cleanup": "unmeasured", …, "timed_out": false}`.
  - Its `result.json`: `Ran 6 tests in 125.348s` / `OK`; `exports = {'additional_cli': 0, 'original_cli': 14, 'original_responses': 10, 'originals_verified': 10}`.
  - Provenance: `verifier_sha256 c612822961be…`.
  - The eight controls are refused at their expected layers; the six expected successes are GREEN; stderr was 0 B on all 14.
- **Under the old contract,** 18:20:25Z: exit 1, `evidence_complete: false`, child error `Refused: source differs from reviewed contract: packages/spine/tests/test_third_party_verifier.py`.

**6. Door 4755 read every changed byte of the two bound files.**
- Its Basis says it read the verifier whole at the tip, plus "both test diffs and the helpers they call".
- The test file's changed bytes are exactly the diff (import hunk and new method; +29 −2). Its finding 1's numstat (4/2, 9/3, 44/0, 29/2, 19/0, 9/3) equals mine, and so do its patch-id and blob identity.
- It ran the new CLI twin red at the base (`:656`, the traceback) and green at the tip. Its σ-CLI, which restores the sort, reddened only that twin.
- Finding 8 signs exactly the two sha256 values of finding 1 above, and I re-derived both.
- The file's unchanged bytes were bound and reviewed before (digest `823143676d…`).
- **So the two moved digests bind only reviewed bytes.**
- The unit's changes to files that are not bound (`test_proof_verify.py`, `proof/verify.py`, `proof/export.py`) also run inside the replay, through imports. Door 4755 reviewed them, but they are not bound. That ceiling was already there (A3).

**7. What the re-binding admits for a bundle the old verifier refused (door 4755's finding 3), re-measured by me.**
- **Method.** `<S>/4773/probes/f5_4773.py`, output in `f5_4773.txt`. Fictional bundles only; rows are chained in the order of the verifier's one sort; tokens come from a local test authority, whose private keys I have deleted.
- **Pattern: seqs 3 (card X), NaN (card Y), 1 (card X).**
  - With X's root anchored over the second sort's order: base GREEN, tip `RED [merkle] … no checkpoint carries this card's recomputed Merkle root`. The same holds pinned to the chain's own head `1:`.
  - With X's root anchored over the one sort's order: base RED [merkle], tip GREEN, pinned too.
  - With X anchored over both orders: GREEN at both.
  - An integer control is GREEN at both, pinned and unpinned.
- **Beyond door 4755's table: the A8 shape, stamped.** Seqs `[1,"x"]` (X), `[NaN]` (Y), `[1,5]` (X), with X anchored over the one sort's order:
  - base: `exit 1, 0 stdout line(s), stderr 1161 B … TypeError: '<' not supported between instances of 'int' and 'str'`;
  - tip: `exit 0 … GREEN: 2 anchored card(s)` (unpinned).
  - So besides the GREEN↔RED flip, a bundle the old verifier crashed on can now read GREEN.
- **Judgment: this is a change in what a non-JSON input does, not a weakening of the instrument.** The reasons:
  - (a) Every such GREEN still requires the pinned authority's token over `sha256(root ‖ range)` for exactly the leaves the verifier recomputed. No GREEN appeared without one.
  - (b) `seq` is bound by CANONICAL (the canonical bytes re-serialize the event's own value) and by CHAIN. CHAIN walks the same sorted `events` that the `cards` fill walks, so at the tip a card's leaves are always its chain-order subsequence. At the base, a NaN-bearing card could be re-sorted into an order the chain does not have.
  - (c) The two verifiers' acceptance sets differ symmetrically; neither contains the other.
  - (d) The base's "refusal" of the A8 shape was an uncaught `TypeError`, which the tool's F-1 contract calls a defect, not a rule.
  - (e) NaN is not JSON. Libration's producer writes `seq bigint NOT NULL` (`db/migrations/0002_sealed_store.sql:112`). And all 14 route-served readings are byte-identical between base and tip (see What a person sees).
  - Without NaN, the removed sort is behaviour-neutral. For me that is a reading, not a proof: sorting a list the first sort already ordered consistently, with a stable sort, changes nothing. Door 4755 measured it on 105,930 NaN-free lists with 0 reordered and 0 raised.

**8. Precedent and revert.**
- By entries 14 and 23, the landing owes one register entry for this re-binding, showing ruling 123's five conditions: the ordinary door (4755's finding 8), one digest per changed bound file (two), the refusal recorded first, this door's NO, and the entry with its revert and digest line.
- By the register's precedent, the published verifier's behaviour change and the two added witnesses are not checker changes. No entry among 1–24 registers a verifier fix, and added behaviour witnesses have been left unentered.
- The revert is joint. Reverting either half alone restores a refusal: s1 and s2 revert one digest; s8 reverts the verifier with the contract kept.

**9. The answers.**
- **Bypass (rulings 64, 89): does any check weaken, skip or acquire a bypass?** `NO`. No instrument code moves. Exactly two expected values move, each to reviewed bytes. Every sabotage I ran is refused. The replay completes under the new contract and refuses under the old.
- **Ruling 123: does this bind unreviewed bytes or weaken the instrument?** `NO`.

## What a person sees

- **A stranger holding a lawful export.** Nothing changes. I re-read the replay's 14 retained original CLI inputs from five route-served journeys, controls and the ESS path included, with base's and tip's published verifier (`<S>/4773/probes/rerun_4773.py`). Base equals tip byte for byte in (exit, stdout, stderr), with 0 B of stderr.
  - 13 of the 14 equal the retained outputs outright.
  - The 14th (`honest-ess.json`, which uses `--explain`) equals its retained output once its `--explain` line's CA file path is put back. That path is the only difference.
- **A stranger holding a self-consistent NaN-bearing bundle.** The verdict can differ by verifier version, in both directions. A bundle that was a traceback can now be one GREEN line, and it can only be GREEN under the authority's signature.
- **Operators and members.** No surface changes.

## BLOCKING

**None.**

## Advisory

- **A1. The register entry's disclosed ceiling should name the traceback→GREEN movement, not only GREEN↔RED.**
  - Measured in finding 7: a stamped A8-shape bundle is a base traceback (exit 1) and a tip GREEN (exit 0).
  - Door 4755's A1 cure (refuse a non-finite `seq` as UNUSABLE in both verifiers, as its own unit) closes both movements, since each needs NaN.
  - Cure: one clause in the entry, in these words or better: "a NaN-bearing bundle the base verifier crashed on can read GREEN at the tip under the pinned authority's token (door 4773)".
- **A2. My NO covers exactly these bytes.**
  - The landed `tools/stranger_sources.json` should have sha256 `430252678ce2ef94706e8f52b311c54db1a5a3048c28dc5f2f944b97f4e6161d` and numstat `2 2`, over a tree whose 14 bound files equal `1496ba3c`'s.
  - The landing door should compare against this. A different formatting of the same two moves is outside what I checked.
- **A3. Ceilings that were already there, carried forward as entry 23 did.**
  - `reviewed_base` is read by no check. Setting it to 40 zeros still gives `PASS, 14 files bound`.
  - After this re-binding it names `ac26388c`, while 4 of the 14 bound files were judged later: `stranger_capture.py` (entry 14) + `test_living_loop.py` (entry 23) + these 2.
  - The contract's only guard is review (E-29, still open).
  - The replay runs unit-changed bytes that are not bound, through imports: `test_proof_verify.py` +44, `proof/verify.py` +9 −3. Door 4755 reviewed them.
- **A4. Door 4755's A2, re-measured on five route-served exports** (`fileorder_4773.txt`).
  - With `events[]` reversed, base, tip and base-with-σ-own are all GREEN (7, 4, 1, 6 and 1 cards), pinned. Tip-with-σ-own is `RED [merkle]` on all five.
  - The removed sort was a redundant guard. File-order independence now rests on one line with no witness, and the named replay would not refuse σ-own either, because its controls read the exports in seq order.
  - Cure: door 4755's reversed-`events[]` twin witness.

## Could not verify

- **The re-binding commit itself.** It did not exist in W2 while I judged, so I cannot verify its bytes, that its refusal is recorded first, or its message. My NO is on the bytes in A2.
- **CI** (ubuntu, Python 3.12) and the **full oracle**: not run (the never-line).
- **The in-tree verifier on my NaN bundles:** not run by me. Door 4755 ran it on its own bundles.
- **That no NaN-free JSON seq set diverges:** a reading plus door 4755's fuzz, not a proof of mine.
- **Resource closure beyond my own container name and volumes:** the replay leaves `resource_cleanup` unmeasured by design.
- **The live remote:** no fetch.
- **Served model and effort metadata:** not available to me.

## Closure

- **Container.** `spine-intake-test-pg-4773` was created and removed by the fixtures' own `start_db`/`stop_db`. At the end: 0 containers and 0 volumes matching 4773. The three other `spine-intake-test-pg` containers that were running are not mine, and I left them untouched.
- **Processes.** 0 of mine remain.
- **Worktree.** I deleted 13 `__pycache__` directories that a subprocess wrote. `git -C <W2> worktree remove <S>/4773/wt` exited 0; the path is gone, and `worktree list` shows 0 entries for 4773. Before removal it was at `1496ba3c`, clean.
- **Scratch.** `<S>/4773/` keeps the probes, the captures, the replay outputs and `contract-new.json`. The two test-authority private keys are deleted.
- **Harness refusals.** The harness refused nothing.
- **Slips, disclosed.**
  1. One blob loop wrote `"$c:tools/…"`, which zsh read as the `:t` modifier ("ambiguous argument"). I re-ran it with `${c}`. The earlier digest loop was unaffected, and its values match the brief and door 4755.
  2. My first rerun comparison flagged `honest-ess.json` because of the CA path in its `--explain` line. I resolved it as described above.
  3. One `git log` format printed the commit author's address in my own tool output. It is not reproduced here.
- **Cost.** About 45 tool calls; 0 agents spawned. The remaining-token counter read 14,976,609 at the start and 14,692,860 at the end, a difference of 283,749; I have not established what it counts.

SAFE
NO
