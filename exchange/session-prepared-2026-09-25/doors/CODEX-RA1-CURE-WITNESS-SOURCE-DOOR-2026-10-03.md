# RA1 independent cure witness source door

## Verdict and scope

**NOT READY for an intended-red runtime dispatch.** The frozen first witness source has three finite defects in setup or acceptance assertions. Correct those assertions, preserve this first version, and independently review the successor's literal delta, manifest and identities. No new case family or policy decision is needed.

This is D's independent static review of B's new witness source under PR293. D made neither these witnesses nor the proposed product cure. F remains the separate prospective product maker. Requested worker: GPT-6.1 Sol High; served-model telemetry is unavailable.

PR293's authoring premise is supported by the controlling saved plan, interface addendum, prior independent plan door and root disposition. PR293 at `exchange/PRESUMED_RULINGS.md:2928–2930` authorizes the three new witness outputs and independent review only. It does not authorize imports, collection, execution, DB/container activity, held-source access, product changes, integration or acceptance. Q38's original B report archive remains held and durable-complete archival status remains unproved. That hold is not an added prerequisite for inspecting or judging these separately authorized new bytes. No original B report or transcript was accessed, reconstructed or saved here.

Q33/Q35/Q36/Q37/Q38 remain unanswered. Cost remains parked. The proposed runtime closure and later product ceremony remain separately unarmed.

## Frozen subjects and basis

Paths below are relative to `exchange/session-prepared-2026-09-25/` in the record worktree.

| Subject | Bytes | SHA256 |
|---|---:|---|
| `witnesses/ra1-cure-2026-10-03/test_living_audience_cure.py` | 36641 | `dfebbb7b5df60e1150be8eb54df1d932818cc5ba7739abad134a950e55e94185` |
| `witnesses/ra1-cure-2026-10-03/MANIFEST.json` | 8849 | `c96aed551dd88437a3896ae64bd28a0ec02bb436de0af743faa928903dcc2e4d` |
| `witnesses/ra1-cure-2026-10-03/AUTHOR.md` | 2757 | `97e0806d3b11fae92900c3b0b6f4e0c29b57159358414d062327550b0f415b3f` |
| `briefs/CODEX-RA1-INDEPENDENT-CURE-WITNESS-AUTHORING-2026-10-03.md` | 10175 | `6ac66acb670afd70b56adcecae13b89a953dfb0ee0752e76cb0586aecd4a8511` |
| F original cure plan | 10295 | `a280b49809aa1c9898afe68b8ea83a9942cf5b5d6a46eafd130a0bc912c39989` |
| F literal interface addendum | 3218 | `fcb23dae6086d85d875b251f9185d5111d0592b31e7524f066aa3f82b0c7677c` |
| D prior composed-plan door | 14750 | `6ddc795c7b51859484595fa004117c1b3e8c841cd299a5aee1e91900e2d7a863` |
| Root cure-plan disposition | 6895 | `719b7b2b27e0684e89256339f1bf7db57422be5694d78eaa88f7b0b1071351c3` |

The complete 705-line authored source, complete manifest and complete author handback were read. Source identities were rechecked after review and remained frozen. The governing plan/interface review was retained; no repeated audit was commissioned.

Fixed RA1 builder: `767a9d419ae8dfb4b1f623baa3d1c6da863add77`. The original `packages/spine/tests/test_living_audience.py` is 32359 bytes, SHA256 `8fc2fbf599cd59aa4afc9157588fd4e3476ed24d7896f72c6eaa6dc8f3088ed1`, byte-identical at this builder and independent witness tip `c4d5334049d494272eccb7bae709cf3d25056b1f`. Original seven-witness preservation is supported at that exact source boundary.

Settings source: `exchange/PROVISIONAL_SETTINGS.md`, 42315 bytes, SHA256 `04714312aae1a99abbf612a4223e967cda55afa9bc0a66fe40da8ddb5f6b7351`. PS-102/103 at rows 192–193 bind barrier 10 seconds, future 30 seconds, statement 10 seconds, lock 8 seconds, two concurrent observers and the finite registered populations/legacy variants. These are fixture/setup bounds, not measured production floors. No new setting or timing claim is introduced.

## Findings

