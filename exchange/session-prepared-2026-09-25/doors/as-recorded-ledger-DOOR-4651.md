*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# PR52 ordinary independent door — checker4651

Codex, GPT-6 Astra high; 2026-09-28. **SAFE within the bounded stored-timestamp ledger specification**, at exact `7ef5c855734d926c152624986eb66adfa2ca677c` against base `0ae8471493caf1601b450aa4cb9a6fc67549a374`. No actionable P0/P1/P2 finding. This is an independent ordinary source/runtime review: I did not build PR52, made no source changes, and spawned no agents. T2, cliff-adjacent evidence/truth read; no capability grant or admission. Parent's distinct bypass and any combined-source oracle are separate, not measurements claimed here.

## Identity and boundaries

W2 `~/.codex/worktrees/platform-landing/Libration AI Platform` is now on additive branch `codex/as-recorded-ledger-door-4651`, exact7ef, clean. Prior `codex/stranger-explain-verdict-cure-4651` remains at `77475881def7f3594806c7e94623d0ab50b100c8`; no prior refs or reports were rewritten. This signature does not review my own PR51, does not transfer to a combination, and does not authorize a merge or external action. The source commit identifies Codex authorship and declares an unattended PR52/ruling100 landing basis with independent reviews pending.

Pin readback retained in `source-pins.txt`: CARD_SHA256 `e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a`; Vision SHA256 `512407f882187748aefa54ac0fb413b154f8800224cfa559200f72bf0179fd21`. Laws acknowledged. No sealed/vault/held lane/dossier/answers access or edits, real person data, network/install, external Git, full oracle, TSA ceremony, or six-story reproduction was performed. The selected incumbent console-ledger test includes its existing local export/verify_export roundtrip; that authorized ordinary regression test is not an actual stranger verifier replay.

## Independent source judgment

I read the complete product/new-witness diff before the maker reasoning, the incumbent helper and chain walker, the route/auth connection/tenant machinery and event schema, then the complete maker report, manifest and load-bearing companion records. I also read the complete derived-map diff. Scope is exactly four paths,329 additions/4 removals: ledger82+/0-, console API31+/1-, new witness208+/0-, map8+/3-. No schema, event writer, public export, verifier, graph/membership, UI or incumbent-test change occurs.

`read_ledger_as_recorded` performs the session guard before the event query and carries an explicit tenant predicate. This matters because the console connection is postgres and RLS does not constrain that role. Malformed UUID/cutoff inputs can fail validation before the guard, but no event read occurs on those branches; the guarded valid-input path is tested under both postgres and spine_app with unset/wrong/matching context. The route uses the unchanged `require_operator` dependency, whose only identity input is the signed session cookie; `_conn` sets the configured tenant once. No query/body actor can replace that identity. Actor references remain deliberately visible to the authenticated operator, as on the incumbent ledger; payload values remain absent. This is not a claim that actor refs or payload key names are anonymous.

The aware cutoff is normalized to UTC. One event SELECT includes `statement_timestamp()` and fetches the entire tenant chain ordered by seq. The same fetched rows supply card presence, inclusive `recorded_at <= cutoff` selection, `_walk` and the returned observation clock. There is a separate session-context guard query; “one snapshot” means one event snapshot, not one total SQL statement. No MAX(seq), prefix truncation or current-card/graph/membership read supplies historical semantics. Both returned clocks use the same statement timestamp. The query has no pagination or bounded-work guarantee: it walks the whole tenant chain in memory, honestly disclosed.

The chain result checks canonical reconstruction and hash linkage over the current fetched tenant chain, including other cards and entries outside the cutoff; it is explicitly not a historical prefix proof. Merkle, timestamp and coverage are named unchecked. The schema's recorded_at default is transaction-start `now()`, and recorded_at is outside the reconstructed canonical envelope/export binding. The response names its stored sealed-event basis and all five exclusions: commit-time visibility; pending/unsealed facts; graph/membership history; past/current card state; externally authenticated event time. Empty selection says “no matching sealed entries”; it does not establish no historical knowledge. Current presence is intentionally required: missing, foreign and never-sealed cards flatten to404, whereas a currently sealed card with no selected entries returns an explicitly limited empty200.

