# FD1 actual web witness/capture verdict

**READY FOR BOUNDED INITIAL RUN — instrument-source scope only.**

I independently reviewed F’s frozen witness and capture package. I authored none of these candidate files. This was T0/off-cliff, read-only work; requested GPT-6.1 Sol High, with no serving telemetry claim.

No runtime, product import, test, browser, database, provider action, write or Git mutation occurred in this review. Root must accept the actual bytes and separately dispatch execution.

## Frozen evidence

Candidate E is `/Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform`, branch `codex/fd1-front-door-20261002`, at unchanged HEAD:

```text
f05c1bc6be77437b03643cf3e9b7aac83a8eb36b
```

| Frozen artifact | Bytes | SHA256 |
|---|---:|---|
| SOURCE-MANIFEST-r3.json | 16,148 | `0f7d5dee3c7771953c7f1e6ced2d377b9b91157e14be9a6f5c10d3294744a858` |
| SOURCE-DIFF-r3.patch | 41,640 | `b33b3d27618ff3052de09efc11beb1b5adf0a52332eb38cb1837ebd952f5e20b` |
| capture.py | 5,083 | `e410abec72db6ee9d35f062b668bfc96548168a0e989473c3f53ef628eafc1e7` |

These are under [the frozen evidence directory](</Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/exchange/fd1-web-witness-2026-10-02/SOURCE-MANIFEST-r3.json>).

All 27 declared input sizes and hashes match actual bytes. The dependency link is a symlink whose literal and resolved targets both match the declared W cache. Candidate and cache package/lock identities agree. This establishes the named inputs, without attesting the entire dependency tree.

I replayed every section of the seven-file source patch **in memory** against the fixed HEAD. Each reproduced the exact candidate bytes. The tracked diff changes only the allotted a11y block, three configuration lines and one local ignore entry. Surrounding incumbent tests survive; named product inputs remain unchanged.

## Two findings cured

### 1. Render failure does not establish router match error status

The earlier PE assertion required `match.status === 'error'` after a component render throw. Actual installed TanStack code keeps this render failure in the React boundary’s state:

- `Match.js:69–108`: 12,912 bytes, SHA256 `92bc5714719a993935906f012f4316111edefc33a4304243cf54d59916d0ee6b`.
- `CatchBoundary.js:5–49`: 2,517 bytes, SHA256 `0ddd25281c2adec70506b1155169d14ff76c5727732dcdb3f577530fba2557fa`.

Those bodies invoke the error callback and render the actual error component without changing router match status.

The frozen [production-error witness](</Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/web/src/FrontDoor.production-error.test.tsx:20>) now retains the real render throw, observed Stranded heading, captured controlled error and native-click/no-navigation assertions. Lines 29–43 no longer require the unsupported status assumption.

Root’s PR284 separately refines the future product contract: an actual Stranded fallback marker must prevent interception. That remains an implementation obligation.

### 2. Native exclusions now have discriminating preconditions

The earlier modifier/target/download controls ran after an unconfirmed attempt, when ordinary clicks already had to remain native.

The frozen [production-mount witness](</Users/deepankerseth/.codex/worktrees/ed40/Libration AI Platform/web/src/FrontDoor.production-mount.test.tsx:102>) now runs those controls from confirmed idle `/` readiness, before pending/rejected attempts. It observes the product’s decision before suppressing jsdom navigation, uses a delegating router spy, and requires zero navigation calls and an unchanged native href. The preprevented-click control remains at lines 59–66.

Both findings are closed on the reviewed r3 bytes.

## Mechanism and coverage

The source supports the finite contract:

- Actual raw HTML is installed before intentional `main` import. Missing static protection is collected as behavioral failure without fabricating a banner.
- Each production file imports actual `main` once in its separate process. The createRoot observer delegates to the real function and retains the real root for cleanup.
- Successful help navigation uses the actual router and requires committed location, resolved location, successful help match and the actual marked help main.
- Promise-only completion, supersession, pending retry, rejection and retired callbacks have separate assertions. Negative interceptions supply no successful help page.
- Component cases cover explicit-true elevation, late-false protection, repeated completion focus, focused guidance retention, initial uncertainty and departed-response/client-abort behavior.
- StrictMode posture initiations have distinct response slots. The active-true/retired-false control explicitly observes retired aborts.
- Deflection cases require one deliberate submission and seal cardinality of one for a report, zero for a queued null report ID.
- Fetch requests are recorded before matching. Unexpected requests remain in a permanent failure ledger even when product code catches their rejection. Cleanup settles controlled requests and restores spies.
- Production error logging distinguishes the controlled error from unclassified console errors. Roots, observers, router options and installed document state have explicit cleanup.

