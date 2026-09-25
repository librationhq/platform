*Landed copy: 3 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` in this copy (records door 4537, B4: the account name in such a path is person-data by shape); nothing else differs from the report the agent wrote.*

# MAKER 4548 — M-4, journey rehearsal 5 of 5: the Verifier, establishing what happened

Report written at 2026-09-25T07:15:59Z (UTC, from `date -u` in the writing command). Maker: worker 4548 (Opus 5.5, xhigh). I spawned no agents.

## 1 · The tip

- `git rev-parse origin/main` at my start (2026-09-25T06:51:31Z): **`9cda4210a37651d7d04307e6afe46e7abb8083de`**. I built on it.
- U11i check at that tip: `git show origin/main:packages/spine/notify/correction.py` defines `RETURN_HOLDS` at line 203 with nine words: `reopen_not_sealed`, `correction_not_sealed`, `correction_unreadable`, `awaiting_confession`, `last_inch_open`, `never_sent`, `no_last_inch`, `unreached`, `reach_unreadable`. **9 = 9.** The tip carries U11i.
- Worktree: `~/Work/.libration-platform-worktrees/m4-j5-4548`, branch `claude/m4-j5-verifier-establishes-4548`, made by the brief's exact `git worktree add` command.
- **`origin/main` moved while I worked.** It moved to `d107ad49b0d75c53235c7bc3a53ec64143a8cb64` (records part 7c: five `exchange/investigations/*.md` files and one `session/HANDOFF_LOG.md` line; `git diff --stat 9cda4210 origin/main` shows 6 files, 2709 insertions). None of those paths is one I touched. `grep -c "investigations\|HANDOFF_LOG" ARCHITECTURE_MAP.md` answers `0`, so the regenerated map does not depend on them. I did not rebase. The branch stands on `9cda4210`.

## 2 · The unit: what it walks, leg by leg

The unit is one module, `packages/spine/tests/test_journey_5_verifier_establishes.py`: one class, `VerifierEstablishes`, and one test method, `test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE`.

**The story.** It is one fictional card on the living loop's campus (Loop Hall; fictional residents; `@example.edu`; `+1555015x`):
1. The card goes from a member's report to `(active, verified_resolved, protect_complete)` by D-7's `_to_the_gate`, borrowed whole.
2. One beat with the local test authority and its pinned CA ends it at `resolved`.
3. Harm is found after it closed. A named human corrects it (`POST …/corrections`, harmed resident `loop-okafor`) and reopens it (`POST …/reopen`).
4. A beat seals the correction. The confession is authorized (`POST …/confessions`), and a beat flies it to the harmed resident's (fake) number.
5. A named human ends it (`POST /notices/{id}/resolve`), and the next beat returns the card (U11i: `returned: 1`, `(resolved, verified_resolved, protect_complete)`).

**Reuse.** No helper is re-typed:
- The campus (`setUpClass`, which builds the class's own database with `start_db()`), `tearDownClass`, `_understanding`, `_beat`, `_report`, `_notice_of`, `_sign_in`, `_work_orders_of`, `_tuple_of`, `_to_the_gate`, `_authority` and `_skeptic` are **borrowed as class attributes** from `test_living_loop.LivingLoop`.
- `_ess_openssl` is borrowed from `test_third_party_verifier.TheStandaloneVerifier`.
- `_restatus` is imported from `test_proof_verify`.
- They are borrowed, not inherited, because a subclass would run every LivingLoop test a second time. The modules are imported as modules, not classes, so the loader does not collect them here.
- The only new helper is `_stranger`: it runs the published CLI over one tampered copy of the bundle and returns the exit status and output.
- One 5-line hexdump expression is copied, with attribution, from `test_third_party_verifier.py`'s planted leg. It is inline code, not a helper.

**Which side of the line.** Every human act is a route. Every machine act is `worker.beat`. The seams are D-7's own, inherited and named in the docstring: `record_poll`, and the protect `UPDATE`. The model is stubbed, both wires are fakes, the authority is the local test TSA, and ④c uses the verifier arc's ESS `openssl` shim.

| leg | ledger row | the property asserted | the refusal asserted |
|---|---|---|---|
| ① privacy | J-all.privacy | the export is the operator's to fetch | a cookieless `GET /api/console/cards/{card}/export` → 401, detail carries "no witnessed session", and the body carries neither the card id, nor `loop-okafor`, nor `member_ref` |
| ② the verdict | J-5 | the route's bytes, written to a file, are GREEN in the published CLI's own process with `--ca` and `--head` pinned (the borrowed `_skeptic`; the head is read from `spine.chain_state`) | carried by ④ |
| ③ what happened, from the bundle alone | J-5 (U11i visible in the export) | this card's story is in order (`report.received … notice.approved … card.proof_finalized, correction.issued, card.reopened, notice.approved, notice.dispatched, notice.resolved, card.reterminalized`). The tail of the verified chain IS this card's `card.reterminalized`, whose payload is `from_correction == [the correction's event id]` and `prior_terminal == "resolved"`. That correction id is a `correction.issued` event in the bundle. The return's `checkpoint_id` is a checkpoint row in the bundle. `correction.issued` and `card.reopened` are `human`/`dean-rivera`, and the return is `system_job`/`worker.terminal`. The operator's second fetch equals the verified events | carried by ④ |
| ④a a flipped byte | J-5 / R-S8.tamper | — | one hex character of the correction id the return names is flipped → exit 1, `RED [canonical]: event seq <tail> …` |
| ④b a rewritten tail event | J-5 / R-S8.truncation | — | the return is rewritten to `from_correction: []`, and its canonical bytes, row hash and Merkle leaf are re-derived by the forger (`_canonical`, `leaf_hash`). Head pinned → exit 1, `RED [truncation]: …`. Head not pinned → exit 1, `RED [merkle]: card <card> — no checkpoint carries …` |
| ④c a planted imprint | J-5 / R-S8.tamper | the honest bundle passes BY the composed ESS path first (exit 0, "the ESS wrinkle path" in the `--explain` transcript) | a genuine token from the pinned authority over ANOTHER digest, with its reply's unsigned status carrying the hexdump of this card's checkpoint digest (door 4483 B1's shape, `_restatus`), put on the one checkpoint over the card's final root → exit 1, `RED [timestamp]: card <card> …` plus `unverified: checkpoint <K> [timestamp] over card <card>'s root` |

**Red first.** I measured this on the finished module at `9cda4210`. Each sabotage is one hunk, applied by my driver, run, then restored by `git checkout -- <file>`. The driver asserts that the porcelain is only the new module again. The diffs are in my scratch folder (§5).

| σ | file | hunk | result (the first failing assertion, copied from the run) |
|---|---|---|---|
| s1 | `packages/spine/api/console_api.py` | drop `operator: WitnessedOperator = Depends(require_operator),` from `console_card_export` | exit 1 at line 190 `self.assertEqual(asked.status_code, 401, …)`: `AssertionError: 200 != 401` (①) |
| s2 | `packages/spine/worker.py` | `"from_correction": ids,` → `"from_correction": [],` | exit 1 at line 218: `AssertionError: Tuples differ: ([], 'resolved') != (['5b4252ee-…'], 'resolved')` (③) |
| s3 | `verifier/verify_libration_export.py` | `if canonical(envelope) != e["canonical_bytes"]:` → `if False and …` | exit 1 at line 256: `AssertionError: 0 != 1 : GREEN: 1 anchored card(s); all 44 events covered …` (④a) |
| s4 | `verifier/verify_libration_export.py` | `if expected_head is not None:` → `if False:` | exit 1 at line 279: `AssertionError: False is not true : RED [merkle]: card … — no checkpoint carries this card's recomputed Merkle root` (④b) |
| s5 | `verifier/verify_libration_export.py` | `if imprint != digest_hex:` → `if False:` | exit 1 at line 307: `AssertionError: 0 != 1 : a PLANTED imprint anchored a digest no token signed: …` (④c) |

The line numbers are those of the module as it stood at the sabotage runs. The later docstring-only edit (two sentences made narrower, before the commit) added 2 lines above them. `(5 of 5 red, each at its own leg)`. No sabotage touched a sealed path. None was committed. `git status --porcelain` after each restore printed only `?? packages/spine/tests/test_journey_5_verifier_establishes.py`.

**Ceiling marked.** One `ponytail:` comment: this campus holds one card, so the tail is always this card's. The upgrade path is to walk a second card when G-A16-c's shielded export changes what one card's bundle carries.

## 3 · Legs not walked (the tree cannot walk them; left out of the module, named in its docstring)

| leg | ledger row(s) | the missing mechanism, measured |
|---|---|---|
| the as-of question | J-5 ("The as-of question cannot be asked (AC-9)"); AC-9; G-A9-a | No query, function or route answers "what did the system know about card X at time T". `git grep -n "as_of\|asof\|at_time\|valid_time" -- packages/spine/api packages/spine/console packages/spine/proof packages/spine/store` finds one line, and it is not an as-of reader: `app.py:864` is a column list for `member_contacts`. **Also measured from the CLI's own code:** layers 3+4 judge only the checkpoints whose root equals the card's recomputed CURRENT root (`over = … if o[1]["root_hash"] == root`). So an earlier state of a card cannot be verified from the bundle by the published CLI either. The owed mechanism is G-A9-a's as-of layer, plus a way to prove a card's prefix (for example, a per-card consistency proof). |
| the appeal | J-1.appeals; AC-13; G-A13-b | Nothing produces an appeal. `git grep -c "spine.appeals" -- packages ':!packages/spine/tests'` exits 1 (no match: 0 production references). No route in `packages/spine/api` names an appeal. The whole of it is the table (0004), its literals (0002) and its permanence guard (0112). The owed mechanism is G-A13-b: the producer and the route (`appeal.opened`, answered by the named human, `appeal.answered` sealed). |
| a person's own record | E10.6; G-A13-a (WAITS-FOUNDER) | The export route's own docstring names it "a FUTURE LAWFUL DOOR", not this one. |
| the export's reach, as a leak | J-all.privacy; AC-16; G-A16-c | The bundle for one card is the tenant's whole chain (`proof/export.py`). This campus holds one card, so the leak is not exercised. ① (the gate) is the only privacy leg walked. |

## 4 · Ledger: proposed row text (for the hand to apply at landing; I did not edit the ledger)

**No state move.** J-5 stays **AMBER** for two reasons:
- its witnesses, mine included, drive the published verifier's OpenSSL, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x;
- the as-of question is unbuilt.

My test is not in E\*. By TESTING_DOCTRINE §2's letter it qualifies: its public entries are the console routes and the worker's beat, and its artifact is the published verifier's verdict on the route-served export in its own process. **E\* grows only by a dated append to §8, which is the hand's.** No door has run it yet, so no GREEN can rest on it.

J-5, proposed (the evidence column adds this unit's door report once it exists):

```
| J-5 | journey | Verifier, establishing what happened (essential journey 5). A stranger verifies an operator-fetched export with the published CLI in its own process, the CA and the head pinned; the J-5 rehearsal walks a returned card (U11i) to that verdict, reads the return from the bundle alone, and the CLI refuses a flipped byte, a rewritten tail event and a planted imprint. The as-of question cannot be asked (AC-9). Every witness drives the published verifier's OpenSSL, which doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x | route:GET /api/console/cards/{card_id}/export; route:GET /api/console/cards/{card_id}/ledger | tests/test_living_loop.py::LivingLoop::test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT; tests/test_third_party_verifier.py::TheStandaloneVerifier::test_z_the_UNTAMPERED_bundle_is_GREEN; tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE | n/a | evidence/maps/journeys-2026-09-24.md; evidence/doors/p2d-ca-before-egress-2026-09-24/DOOR-4510.md | AMBER |
```

Optional witness additions, with no state move; the hand decides:
- J-all.privacy, R-S8.tamper and R-S8.truncation: append `; tests/test_journey_5_verifier_establishes.py::VerifierEstablishes::test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE` to the witness column. It walks the export gate (①), two tamper families (④a, ④c) and a rewritten head refused as truncation (④b) on a route-served export.
- J-1.appeals: no change. It stays RED, and the rehearsal names it as a leg not walked.

**One guard change goes with any row that cites this module (a checker change, the hand's):** add `"tests/test_journey_5_verifier_establishes.py": _OPENSSL,` to `HEDGED` in `packages/spine/tests/test_capability_ledger.py` (line 140). It drives the same OpenSSL path as the five hedged witnesses. Without that entry a future GREEN could rest on it past the hedge.

## 5 · Evidence

Every run used `SPINE_TEST_WORKER=4548`, so container `spine-intake-test-pg-4548` on port 10049, and ran one run at a time. I removed my container at the end: `docker rm -f -v spine-intake-test-pg-4548` exited 0, and `docker ps -a` then listed 0 containers matching `pg-4548`. Each unittest command was `cd <worktree> && SPINE_TEST_WORKER=4548 python3 -m unittest <module> > <scratch file> 2>&1; echo "exit=$?"`. The exit status is the unittest process's own, never read through a pipe.

**1 · The module and the three base modules, green** (at the committed bytes; the module's sha256 before the commit was `dd1a7d86df788507…`, the same as the committed blob):
- `packages.spine.tests.test_journey_5_verifier_establishes` → `exit=0`, `Ran 1 test in 26.894s`, `OK`. This is the final run on the committed bytes. Earlier runs, before the last docstring-only edit, gave `Ran 1 test in 24.163s OK` and `Ran 1 test in 23.946s OK`. The evidence-tee run gave `Ran 1 test in 24.572s OK`.
- `packages.spine.tests.test_full_loop_rehearsal` → `exit=0`, `Ran 1 test in 24.466s`, `OK`
- `packages.spine.tests.test_living_loop` → `exit=0`, `Ran 20 tests in 50.137s`, `OK`
- `packages.spine.tests.test_walk_join` → `exit=0`, `Ran 1 test in 22.554s`, `OK`

**2 · Discovery and the map.**
- **I did not run `python3 evals/statespec_shards.py` as a command.** Its `main()` runs the whole sharded suite, which is the `spine-statespec` oracle row, and the maker may not run the full oracle. I drove the runner's own `discover()`, `partition()` and `check_complete()` by import instead (`python3 -c "…import statespec_shards as s…"`), with n computed by `main()`'s own formula on this machine (`min(6, cpus-2)` = 6). The output, copied:
  ```
  discovered: 126 modules; test_journey_5_verifier_establishes in discover(): True
  n=6: check_complete problems=[]; shard sizes [21, 21, 21, 21, 21, 21] ; J5 in shard [6]
  ```
- `python3 tools/archmap.py --check` at first exited 1: `archmap: ARCHITECTURE_MAP.md differs from regeneration at line 838`. The map counts the files under `packages/spine/tests/`, so a new test file moves it. I regenerated with `python3 tools/archmap.py > ARCHITECTURE_MAP.md`. The diff is 2 insertions and 1 deletion:
  - line 838: `**131 files** (…; 125 match \`test*.py\` …)` → `**132 files** (…; 126 match \`test*.py\` …)`;
  - one list line added: ``- `test_journey_5_verifier_establishes.py` ``.

  Then `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0` (re-run after the final edit, the same).

**3 · The separate-process verification.** I captured it by an evidence tee that logs every published-CLI `subprocess.run` the unchanged module starts: `scratchpad/4548/tee_stranger.py`, which was not committed. The module ran under it green (`Ran 1 test in 24.572s OK`). The honest verdict, copied (the temp paths are the run's own):
```
argv: <python3> ~/Work/.libration-platform-worktrees/m4-j5-4548/verifier/verify_libration_export.py /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-proof-_x9h88my/proof.json --ca /var/folders/m_/gyw4n2rx4dx5c8w0cb4690lm0000gn/T/libration-terminal-tsa-gs166cft/ca.crt --head 44:7e49c05165d769f5aa2053d1bf2fe3e9b2a3e00f5ccffb150df4886379ac3ef9
exit: 0
verdict: GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)
```
The five other runs in the same capture were exit 1 unless noted:
- ④a (`flipped.json --head 44:…`): `RED [canonical]: event seq 44 — the canonical bytes do not reflect the event's own columns`
- ④b pinned (`rewritten.json --head 44:…`): `RED [truncation]: the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export`
- ④b unpinned (`rewritten-unpinned.json`): `RED [merkle]: card 48a9f9ec-bc43-415f-8f67-c0a0e2c23d18 — no checkpoint carries this card's recomputed Merkle root`
- ④c honest, exit **0** (`honest-ess.json --openssl <shim> --explain --head 44:…`): `GREEN: 1 anchored card(s); all 44 events covered and verified against your CA bundle(s) (head pinned and reached)`
- ④c planted (`planted.json --openssl <shim> --explain --head 44:…`): `RED [timestamp]: card 48a9f9ec-bc43-415f-8f67-c0a0e2c23d18 — the RFC-3161 token does not verify over the root+range digest against your CA bundle(s), by either path`

"44" is the chain's length on this run's campus: the `seq` of the tail, which the CLI printed as "all 44 events".

**4 · The commit and the push.**
- The commit: `git -C <worktree> commit -q -F <msg>` → `commit-exit=0`.
- `git -C <worktree> status --porcelain` after the commit printed nothing (the line `porcelain-end` directly followed the command). The same was true after the push.
- The landing checker ran as its own command before the push, and the push was gated on its exit status (§3.19): `python3 evals/check_landing.py --base 9cda4210a37651d7d04307e6afe46e7abb8083de --head HEAD` → `check-exit=0`, last line `check_landing: ✓ all five checks clean`, with the person-data line `person-data: ✓ clean over 319 added line(s) in 2 file(s)`.
- The push: `git -C <worktree> push -u origin claude/m4-j5-verifier-establishes-4548` → `push-exit=0`, remote line ` * [new branch]        claude/m4-j5-verifier-establishes-4548 -> claude/m4-j5-verifier-establishes-4548`.
- `git ls-remote --heads origin claude/m4-j5-verifier-establishes-4548` → `f879b49590ce86a7d4f0101cb2ed24e46aa2cb83	refs/heads/claude/m4-j5-verifier-establishes-4548`.
- `git -C <worktree> log --oneline origin/main..HEAD`, with origin/main at `d107ad49` by then:
  ```
  f879b495 test: essential journey 5 — the verifier establishing what happened, walked as one story and judged by the published CLI in its own process (M-4, rehearsal 5 of 5)
  ```

**Files changed** (`git diff --numstat 9cda4210 HEAD`; lines = `git show HEAD:<f> | wc -l`; sha256 = the first 16 hex of `git show HEAD:<f> | shasum -a 256`):

| file | +/− | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|
| `packages/spine/tests/test_journey_5_verifier_establishes.py` (new) | +317 / −0 | 317 | `dd1a7d86df788507` |
| `ARCHITECTURE_MAP.md` (regenerated) | +2 / −1 | 1417 | `df04c90d45ef5a4f` |

**The branch sha pushed:** `f879b49590ce86a7d4f0101cb2ed24e46aa2cb83`.

**Revert:** before landing, the branch is simply not landed; it is never force-pushed or deleted by me. After landing: `git revert f879b49590ce86a7d4f0101cb2ed24e46aa2cb83`. That removes the module and restores the map's 131/125 lines. The two changes are one commit, so the map and the file set stay consistent.

**5 · Every number, defined and sourced.**
- **9** RETURN_HOLDS words: counted in the `git show … | grep -A12 RETURN_HOLDS` output.
- **126** modules / **6** shards / **21** each: `discover()`, `partition(mods, 6)`, as printed.
- **44** events: the CLI's own verdict line on this run's bundle.
- **131→132 / 125→126**: archmap's own generated line.
- **319** added lines: check_landing's own count (317 + 2).
- **5 of 5** sabotages red: my driver's five runs, each `unittest exit=1`, with the failing line copied above.
- Run durations: each unittest run's own `Ran … in …s` line.
- **6** stranger runs: lines in `stranger-commands.jsonl`.

Scratch evidence is in `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/4548/`: `sabotage.py`, `s1…s5.diff` and `.run.txt`, `tee_stranger.py`, `stranger-commands.jsonl`, `green-*.txt`, `check-landing.txt`, `archmap.txt` and `push.txt`. **The scratchpad is volatile**: copy them to the evidence branch if they are to be kept.

## 6 · What the brief asked that I did not do, and why

- **`python3 evals/statespec_shards.py` was not run as written.** Its `main()` runs the whole sharded suite, which is the oracle. I drove its discovery and partition functions instead (§5.2).
- **The as-of leg, the appeal leg and a person's own record were not walked.** The tree has no mechanism for any of them (§3). They are left out of the code and named in the docstring, as the brief requires.
- **`test_tenancy_guard` / `test_suite_integrity` were not run.** The brief does not list them. The SQL wall does not trigger either: `grep -n -E "execute\(|SELECT |INSERT |UPDATE |DELETE " <module>` matched no SQL, and the only match of that grep was the `start_db()` comment.
  - A static read of `test_suite_integrity`'s DB-building guard (an AST walk for `.DSN`/`.TENANT`/`.connect(` versus `start_db`) says my class carries none of those markers, so the guard would not flag it. It also cannot SEE the borrowed `start_db()`.
  - **That the guard passes is not established by a run.**
- **Not asked, done and disclosed:** I ran `evals/check_landing.py` before the push (§3.19), and I regenerated `ARCHITECTURE_MAP.md` (the brief allows it).

## 7 · Cost

- **Tokens.** This session's context counter read 14,958,399 left at my first turn and 14,630,610 left at the last reading before this report: **327,789 tokens consumed** by that counter. The report and the hand-back add a little more, and I did not measure that.
- **Tool calls:** about 91, counted by hand from this session's transcript. That is not a machine count.
- **Wall time:** from 2026-09-25T06:51:31Z (first command) to 2026-09-25T07:15:59Z (this report).
- **Test compute:** 13 module runs on container 4548:
  - the J-5 module 4 times green (the first run, the evidence tee, the brief's command, and the final run on the committed bytes);
  - 5 sabotage runs red;
  - 3 base modules once each;
  - plus the discovery and archmap drives, which run no tests.

## 8 · Open concerns

1. **The CLI's words for a rewritten head mislead, although its refusal is right.** A same-seq, different-hash head prints `RED [truncation]: the chain head is seq 44, not the pinned head seq 44 — a trailing card may have been deleted after export`. It calls the seq unequal to itself and blames a deletion. A stranger reads a rewrite as a truncation. This is an owed wording unit in `verifier/verify_libration_export.py` and its in-tree twin. I did not make it, because this unit makes no product change.
2. **The stranger cannot verify an earlier state of a card.** The CLI judges only checkpoints over the current root; older checkpoints are neither checked nor named. This bears on AC-9's design and on what "establishing what happened at T" can mean for a stranger. It is a finding for the as-of unit, not a defect I acted on.
3. **Borrowing couples this module to LivingLoop's helper names.** A rename there breaks this module when the class body runs at import. That is loud, a collection error, never silent. `test_suite_integrity`'s DB-building guard cannot see the borrowed `start_db()`. It does not flag the class either, because the class has none of its markers (§6).
4. **The reach behind the return is not re-derived by the stranger** (the docstring's WHAT THIS CANNOT DO). The bundle's `delivery.state_changed` payload keys are `delivery_id, from, to, detail, wire, channel` (`notify/send.py`'s `_seal` call), so this module leaves the lawfulness of the return to `correction_holds` and U11i's witness.
5. **The hedge stands.** All of this was run on this machine's `OpenSSL 3.6.3 9 Jun 2026` and `Python 3.14.3`. Doors 4506 and 4510 could not verify CI's OpenSSL 3.0.x, and CI pins Python 3.12. **A local green is not a CI green (§3.13).**
6. **I ran each unittest with `cd <worktree> &&`,** because the module runner's cwd must be the repo root, as the shard runner's `cwd=ROOT` is. Every git act used `git -C <abs path>`. No record act depended on the cwd.

## 9 · The cure for door 4549's B1 (appended 2026-09-25T07:54:26Z UTC, from `date -u` in the writing command)

**What was refused.** Door 4549 (`scratchpad/doors/m4-j5-verifier-establishes-DOOR-4549.md`, read whole) refused `f879b495` on B1:
- leg ③'s docstring said the stranger establishes "the humans' acts under their names";
- the assertion checked only two acts: `correction.issued` and `card.reopened`;
- the door's two forged approvals left the module green while the published CLI, rightly, said GREEN. d1 seals every approval as `system_job`/`worker.beat` (`notify/compose.py:876`). d2 binds the apology's approver to `ops-lead` (`notify/confession.py:1368`).

**§2 of this report carried the same overclaim.** Its leg-③ row listed the two acts correctly, but the module's docstring row that §2 summarises claimed more. The earlier sections stay as written; this section corrects them.

**The cure is the door's (a), as the hand ruled.** The bundle does carry each approval's actor: `compose.py`'s seal is `{"notice_id", "approval_id", "_actor": {"type": "human", "ref": approver_ref}}`, folded to `actor_type`/`actor_ref`. So no owed export row is needed. From the verified bundle alone, leg ③ now asserts:
- the correction's actor is `("human", "dean-rivera")`, the seat the story used;
- `{notice_id: (actor_type, actor_ref)}` over every `notice.approved` on the card EQUALS `{the notice: ("human", "dean-rivera"), the apology: the correction's own actor}`. So neither approval can be the machine, neither can be another seat, and there can be no missing or extra approval.

The docstring's ③ row now says exactly that. It adds that a forged approval the product sealed faithfully is GREEN in the CLI, so ③ is the reader that refuses it.

**Advisories taken (cheap and true):**
- **A2.** ① now also refuses at the ledger route: a cookieless GET gives 401 with "no witnessed session", and the body carries neither the card, the harmed resident nor `member_ref`. A signed-in seat asking the export for a fabricated card id not on this campus gets 404, with the id not echoed. Each has its own sabotage (s6, s7 below).
- **A3.** A substituted content blob (AC-12) is named among the legs not walked.
- **A5.** The new commit body names all of them: the four legs not walked, plus the blob.

**Advisories not taken, and why:**
- **A1.** The expiry fence is J-3.stale-approval's, witnessed by the living loop's expired-apology test, not a J-5 leg.
- **A4.** The CLI's wording is an owed product unit, already open concern 1.
- **A6.** Re-cutting onto current main is the hand's landing act.
- **A7.** The breaker row lives in this class's own fresh database (`setUpClass` → `start_db()`), so another module's failures cannot reach it. Borrowing `setUp`/`_close_the_circuit` would guard nothing. Not established by a shard run.
- **A8.** Hygiene only. I removed my own container again: `docker rm -f -v spine-intake-test-pg-4548` gave `rm-exit=0`, and then `grep -c pg-4548` over `docker ps -a` answered `0`.

**Red first, on the door's two plants, on the cured bytes.** The door's exact hunks were applied by my driver (`scratchpad/4548/sabotage.py`), the module was run, and the file was restored by `git checkout --`. The driver then asserted that the porcelain equals what it was before the plant.
- **d1** — `compose.py`: `"_actor": {"type": "human", "ref": approver_ref}})))` → `"_actor": {"type": "system_job", "ref": "worker.beat"}})))`. `unittest exit=1`, then `restored; porcelain: M packages/spine/tests/test_journey_5_verifier_establishes.py`. The failure, copied:
  ```
  File ".../test_journey_5_verifier_establishes.py", line 249, in test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE
      self.assertEqual(
  AssertionError: {'6aa[33 chars]': ('system_job', 'worker.beat'), 'b9d47223-b2[53 chars]at')} != {'6aa[33 chars]': ('human', 'dean-rivera'), 'b9d47223-b273-4e[43 chars]ra')}
  Ran 1 test in 29.462s
  FAILED (failures=1)
  ```
- **d2** — `confession.py`: `confession_snapshot_id=snapshot_id, approver_ref=actor_ref,` → `…approver_ref="ops-lead",`. `unittest exit=1`, then `restored; porcelain: M packages/spine/tests/test_journey_5_verifier_establishes.py`. The failure, copied:
  ```
  File ".../test_journey_5_verifier_establishes.py", line 249, in test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE
      self.assertEqual(
  AssertionError: {'22d[64 chars]d48e954-c1e7-4940-9947-985db23964e8': ('human', 'ops-lead')} != {'22d[64 chars]d48e954-c1e7-4940-9947-985db23964e8': ('human', 'dean-rivera')}
  Ran 1 test in 24.425s
  FAILED (failures=1)
  ```
- Line 249 is ③'s approvals assertion. It sits after `_skeptic`, so ② (the CLI's GREEN with the head pinned) held under both plants, exactly as the door measured.

**Every other sabotage, re-driven on the cured bytes.** Each was restored the same way, and every porcelain after restore was ` M packages/spine/tests/test_journey_5_verifier_establishes.py`, the uncommitted cure and nothing else.

| σ | hunk | exit | first failing line (copied) |
|---|---|---|---|
| s6 (A2) | `console_card_ledger` without `operator: WitnessedOperator = Depends(require_operator),` | 1 | line 196: `AssertionError: 200 != 401 : ledger: {"card_id":…` (①) |
| s7 (A2) | the export's miss `detail=_FLAT_MISS` → `detail=f"{_FLAT_MISS} ({card_id})"` | 1 | line 206: `AssertionError: '00000000-0000-4000-8000-00000000d0e5' unexpectedly found in '{"detail":"no sealed record is readable for that card …` (①) |
| s1 | the export route ungated | 1 | line 196: `AssertionError: 200 != 401 : export: {"events":…` (①) |
| s2 | `"from_correction": ids,` → `[]` | 1 | line 231: `AssertionError: Tuples differ: ([], 'resolved') != (['4fd56964-…'], 'resolved')` (③) |
| s3 | CLI canonical skipped | 1 | line 280: `AssertionError: 0 != 1 : GREEN: 1 anchored card(s); all 44 events covered …` (④a) |
| s4 | CLI head check skipped | 1 | line 303: `AssertionError: False is not true : RED [merkle]: card … — no checkpoint carries …` (④b) |
| s5 | CLI composed-path imprint equality skipped | 1 | line 331: `AssertionError: 0 != 1 : a PLANTED imprint anchored a digest no token signed: …` (④c) |

That makes **9 of 9 red, each at its own leg.** The count is d1, d2 and these seven rows, each `unittest exit=1` in my driver's own output. The docstring's red-first list names all nine. It was edited after these runs, and the green runs below are on the final bytes. The line numbers are those of the cured file with the list at its earlier length; the final docstring adds 6 lines above each.

**Green after, on the committed bytes.** The module's sha256 before the commit was `6c57fdbba443e961…`, the same as the committed blob. Every run was `cd <worktree> && SPINE_TEST_WORKER=4548 python3 -m unittest <module> > <file> 2>&1`, with the exit status read directly:
- `packages.spine.tests.test_journey_5_verifier_establishes` → `j5 exit=0`, `Ran 1 test in 25.368s`, `OK`
- `packages.spine.tests.test_full_loop_rehearsal` → `full-loop exit=0`, `Ran 1 test in 23.098s`, `OK`
- `packages.spine.tests.test_living_loop` → `living-loop exit=0`, `Ran 20 tests in 53.647s`, `OK`
- `packages.spine.tests.test_walk_join` → `walk-join exit=0`, `Ran 1 test in 23.867s`, `OK`

**Unchanged by the cure:**
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`. The map is unchanged, because it counts files, not lines.
- The stranger's process: `_skeptic` and `_stranger` are untouched.
- Product files: no product file differs from `9cda4210`. `git diff --numstat 9cda4210 HEAD` names only the module and the map.

**The commit, the checker and the push:**
- `git -C <worktree> commit -q -F <msg>` → `commit-exit=0`. `git status --porcelain` afterwards printed nothing (`porcelain-end` directly followed the command).
- `git -C <worktree> log --oneline 9cda4210..HEAD`:
  ```
  1119e872 test: journey 5's leg ③ asserts every approval's human from the bundle alone (door 4549 B1); the ledger's 401 and the export's flat 404 walked (A2)
  f879b495 test: essential journey 5 — the verifier establishing what happened, walked as one story and judged by the published CLI in its own process (M-4, rehearsal 5 of 5)
  ```
- `python3 evals/check_landing.py --base 9cda4210a37651d7d04307e6afe46e7abb8083de --head HEAD` was run as its own command, and the push was gated on it: `check-exit=0`, `trailers: ✓ 2 commit(s)`, `person-data: ✓ clean over 347 added line(s) in 2 file(s)`, `check_landing: ✓ all five checks clean`.
- `git -C <worktree> push origin claude/m4-j5-verifier-establishes-4548` → `push-exit=0`, remote line `   f879b495..1119e872  claude/m4-j5-verifier-establishes-4548 -> claude/m4-j5-verifier-establishes-4548`. That is a fast-forward, never a force-push.
- `git ls-remote --heads origin claude/m4-j5-verifier-establishes-4548` → `1119e872a25c22de20e0df7c1075a594f18ba738	refs/heads/claude/m4-j5-verifier-establishes-4548`.

**The branch sha pushed:** `1119e872a25c22de20e0df7c1075a594f18ba738` (two commits on `9cda4210`). `origin/main` is now `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`, and re-cutting onto it is the hand's act.

**Files at the new tip.** Numbers are from `git diff --numstat`; line counts from `git show HEAD:<f> | wc -l`; sha256 is the first 16 hex of `git show HEAD:<f> | shasum -a 256`.

| file | this commit | vs `9cda4210` | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|---|
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | +37 / −9 | +345 / −0 | 345 | `6c57fdbba443e961` |
| `ARCHITECTURE_MAP.md` | untouched | +2 / −1 | 1417 | `df04c90d45ef5a4f` (unchanged) |

The 347 added lines that check_landing counts are 345 + 2.

**Revert:**
- `git revert 1119e872a25c22de20e0df7c1075a594f18ba738` removes the cure alone, back to the refused module.
- `git revert 1119e872a25c22de20e0df7c1075a594f18ba738 f879b49590ce86a7d4f0101cb2ed24e46aa2cb83` removes the unit whole.

**Ledger (amends §4).** The proposed J-5 text stays true as written. The cure lets the hand add that ③ reads every approval's human from the bundle. No state move: J-5 stays AMBER under the OpenSSL hedge, and the as-of question is unbuilt. The `HEDGED` entry proposal stands.

**Cost of the cure.**
- **Tokens:** by this session's context counter, 14,616,104 left when the coordinator's message arrived and 14,583,105 at the last reading before this append, so **32,999 consumed**. The session total since my first turn is 14,958,399 − 14,583,105 = 375,294, counted the same way. This append and the hand-back are not counted.
- **Wall time:** from 2026-09-25T07:44:24Z (the clock read after the door's report) to 2026-09-25T07:54:26Z.
- **Test compute:** 13 module runs: 9 sabotage runs, 1 green run of the cured module, 3 base modules.
- **Tool calls:** about 16 more, counted by hand.

## 10 · The cure for door 4549's B2 (appended 2026-09-25T08:11:32Z UTC, from `date -u` in the writing command)

**What was refused.** Door 4549's re-check of `1119e872` (the dated RE-CHECK section of `scratchpad/doors/m4-j5-verifier-establishes-DOOR-4549.md`, read whole) found B1 cured and refused B2:
- leg ③ kept the approvals in a dict keyed by notice id, which holds only the LAST approval sealed for each notice;
- the door's plant e1, a second `notice.approved` by `ops-lead` on the same notice sealed BEFORE the real one (`notify/compose.py:871`), left the module green, while the bundle the stranger verified GREEN carried four approvals (by `ops-lead` at seq 18 and 40);
- the same forgery sealed AFTER the real one (e2) was caught, so the refusal depended on seal order.

**A9, the correction of §9.** §9 said that leg ③'s assertion leaves "no missing or extra approval". **That was false of `1119e872`.** The dict could not see an extra approval sealed before the real one on the same notice (e1). The sentence stays in §9 as written; this line corrects it. It is true of `65ed4135`, for the reason below.

**The cure is the door's.** Leg ③ now compares `sorted((notice_id, actor_type, actor_ref) for every notice.approved on the card in the bundle)` against exactly `sorted([(the notice, "human", "dean-rivera"), (the apology, *the correction's own actor)])`. Every approval is counted, so none can be extra and none missing, whatever the seal order, and none can be the machine or another seat. The docstring's ③ row now says "EXACTLY two approvals, one per notice". Its red-first list adds the door's e1 and e2.

**Red first: the door's two B2 hunks, exactly as its diffs, then B1's two again.** Each was applied by my driver, the module was run, and the file was restored by `git checkout --`. The driver then asserted that the porcelain equals what it was before the plant: ` M packages/spine/tests/test_journey_5_verifier_establishes.py`, the uncommitted cure and nothing else.

- **e1 — the forgery sealed BEFORE the real approval.** In `compose.py`, a `cur.execute("INSERT INTO spine.event_staging … 'notice.approved' …", (… "_actor": {"type": "human", "ref": "ops-lead"} …)); ` goes ahead of the real `cur.execute(`. Result `unittest exit=1`. The failure, copied:
  ```
  File ".../test_journey_5_verifier_establishes.py", line 257, in test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE
      self.assertEqual(
  AssertionError: Lists differ: [('67[59 chars]), ('67e9fa44-d39d-4ffb-b569-4224d65a2ff2', 'h[143 chars]ad')] != [('67[59 chars]), ('94b8d9fc-92fc-4c9f-86ab-7226c37ef8f1', 'h[17 chars]ra')]
  First differing element 1:
  ('67e9fa44-d39d-4ffb-b569-4224d65a2ff2', 'human', 'ops-lead')
  ('94b8d9fc-92fc-4c9f-86ab-7226c37ef8f1', 'human', 'dean-rivera')
  First list contains 2 additional elements.
  ```
- **e2 — the same forgery sealed AFTER the real approval.** The second INSERT goes after the real one's closing `})))`. Result `unittest exit=1`. The failure, copied:
  ```
  File ".../test_journey_5_verifier_establishes.py", line 257, in test_a_STRANGER_ESTABLISHES_WHAT_HAPPENED_and_REFUSES_every_REWRITE
      self.assertEqual(
  AssertionError: Lists differ: [('24[59 chars]), ('24db1ad5-bf3f-4319-9eb9-8ac304664fd7', 'h[143 chars]ad')] != [('24[59 chars]), ('7fad744a-2a71-4213-ae45-fa2311be81ec', 'h[17 chars]ra')]
  First differing element 1:
  ('24db1ad5-bf3f-4319-9eb9-8ac304664fd7', 'human', 'ops-lead')
  ('7fad744a-2a71-4213-ae45-fa2311be81ec', 'human', 'dean-rivera')
  First list contains 2 additional elements.
  ```
- **d1 (every approval sealed as the machine), re-driven against the list.** `unittest exit=1` at line 257: `AssertionError: Lists differ: [('75[33 chars]5', 'system_job', 'worker.beat'), ('e2aa4bc6-7[53 chars]at')] != [('75[33 chars]5', 'human', 'dean-rivera'), …]`
- **d2 (the apology's approver bound to ops-lead), re-driven against the list.** `unittest exit=1` at line 257: `AssertionError: Lists differ: [('05[42 chars]n', 'ops-lead'), …] != [('05[42 chars]n', 'dean-rivera'), …]`

That makes **4 of 4 red at leg ③**, each `unittest exit=1` in my driver's output. Line 257 sits after `_skeptic`, so the stranger's pinned CLI run held GREEN before each failure. The line number is that of the cure before the docstring's red-first list grew by 3 lines; in the committed file the assertion starts at line 260. I did not re-drive the other seven sabotages of §9 (s1–s7). Their assertions are untouched by this change, and their measured results in §9 stand for the lines they target.

**Green after, on the committed bytes.** The module's sha256 before the commit was `a0adb5305c2c322e…`, the same as the committed blob. `git status --porcelain` before the green runs showed only the module (every plant restored). Each run was its own command, `cd <worktree> && SPINE_TEST_WORKER=4548 python3 -m unittest <module> > <file> 2>&1`, with the exit status read directly:
- `packages.spine.tests.test_journey_5_verifier_establishes` → `j5 exit=0`, `Ran 1 test in 29.018s`, `OK`
- `packages.spine.tests.test_full_loop_rehearsal` → `full-loop exit=0`, `Ran 1 test in 28.224s`, `OK`
- `packages.spine.tests.test_living_loop` → `living-loop exit=0`, `Ran 20 tests in 53.134s`, `OK`
- `packages.spine.tests.test_walk_join` → `walk-join exit=0`, `Ran 1 test in 22.138s`, `OK`
- `python3 tools/archmap.py --check` → `archmap: ARCHITECTURE_MAP.md is byte-equal to regeneration`, `archmap-exit=0`. The map is unchanged.

**The commit, the checker and the push:**
- `git -C <worktree> commit -q -F <msg>` → `commit-exit=0`. `git status --porcelain` afterwards printed nothing (`porcelain-end` directly followed).
- `git -C <worktree> log --oneline 9cda4210..HEAD`:
  ```
  65ed4135 test: journey 5's leg ③ counts every approval on the card as a list, so an extra one by any seat, in any seal order, is refused (door 4549 B2)
  1119e872 test: journey 5's leg ③ asserts every approval's human from the bundle alone (door 4549 B1); the ledger's 401 and the export's flat 404 walked (A2)
  f879b495 test: essential journey 5 — the verifier establishing what happened, walked as one story and judged by the published CLI in its own process (M-4, rehearsal 5 of 5)
  ```
- `python3 evals/check_landing.py --base 9cda4210a37651d7d04307e6afe46e7abb8083de --head HEAD` was run as its own command, and the push was gated on it: `check-exit=0`, `3 commit(s)  2 path(s)`, `trailers: ✓ 3 commit(s)`, `person-data: ✓ clean over 353 added line(s) in 2 file(s)`, `check_landing: ✓ all five checks clean`.
- `git -C <worktree> push origin claude/m4-j5-verifier-establishes-4548` → `push-exit=0`, remote line `   1119e872..65ed4135  claude/m4-j5-verifier-establishes-4548 -> claude/m4-j5-verifier-establishes-4548`. That is a fast-forward, never a force-push.
- `git ls-remote --heads origin claude/m4-j5-verifier-establishes-4548` → `65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6	refs/heads/claude/m4-j5-verifier-establishes-4548`.
- Container: `docker rm -f -v spine-intake-test-pg-4548` gave `rm-exit=0`, and then `grep -c pg-4548` over `docker ps -a` answered `0`.

**The branch sha pushed:** `65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6`, three commits on `9cda4210`. `origin/main` is `8ca02dcf68a0a7fdb2d042ea5f2190495794faa2`, and re-cutting onto it is the hand's act.

**Files at the new tip.** Numbers are from `git diff --numstat`; line counts from `git show HEAD:<f> | wc -l`; sha256 is the first 16 hex of `git show HEAD:<f> | shasum -a 256`.

| file | this commit | vs `9cda4210` | lines at HEAD | sha256 (16 hex) |
|---|---|---|---|---|
| `packages/spine/tests/test_journey_5_verifier_establishes.py` | +14 / −8 | +351 / −0 | 351 | `a0adb5305c2c322e` |
| `ARCHITECTURE_MAP.md` | untouched | +2 / −1 | 1417 | `df04c90d45ef5a4f` (unchanged) |

The 353 added lines that check_landing counts are 351 + 2.

**Revert:**
- `git revert 65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6` removes the B2 cure alone.
- `git revert 65ed41353fd6dad8db67f954bb8f4b7e2ff18ca6 1119e872a25c22de20e0df7c1075a594f18ba738 f879b49590ce86a7d4f0101cb2ed24e46aa2cb83` removes the unit whole.

**Still not established (carried):**
- the module inside its shard's shared process (A7);
- CI's Python 3.12 and OpenSSL 3.0.x (the hedge stands);
- a real second card's notice as the target of a forged approval: the door's e3 approximated it, and this campus holds one card.

**Cost of this cure.**
- **Tokens:** by this session's context counter, 14,576,026 left after my previous hand-back and 14,555,625 at the last reading before this append, so **20,401 consumed**. The session total since my first turn is 14,958,399 − 14,555,625 = 402,774. This append and the hand-back are not counted.
- **Wall time:** from 2026-09-25T08:04:57Z (the clock read with the door's section) to 2026-09-25T08:11:32Z.
- **Test compute:** 8 module runs: 4 plants, 1 green of this module, 3 base modules.
- **Tool calls:** about 14 more, counted by hand.