These are useful bounded semantics and accurately named. They do not silently solve bitemporal history or AC9. I found no unsupported promise that would change this bounded verdict.

## Conservation and static verification

My independent object/diff and source checks are retained in `source-audit.json`, `frozen.diff`, `frozen-numstat.txt` and static logs. The entire incumbent ledger file is an exact byte prefix. All67 pre-existing top-level API functions/classes retain both AST and source bytes including decorators. All163 existing tracked files recursively beneath packages/spine/tests are unchanged; this recursive count differs from the architecture map's direct-directory Python count. The Git diff names only the four declared paths, so all other tracked file objects are unchanged, including permissions, schema, writers, export/verifier and old tests. The changed source hashes match the maker's frozen hashes.

Independent `evals/check_landing.py --base 0ae8471493caf1601b450aa4cb9a6fc67549a374 --head 7ef5c855734d926c152624986eb66adfa2ca677c` exits0: all five checks clean. `tools/archmap.py --check` exits0 and confirms byte-equal regeneration. `git diff --check` exits0. This does not substitute these static checks for a full oracle.

An optional read initially guessed the nonexistent path packages/spine/spine/console_api.py and Git refused it. The four-path inventory identified the actual packages/spine/api/console_api.py, which was then inspected. No conclusion was drawn from the absent path and no source changed.

## Own exact-source ordinary measurement

Normal `python3 -m unittest -v` ran the six modules named in `ordinary-result.json`, at clean exact7ef throughout. Environment: SPINE_TEST_WORKER=4651; SPINE_WORKER absent; PYTHONDONTWRITEBYTECODE=1; DOCKER_HOST and DOCKER_CONTEXT absent. Existing local Docker endpoint/image only. No dependencies installed. Full argv, cwd, PID, times, results and initial/final state are preserved, not reconstructed from this prose.

**57 tests in90.821s, OK, child exit0**. Module split: new ledger4; incumbent console ledger9; console route guard9; whole tenancy guard11; suite integrity6; session18. Observer elapsed93.817399292s includes initial checks and process observation; it is not the unittest duration. There were no skips/expected failures in the normal result. Existing Starlette/httpx deprecation warning is retained; no package change was attempted.

The live new-route responses independently observed absent/forged-cookie401; unknown/foreign/unsealed/malformed-card flat404; invalid/naive/date-only/empty/missing cutoff422 with a fixed message that does not echo input. The valid offset cutoff normalized to the same UTC time and selected the same entries. The independent timestamp fixture's selected seqs were3,5,6 with seq4 excluded although earlier in sequence, and two equal-cutoff entries included. Later cutoff added seq4 in sequence order. Payload values were withheld, the empty result was accurately labelled, current full-chain count was7, and the old route comparison passed after excluding its observation clock.

Direct tenant-boundary assertions passed for owner and app role. The real transaction witness read at cutoff `2026-09-28T08:26:16.905471+00:00` before and after committing an event with stored recorded_at `2026-09-28T08:26:16.902913+00:00`. Before returned seq[8]; after returned[8,9] at the same cutoff. Both carried the commit-time-visibility exclusion. This positively demonstrates the limitation instead of implying timestamp is commit time. The live tests exercise real PostgreSQL/API/auth with fictional data; direct event fixture construction is a sealed-read witness, not proof that the full ratification/history writer lifecycle is complete.

Single-event-snapshot consistency is supported by the concrete query/dataflow and the matching returned clocks; I did not inject a concurrent mutation between subreads, and do not claim such an experiment. The source has no separate event subreads to race. Parent's semantic bypass is separately owned and not relied upon as my own result.

## Maker evidence, distinguished