The reviewed inventory is **34 selected tests**: 1 production mount, 1 production error, 31 component cases and 1 incumbent replacement.

## Literal bounded selections

| Capture selection | Selected file | Tests | Child deadline |
|---|---|---:|---:|
| `production-mount` | `src/FrontDoor.production-mount.test.tsx` | 1 | 90 s |
| `production-error` | `src/FrontDoor.production-error.test.tsx` | 1 | 90 s |
| `components` | `src/FrontDoor.test.tsx` | 31 | 180 s |
| `incumbent-replacement` | `src/a11y.test.tsx` | 1 | 90 s |

The incumbent selection additionally requires the exact test-name pattern:

```text
FD-I: not-found and standalone root-error each retain one standing banner
```

The frozen arguments use fixed Node, ordinary Vitest `run`, native configuration, verbose and JSON reporters, forks and `maxWorkers=1`. No broad suite is selected.

Capture supplies only `CI`, `NODE_ENV`, `NO_COLOR` and candidate-owned `TMPDIR`; stdin is closed, with no PTY. Outputs are exclusive. It checks frozen inputs and the cache link before launch, records invocation/raw logs/exit/timing, compares actual executed titles and module identity, and distinguishes inventory/setup/timeout failure from ordinary nonzero test results. Timeout cleanup targets its own child process group.

Root reports PS-98–101 registered the unchanged proposed limits: 2,000 ms waits, 15 s/10 s production cases, 90/90/180/90 s process deadlines and one sequential child. Registration grants no runtime authority.

## Limits and handoff

**F’s separate whole maker prose handback is still awaiting preservation.** Following root’s instruction, this verdict rests on the supplied frozen source, manifest and diff. Root will preserve/read that handback and reconcile any additional limitation before dispatch.

No initial red has been observed. Collection, configuration and fixture failures must not count as intended behavioral red. The initial run must establish the actual inventory and permit independent result classification.

Browser navigation, layout, served deep links, keyboard/AT behavior, separate telephone-focused startups, full FD1 web/queue duties, design/instrument ceremonies, maps, binding, integration, CI/clone gates and landing remain owed. All existing held boundaries survive. Cost remains paused.

---

## Separate MB1 actual-byte confirmation

**The MB1 checkpoint matches the independently reviewed composition; no scope creep found.**

I checked committed bytes at:

```text
ed1a78abb92bc3299539648a7369d1f5227869e2
```

Its parent is exactly `c9d9b1cc26536a7b36501d8d67e0cf443e8c2131`. M’s working tree is clean. Exactly the three allotted source/test paths and two evidence files changed.

| Committed source/test | Bytes | SHA256 |
|---|---:|---|
| receipt_door.py | 14,279 | `6289ae207c958d5970afb0b5089c2d5ab5221c610cace09a5df35b01ea607747` |
| test_journey_1_member_reports.py | 54,066 | `d7fee6f1287b7f35099d4587810821da53035a49f93a6f90fe7969f3efa5fe83` |
| test_member_door.py | 33,420 | `674e49cb9a0845fd1dd16368b6be9b28548a7c0ec99ea45e32cfe71b59208526` |

All three match my authenticated expected bytes. I read the committed evidence files:

- `MANIFEST.md`: 2,119 bytes, SHA256 `e34ae2edddf98edfae4b885f24ddd06cf22a295a5290ab8741aa04c17a144389`.
- `STATIC.json`: 1,662 bytes, SHA256 `af290d37a7465df2412422d625356ee2fce7c09decc978071fd6873483fd08c3`.

Their identities, static-check claims and retained limits agree with the approved composition. This confirms preparation only. Fresh executable controls, signature, bypass NO, lawful rebinding and remaining unit/landing evidence are still owed.

**STOP for root preservation and separate runtime dispatch.**