### CW-F1 — P1: withdrawal confirmation reads the very snapshot that must retain the old declaration

Source: `test_living_audience_cure.py:108–124`, especially 120–124, and R1 callback 278–286, especially 284.

The callback first calls the real signed-audience resolver. It then commits the target declaration withdrawal through the separate writer using `_withdraw(f, "x", writer)`. `_withdraw` checks the writer's affected-row count and IDLE status, but confirms visibility through `self.conn` rather than through the writer or another fresh connection.

Under the accepted cure, `self.conn` is the observer connection inside candidate acquisition's established read-only repeatable-read snapshot. The resolver just observed X as live in that snapshot. A later committed writer withdrawal must remain invisible to it. Thus the assertion at 124 fails on the correctly repaired behavior. `seen.append(True)` at 285 is never reached. Callback failure/refusal or the setup assertion replaces the intended comparison, before R1's behavioral seal/task assertions.

The old observer reads B outside that owned snapshot, so the same confirmation can succeed there and expose its false departure. Consequently the test can demonstrate the old red yet be unable to pass the intended correct cure. This is a witness setup defect, not a new product defect.

**Finite cure:** confirm the committed withdrawal through the writer or a separate fresh observer of the writer's commit. Preserve the candidate observer's snapshot and the callback's unchanged real B return. Preserve exact target scoping, row-count/commit checks and the later post-completion persistent-revocation assertion at 311–316. Do not weaken the real interleaving or replace it with fabricated sets.

### CW-F2 — P1: R1 does not reject an empty-comparison digest write

Source: `_history` at 152–170, `_preserved_identity` at 205–211, and R1 assertions at 292–301.

`_history` includes `living_delta_digest`, complete targeted seal/task/answer history and the stale axis. `_preserved_identity` compares only notice identity and snapshot count. R1 separately checks empty seals/tasks and the initial axis, but never compares the digest to its pre-observation value. Its second coherent observation also lacks complete history equality.

A product that writes an identity digest during an otherwise empty coherent comparison can pass these assertions while violating the fixed no-empty-delta-write/preservation contract. The actual declaration revocation is not a field in `_history`, so comparing the whole targeted history does not reject the intended committed fixture act.

**Finite cure:** require exact `_history(f)` equality to `before` after each of R1's two successful observations. Retain the specific behavioral seal/task assertions so the old false-departure failures remain legible. This uses the existing observation contract and adds no case or fixture population.

### CW-F3 — P1: three fault cases leave confidential exception chains unchecked

Source: cancellation at 649–661 and completion/cleanup quarantine at 663–701. Contrast normal malformed-reader controls at 636–647.

The normal reader-failure controls assert fixed code/field, sanitized text and both `__cause__ is None` and `__context__ is None`. The cancellation control checks only the fixed message plus cleanup/history. The rollback-failure and commit-ack-failure controls check fixed code, reached fault seam, closed connection, sanitized text and unchanged history, but neither exception-chain field.

A path-specific implementation that raises the fixed public exception from the original confidential callback or database exception can pass those three cases while retaining the confidential value in its cause/context. A fixed top-level string is insufficient for the accepted no-text/no-value/no-cause/no-context interface. The fourteen normal reader controls would not catch a leak confined to cancellation or cleanup/completion failure.

**Finite cure:** require cleared cause and context on the caught public exceptions in these same three expanded cases, preserving fixed public message/code, actual reached seam, connection cleanup/quarantine and durable-history assertions. No additional case family is required. This is an assertion-coverage finding; no actual exception leak was executed or observed.

## Supported source structure and discriminating controls

AST inspection supports five concrete TestCase classes, eleven test methods and thirty explicitly named expanded cases. These are authored-source counts; unittest collection was not executed. `_Fixture` has no test methods. It inherits the incumbent non-TestCase `_Campus`, while each concrete new class also inherits `unittest.TestCase`. The incumbent module is imported as a namespace rather than exposing or subclassing its original TestCase. This supports the intended single discovery of the unchanged seven at the prospective destination; actual import/discovery remains owed.

