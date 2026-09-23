# Independent preflight readiness review

2026-09-19. Reviewer: `/root/runtime_preflight_review`; maker-independent.
T0/off-cliff, exchange-only preparation. This reviewer authored neither the
launcher nor the runtime manifest and changed only this report. No dependency
import, launcher execution, installation, network request, application or
database action was performed by this review.

**READY for one execution of the exact bounded local dependency preflight
below.** No material readiness finding remains. This is not a landing approval
or a claim that the dependencies have already passed their runtime check.

## Exact basis and observations

| Artifact | SHA256 |
| --- | --- |
| `preflight.py` | `f7253636627d0cae444137f83d94ccdfead7955494b50b471ccaed50a97d1d54` |
| `RUNTIME.json` | `76a5cac3cd3f2fefd6f752bb698d4a4570a2048d11ff96818390149c7953784e` |
| Selected venv Python executable | `30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e` |

Read the whole original launcher and README, parsed the complete manifest, and
independently hashed its 127 installed files/configuration entries, three wheel
archives and interpreter: zero mismatches. All declared native bundle edges
name bound files. Read the selected `pyvenv.cfg`: Python 3.12.14, with system
site packages disabled. The final launcher passes static AST parsing. This
review used only stdlib reads, parsing and hashing under `-I -S -B`.

At review time `run01/` and `parent-pycache-absent` were absent. Execution must
retain these fresh paths and supply the two external hashes above, the selected
venv interpreter, `-I -S -B`, and the exact parent pycache prefix checked in the
source. A pre-existing output must not be overwritten or quietly reused.

## Why the instrument is suitable

- Parent and child verify the selected manifest, interpreter and all bound
  package/archive bytes. The child executes the verified launcher snapshot from
  stdin, with a separate bootstrap hash check. It does not import repository
  code or inherit the project directory as an import location.
- The child receives an explicit minimal environment with `PSYCOPG_IMPL=binary`.
  Its search path is limited to the selected stdlib, its native extensions and
  the fresh site directory. Non-stdlib file origins must be manifest-bound.
  Startup site handling is disabled, fresh cache prefixes are checked, cached
  bytecode origins are rejected, and verified source snapshots are compiled
  directly. There is no fallback to an old package cache or another psycopg
  implementation.
- Versions are checked using the actual imported psycopg/binary implementation
  and bound distribution metadata. The actual native libpq version is read.
  Dyld enumeration requires the selected bundled libpq to be loaded, rejects
  any different libpq image, and checks loaded images within the selected
  package directory against the manifest.
- The Python audit hook rejects the named network, subprocess and extra ctypes
  loading actions. No database connection is attempted. This hook is not a
  native-code sandbox; the review does not claim one.
- The parent owns its sole child through `subprocess.run(timeout=30)`. Normal
  completion records its return code and reaping; timeout kills and reaps that
  child before recording failure. Output is redirected to owned files rather
  than a pipe that an unrelated descendant could keep open. SIGINT/SIGTERM
  handling records interruption without abandoning the bounded child.
- Success requires child exit zero, the child success record, no timeout,
  interruption, input drift or created cache directory, and readable evidence
  files. The child checks imported/observed runtime files and all manifest inputs
  again after import. Failed import, missing evidence and ordinary exceptions
  cannot become a dependency success.

## Finding and correction

The initially reviewed launcher was SHA256
`2aa4277023e4fa0d797e81eba948c960ae51a4fd03da6614cd61bf75a01d0810`.
Its recording-only signal handler could run between evaluation of the final
interruption condition and assignment of `passed`, or during evidence
serialization. That could create inconsistent interruption and verdict fields.
This was an evidence-finalization defect, not an authority problem or an
unbounded-child defect.

Root added five lines immediately before final verdict calculation. They block
SIGINT/SIGTERM and record `finalization_signal_cutoff=true`, after the child
lifecycle and drift/output/cache observations are complete. Already handled
interruptions remain recorded and prevent success. Signals arriving during
final serialization remain blocked through process exit. The guarantee is
therefore explicitly bounded at this completion cutoff; it does not claim to
record signals received after it. I read those exact lines and mechanically
confirmed that removing only this five-line delta recovers the full original
launcher hash. The correction is sufficient; simulated interruption testing is
not required for this narrow dependency check.

## Limits and required outcome inspection

This review establishes readiness, not an import result. Root must inspect the
actual process exit and both parent/child records, their errors and drift
fields, selected origins, interruption/cutoff fields and evidence hashes before
claiming this preflight passed. Unexpected termination or missing records leave
the check unestablished.

The trusted Python/macOS base is not a hermetic whole-host attestation. Static
bundle edges and runtime image observations do not prove native code safe or
independently authenticate the package publisher. The 30-second limit is the
child communication/wait timeout; it is not a claim that every OS launch or
filesystem operation has a hard real-time deadline. This review does not
establish database connectivity, SQL behavior, source-fence or dispatch tests,
whole-worker operation, provider qualification, platform completion or any
authority to advance the parked campaign packages.