Read the whole `makers/as-recorded-ledger-MAKER-4650.md` and independently verified every one of the25 manifest entries by actual bytes and SHA256 (`maker-manifest-verified.json`). The maker's red log really contains two404 failures,2tests/15.622s; the commit-straddle red stopped at the precommit response and does not establish a postcommit red. The auth-cookie name correction preceded that auth test's first run. The57-test candidate green preceded the final new-fixture supersedes_seq strengthening; the final four-test module then passed16.256s. Maker result JSONs correctly show base0ae plus a dirty candidate worktree at execution, followed by frozen7ef; they are not commit-time test runs on7ef. My57-test run closes that exact-final-source ordinary-check gap. Maker six-container/six-volume closure records belong to maker4650; I have not counted them as my own resources or re-inspected that released lease.

## Owned resource closure and release

I checked exact assigned-name absence and successfully bound127.0.0.1:10152 before the run, confirmed the already-local image, and continuously inspected only spine-intake-test-pg-4651. `resource-journal.jsonl` retains every targeted inspection result and acquisition; `owned.json` records actual IDs, Created and anonymous volumes. The four observed lifetimes were:

| Container ID | Created | Anonymous volume |
|---|---|---|
| `e89bbf415877cce89412f074067f32e9de81254f3f7c24c597a31e5128da7530` | `2026-09-28T08:26:01.648878125Z` | `1b9d6a082f98e2de695a12d96bc0137190d79a5599f4c9483f56626e804a36b7` |
| `68ab132358c4867d4967b41240342ee669cb8188c1e12e8ea4c52b4503c7c2ff` | `2026-09-28T08:26:17.165704008Z` | `94fe111c0d83a114127739a0130f070e48d97631e9b0c90a05d94cac0c3ee3c0` |
| `c258ae05333b17435736709fba0004ef02516dd85b3a6cf8df1e7e97fb894379` | `2026-09-28T08:26:32.933236293Z` | `71471e94400c9c0d75aec4b544f9f6be2e8356a006282b986217b2dc608cbda4` |
| `1d1b8a2ecfe11a695cb3ef27fc4a7ab2a2363b39310cff76dc28388dfbd77bf8` | `2026-09-28T08:27:16.885680549Z` | `a5bff4580febc749e0a25a57caba4bb381d3e3b2807057fec724eefea2b8acf2` |

Each of the four exact container IDs and four exact volume IDs was positively absent after the ordinary child exited: eight closure checks with full raw command/error evidence. Final assigned name absent, final port10152 bind-free, source exact7ef and clean at `2026-09-28T08:27:32.944923+00:00`. Fixture teardown removed them; the observer did not need additional rm. This is scoped observation/closure of the four acquired fixture lifetimes, not universal descendant or host-loss proof. **Worker4651/10152 lease is released.** Root was notified immediately; no further DB activity or background work remains.

## Remaining limits and evidence location

Full AC9 remains owed:5024;1000 histories of20+events with5queries;8x4;24;23P01/adjacent PERIOD-FK. No historical state, graph/membership, externally authenticated event time, commit-time visibility, pending-fact completeness or performance floor is granted. Ordinary SAFE applies solely to the bounded source and specification above. Root bypass, any combined-source checks, admission and landing remain outside this signature. My prior PR51 is still for another checker.

Companions are under `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad/doors/as-recorded-ledger-DOOR-4651-artifacts`. Its manifest has 18 entries and SHA256 `dfce1c9d09c31c96799cd81bdc1d6cb53f8fc46b1a5115920265a73dadaa956f`; it binds full test output, result, observer source, raw resource journal, ownership list, source audit/diff, static outputs, pin/final-state readbacks and verified maker manifest. Raw machine-operational paths here preserve original evidence identity; any later redacted campaign copy must be labelled separately rather than silently treated as these raw bytes.

Explicit stop: bounded review complete, source untouched/clean, DB lease released, awaiting parent assignment. No background work.
