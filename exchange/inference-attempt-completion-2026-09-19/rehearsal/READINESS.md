# Independent finite-launcher readiness — completion

Reviewer: `/root/qualification_store_source_review`, 2026-09-19. T0/off-cliff
instrument review. I made none of the selected completion implementation,
transport companion, tests or launcher. I authored only this readiness report
for this task. No target module, test, SQL, database, provider or launcher was
imported or executed. No Git, private-data or parked-package operation occurred.

**SAFE for the bounded enabled-successor preparation described below.** No
concrete source blocker was found in the finite launcher or the narrow companion
interface recheck. This is not a passed run, a whole-pipeline review, a universal
native-code sandbox claim, or permission to land.

## Exact reviewed inputs

| Input | SHA-256 |
| --- | --- |
| `rehearsal/run.py` (14,017 bytes) | `c2c193357a6a15119b2023b42bc6f607757ce165858cdeab95cb458c793cb4cc` |
| `rehearsal/SELECTION.json` (10,053 bytes) | `ce6c30777871ad6c630b98331d4cee691ad91d9a24b140663e5822ab80681245` |
| `PREPARATION.json` (6,861 bytes) | `54ad71e9e19d0791066729272640339d4302676803d0cf98865e8e12413abc59` |
| Completion source | `ffca55065be38efaa98ea386b7d7606a0695a096037c68398df4420a4a04bbe2` |
| Completion test source | `b3981178dceb39a063ecf5590fc4da632cc1215b90aaba041a90e32f7815b83c` |
| Selected companion `candidate02/client.py` | `0bda2c0139095d3326aaffbdcab7e5f450d0318c24c5f124971822dc4835f971` |
| Prior completion source review | `8a319bd0d632cbfe99174cdc15c65e7b1b0d6c8e9d141832aed10ce96dabdb1f` |

I read the launcher, selection, preparation and all thirteen test bodies, the
actual reused parent span, the complete reused runtime helper section through
its import/audit/native-image mechanisms, and the completion source review.
I inspected the companion observation/error interface and actual completion
consumer. The companion's full socket/watchdog behavior belongs to its separate
source review and is not certified here.

A standard-library-only reader ran under the selected Python with `-I -S -B`.
It parsed source with `ast.parse` without compiling or executing target code.
It verified every length/digest in the 54 reference occurrences (36 distinct
paths) in selection plus preparation. The module dictionaries are identical:
**seventeen whole modules, four actual empty package initializers, thirteen
exact test IDs, zero SQL inputs**. The AST-derived test identity list matches
both manifests. These counts do not include runtime-library files or imply that
every function in a selected module executes.

## Process and import boundary

Only `parent` is extracted from the already reviewed source
`exchange/oidc-expiry-validation-2026-09-19/baseline-rehearsal-v2/run.py`, whole-file
hash `ff8df6eb381e69325b66a97ff777139d251a167ebc56fb968179119980d8d138`.
The exact 231–306 span has hash
`bd0b9a1d3ee78a759d8005b244d7232d632ea66e13042c412672cf4796af5fd6`.
The only adaptation is its directory expression becoming `HERE`. Independently
recomputed using the selected Python 3.12 AST representation, the adapted AST
hash is `8477975205111e476a9963443e0c42a463c5fa49c90668ede62e0357de1af50a`.

The parent launches exactly its selected interpreter, passes the bound source
through stdin with an independent child hash assertion, uses a newly created
`run01` directory, `-I -S -B`, an explicit absent cache prefix, and an environment
containing only PATH. `subprocess.run(timeout=30)` bounds the child and kills and
reaps it on timeout. Signal/return-code/output presence/hash, input drift and
actual observed runtime drift all contribute to the parent's verdict. This
parent process launch is intentional; target-origin process launch is forbidden.

`helpers()` loads the **whole** qualified preflight-v5 source under a non-main
name, hash `82a8d306769d4f47f44a381a6c31096b1910e2daac12a1e4374dd5db8a4355ec`.
It does not reuse the earlier stdlib-only/native-image adaptation. The runtime
manifest is `9b9aca92d762c05e6369c65dd216ddf651d332a959f81ff6dffe011a87e60946`;
the actual selected interpreter file is
`30b2a6bf9706029b609327ca5db722cd458239df96efc87e1f8e37beed49db2e`.

The helper validates the runtime/version selection, installed files/wheels,
host product/kernel and native dependencies. It installs a sole import finder,
selects each target as a whole source module, rejects bytecode caches and
unselected file origins, removes ambient path/site startup, and disables
Pydantic plugin discovery before target model construction. Actual Psycopg is
loaded before native-image observation; actual Pydantic core must be present
after tests. Origin, startup-module, runtime-file, bound-input and native-image
checks are repeated after the test body. No target function or return value is
replaced by this launcher.