| Group | Static assessment |
|---|---|
| R1, populations 4/20 | Real target-scoped post-B committed withdrawal and unchanged resolver return; intended false parked/within-guard departure assertions are present. CW-F1 blocks correct-cure completion; CW-F2 weakens preservation. |
| R2, populations 4/20 | Real institutional supersession, signed-reason retention, current removal, parked/within-guard distinction and repeat suppression. It discriminates against suppressing all departures. |
| R3 temporal/concurrent sequence | Real within-guard observation at B20/C21; withdrawal before both later reads; two actual completed acquisitions rendezvous only for the exact fixture tenant/notice; one B19/C20 parked upgrade; repeats, open-task withdrawal, real human resolution, later withdrawal and changed identity. It discriminates against count-hashing reopening and blanket notice suppression. |
| R4 four equal-legacy variants | Real within/open/answered observations are preserved; unknown metadata is explicitly fictional. Schema probing and optional null-bit normalization avoid querying an absent new column. The fixed named unobservable oracle precedes optional bit checks. No positive recovery from apparently sufficient old history is accepted. |
| Changed legacy identity | Actual distinct newcomer establishes the new disposition and repeats deduplicate; separately labelled positive behavior, not an intended old red by itself. |
| Candidate interface | Exact no-reader v1 and reader v2 shape/limits, real baseline callback, opaque/immutable/pickle controls, before-BEGIN noncallable refusal, fourteen malformed/raised reader cases, cancellation and uncertain completion/cleanup. The last three require CW-F3's chain assertions. |

The R3 wrapper at 370–376 calls real acquisition before its rendezvous and scopes participants to the exact tenant/notice. Earlier active fixtures therefore cannot enter this barrier. The admitted `prepare_living_campus` function at 404–498 seeds campus/configuration fixtures but creates no active notice. It supports R3's single initial target observation precondition rather than silently assuming an empty batch. That source is 160961 bytes, SHA256 `2ad86c75ef65a5f532ffae6f2048d94db50995065f0487724a2ab7e0c541c8d6` at the fixed builder. No application body was read or executed.

The source uses actual audience/candidate/task/notice machinery and actual committed fictional rows. Wrappers return actual results unchanged; the legacy digest construction qualifies explicitly fictional vintage metadata rather than replacing audience resolution or guard arithmetic. Folded events and unfolded staging are both observed without claiming applied folding. Targeted task history includes answered rows.

The old-behavior controls are separated from six candidate-interface methods that explicitly qualify new API presence. Missing API/schema, failed patch installation, database/latch/transaction errors and unusable connections cannot be admitted as the required behavioral reds. New callbacks and nullable state are not imported as prerequisite symbols into the old behavioral path.

## Evidence and execution limits

This report establishes static source findings and bounded authoring fidelity only. No test source was imported or executed; no unittest collection, compilation run, DB/container setup, actual migration, connection lock/interleaving or product repair was observed. AST parsing and hashes are inert source checks.

Runtime remains dependent on the existing harness's interpreter/dependencies, psycopg/PostgreSQL/Docker setup, actual numbered migrations, and held application/router/proof import/execution closure. The concrete psycopg connection-class `execute` patch seam is explicitly unqualified until a separately authorized run proves it usable; patch failure is setup failure, not a red. Barrier/future bounds are infrastructure controls and supply no hard production deadline claim.

The first source manifest/handback truthfully retain those limitations and the unchanged-seven boundary. They do not supply execution evidence, full privacy acceptance, full-suite acceptance, migration enactment or RA1/Phase1 closure. The eventual runtime door must distinguish genuine behavioral failures from setup/refusal outcomes and must not retry or grow scope to make a capture green.

## Disposition and preservation

Root independently corroborated the three finite findings. B may be separately charged to correct the same existing assertions in a new successor directory, preserving all three first-version files. The successor requires actual-byte/delta/manifest review before any explicit runtime dispatch. A passing static recheck would establish readiness for the bounded witness runtime stage only. Product implementation and acceptance remain separate and require the intended behavioral-red evidence and distinct maker/checker ceremony.

D changed no witness, product, incumbent source, Git state or held record. D authored only this newly authorized door report through the normal approval mechanism. No guard refusal occurred in this review. No network, provider, paid, private-session or held-source action occurred.

**STOP — complete independent first-source verdict returned; runtime and product remain unarmed.**