## No-I/O checks and their limits

Before target import, the audit hook rejects network/DNS/process actions and
all socket creation, including AF_UNIX sockets that the reused helper otherwise
permits. A profiling hook checks the actual selected synchronous/asynchronous
Psycopg `connect` code objects and the named PGconn C-call entry points
`connect`, `connect_start` and `ping`. It is installed for the current thread and
new threads before importing the target test module. Any observed forbidden
driver call is recorded and makes the verdict fail. The current and future-thread
hooks must remain installed through test completion; their prior values must
have been empty and are restored during finalization.

This is defense in depth around the inspected trusted source, **not** a claim
that Python profiling catches every possible native-code egress. In particular,
a profiling exception can disable that thread's profiling callback; final hook
checks detect that condition but do not turn profiling into an OS sandbox. I
did not dynamically prove every native dispatch variant. The selected tests
call only the in-memory completion functions and bounded fictional call
closures; they contain no database, socket or subprocess call. The selected
target import-time definitions do not open a database. No broader hostile-code
or arbitrary-ctypes claim should be derived from this rehearsal.

Each test-owned thread has an explicit release/join path. Final evidence refuses
any new live thread. If an unexpected thread prevents process exit, the parent
timeout still kills/reaps its child. Thirteen exact IDs must start and finish;
skips, expected failures, unexpected successes, extra or missing methods and
test failures cannot pass.

## Companion compatibility and remaining prerequisite

The prior source review remains historically bound to companion candidate01.
This report supplies only its narrow interface recheck against the candidate02
hash above. `ObservationFacts` adds a final defaulted
`cleanup_error_code: str | None = None`, restricted to the fixed cleanup code.
Existing named fixture construction remains valid. All three nested observation
types remain frozen/slotted with exact nested types and closed values;
`WireObservation`, `CallResult`, closed ERROR_CODES and exception observation
attributes consumed by the completion code remain compatible. `_run_step`
retains the whole frozen observation, so the additional field is not dropped
from its stored observation merely because legacy projections do not use it.
This does not establish a durable cleanup/safety consumer or transport behavior.

The reviewed selection deliberately has `execution_enabled=false` and only the
old completion review. `main` refuses it. An enabled successor may preserve this
runner and preparation, set the enable flag, and bind exactly three complete
reports: the old completion source review, the final companion source review
for the selected candidate02, and this readiness report. The final companion
review remains a required independent prerequisite. The enabling delta and all
result hashes must be recorded rather than rewriting this historical selection.

Actual `_run_pass`, persistence, queue/refusal cause union, late-observation
consumer, durable attempt/health authority, production qualification and all
landing/activation gates remain outside these thirteen tests. No tests ran in
this review. Explicit stop: return this report to the root for the remaining
companion review and bounded enabled-successor decision.

## Successor binding — candidate03 and launcher v2

The root preserved the reviewed sources and prepared these successors:

| Successor | SHA-256 |
| --- | --- |
| `rehearsal/run-v2.py` | `39ee1daa2bd738540915cc1cb36f0e9d79445e755ad9d9d1d1e54694c07425fa` |
| `rehearsal/SELECTION-v2.json` | `723e12ed29666f6a0b2865187867d152e33252ef2729fcf3c0b22ba190c1a4d3` |
| `PREPARATION-v2.json` | `8cff21f417f8df18abe9ad1467c39fa09c8a295e303c662f460042ae4458b97c` |
| Companion `candidate03/client.py` | `6463f266dc39d550b5fbd4357166220298ee7219b2dcf0f85e827e08293ca657` |

I independently verified the new references and the exact deltas using the
same standard-library-only static instrument. The runner changes only its
selection filename. Selection/preparation replace the client source and bind
the successor transport preparation. Their seventeen modules, four empty
initializers, thirteen tests and no-SQL boundary remain unchanged; all 54
reference occurrences (36 distinct paths) match their bytes/digests.

The actual candidate02→03 client diff matches `candidate03/client-clock-cure.patch`
exactly. It changes only watchdog clock sampling: an under-lock `now` is passed
to expiry and reused for progress/wait arithmetic. The observation/error/
CallResult interface inspected above is unchanged, so the completion interface
recheck also applies to candidate03. Transport correctness and that cure's
regression sufficiency remain the companion reviewer's responsibility.

**Final bounded readiness: SAFE for an enabled successor of launcher v2 once
the three required reviews include the final candidate03 companion verdict.**
The earlier candidate02 binding is historical. A carried limits sentence still
mentions the candidate02 interface; the executable module inventory and this
final binding select candidate03 unambiguously. No tests ran here. Explicit
stop after returning this appended report.
