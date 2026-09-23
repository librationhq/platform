# Independent completion source review — 2026-09-19

Reviewer: delegated `/root/completion_source_review`; report-only, T0/off-cliff.
This agent made none of the candidate source or tests. It owns only this report.

## Scope and present status

**REVIEW OPEN.** This is a source review, not permission to execute or land.
The initial completion source was read whole and compared with its predecessor.
The companion transport source was still being revised, and the maker is adding
regressions in response to the findings below. A final exact-byte addendum follows
when those dependencies are frozen. No candidate module was imported or executed;
no test, database, provider, network, parked-package or private-data access occurred.
`session.py status` was not run because its remote reads exceed this brief.

The applicable contract is Q5 clauses 4–9 of
`exchange/qualification-outcome-amendment-2026-09-14/AMENDMENT-CANDIDATE.md`,
limited to owned in-memory completion, settlement snapshot consistency, hard-call
deadline, bounded diagnostics, partial usage and timely refusal plus failure.
The parent supplies the ratification/authorization; the historical candidate's
header still describes a proposal. This review does not independently ratify it.
Read authorities: `AGENTS.md`, `START_HERE.md`, constitution Card/E2/E3,
`exchange/THE_HANDOFF.md`, Codex adapter, state/restore records and Q5 text.

Pin output read from the tool:

```text
CARD_SHA256 = "e6859954cfd6defc38cb2a1768b70a55060fa63f6e8075175727b415ed23923a"
19c6fc0a82a088af9187140b6eb7cd487ab3a40eaf833ab08d9e736ec1838ac0  1_Vision.md
```

## Initial examined source

`shasum -a 256` measured:

| File | SHA-256 |
| --- | --- |
| `candidate01/pipeline.py` in this packet | `7097a0b4f66e2025209a85818e89a841bce1160d83d35cdcb75ef3785712c05e` |
| `exchange/understanding-pass-orchestration-2026-09-19/candidate02/pipeline.py` | `6c80bf368e17197a444962bdd56610b81c498a6519cc1cd661f56df148c2772c` |
| Q5 amendment candidate named above | `9968ea755940f834fcc76e04eadcb82899f4bd7e19a4931ccf01e6bc5f873676` |

The actual regression path is this packet's root `test_completion.py`, not
`candidate01/test_completion.py`. The brief supplied its initial digest
`cb4f9b2291f77a406133898d56cc14b8160f431fd3fc54f3ed898ca7db14ba05`.
I read its original eight methods, but my first successful displayed independent
hash measurement followed an in-session update and read
`14aad314c722ff1fcb9ee68b514969f5cb7a5225f524363828b9ac0e77470dbb`.
I therefore do not describe the initial test hash as independently measured.

## Findings sent to the maker

### F1 — observation dependency is not yet immutable through ordinary object state

**P2; blocks the stated immutable-completion claim until the companion is cured.**
`_run_step` requires the exact `WireObservation` type, then stores that object
directly in `_Completion`. In the companion initially read,
`WireObservation`, `ObservationFacts` and `IdentityObservation` were frozen
dataclasses without slots. Their `__dict__` remains a mutable alias. A holder of
the original observation can assign a new `facts` through that dictionary or
replace `facts.refusal_signals` there after `slot.done`; `_await_round` and
`_run_pass` subsequently read those facts. Copied token integers can then describe
one observation while the refusal decision describes another. Frozen ordinary
attribute assignment alone does not close this path.

The parent sent the defect to the companion maker and is adding a refusal
observation regression. Slot-backed frozen nested types close this ordinary
dictionary path. Deliberate Python reflection such as `object.__setattr__` is not
the supported trust model; this is not a sandbox against hostile in-process code.

### F2 — new behavioral branches initially had no regression witnesses

**P2; verification gap, not a reproduced implementation failure.** The original
eight methods covered nested output ownership, completed-after-hard-deadline,
completion after settlement, observed output tokens with input tokens missing,
split prompt count, exception cause mutation, provider diagnostic text and an
unsupported object. They did not construct a `WireObservation`, cover refusal
plus transport failure, cover missing output tokens with actual input tokens,
or prove the card deadline leaves a slot unsettled and health unsampled for its
later re-await. The parent is adding those cases.

The whole pipeline cause union remains a separate integration boundary:
checking `slot.settled.completion.observation` alone does not prove that the
stored pipeline summary contains both causes or that the shared queue sees it.
The source path is present, but a unit test of the snapshot cannot stand in for
the actual `_run_pass`/recording consumer. The parent explicitly acknowledged
that limitation.

### F3 — diagnostic test initially lets the constructor do the work

**P2; regression-strength gap.**
`test_provider_error_prose_is_not_copied_into_failure_kind` originally passed an
unknown kind into `ProviderStreamError`. The companion constructor already
clamps that kind. Removing the pipeline's `ERROR_CODES` guard would therefore
leave the test green. Mutating `error.kind` after construction and before the
raise reaches the runner's actual defensive boundary, which parallels the
existing mutable `CallAborted.cause` threat. Sent to the parent for a test cure.

## Source conclusions independent of those cures

- Returned JSON containers become owned immutable bytes before `done` is set.
  Unsupported/non-finite output is represented as invalid output; the snapshot
  retains neither the original container nor an exception/traceback.
- `_settle_slot` captures the completion selected for the outcome once, before
  health recording. An already selected timeout explicitly takes no completion;
  later `_settled_metering` reads that settled value, not the subsequently filled
  slot. This closes the old cross-snapshot usage/identity reread by inspection.
- A ready completion later than the shared hard deadline is refused. The early
  card deadline returns the pending slot without settling it, so its second wait
  can still record exactly one final health sample. Existing liveness policy and
  timing values remain unchanged.
- Input/output token estimates are filled independently. Actual zero is retained;
  a missing counterpart does not erase an actual count. `Prompt` estimates use
  the sum of the system and user character lengths.
- Error causes and provider kinds use closed sets. Timely error completion
  retains its transport/abort meaning. Timely provider-refusal facts on a completed
  response prevent positive parsing. `_run_pass` unions a coexisting refusal into
  the pipeline causes while appending each degraded logical step once.
- Current root `client.py` is not a compatible dependency: the candidate imports
  the companion's `ERROR_CODES` and `WireObservation`. A finite runtime must
  select these matching whole modules together. Companion transport correctness
  beyond the exact observation interface is outside this review.

Compatibility note, **not a demonstrated live blocker**: `_own_output` explicitly
serializes `Abstained`, but rejects a preconstructed positive Pydantic contract
model that the predecessor's `parse_response(...).model_validate` could accept.
No existing producer of that return shape was found in the searched pipeline,
provider, walk-front or understanding source/tests. The selected provider returns
JSON data. Supporting already-parsed positive model objects would require an
explicit seam decision and an ownership regression, rather than assuming that
arbitrary objects remain valid call output.

## Limits retained

No production qualification, admission/acceptance generation fencing, durable
attempt settlement, health atomicity across processes, linked late-observation
consumer, protected identity persistence or integer database widening is supplied
or certified here. The legacy aggregate estimated flag cannot express each
field's provenance. A late completion remains only transient memory until the
separate consumer exists. No full oracle, actual provider behavior, final pipeline
record or queue integration has been executed by this reviewer.

Next action: parent finishes the source/test cures and freezes the companion;
this reviewer then appends a final source verdict against measured bytes. No
product/canon/Git mutation is authorized by this report.

## Source re-check — completion and regression cures

The maker changed the source and tests, not this reviewer. Independently measured
using a Python standard-library reader with `ast.parse` (no target execution):

```text
exchange/inference-attempt-completion-2026-09-19/candidate01/pipeline.py 95061 ffca55065be38efaa98ea386b7d7606a0695a096037c68398df4420a4a04bbe2 AST_PARSE_OK
exchange/inference-attempt-completion-2026-09-19/test_completion.py 10751 b3981178dceb39a063ecf5590fc4da632cc1215b90aaba041a90e32f7815b83c AST_PARSE_OK
test methods: 13
```

The thirteen methods are the original eight enumerated in F2 plus five additions:
missing-output counterpart, visibility-deadline re-await, completed-positive
refusal observation, transport failure with coexisting refusal/usage, and
prevalidated positive model compatibility. All thirteen test bodies were read.

F2's identified unit paths are now represented by assertions against real
candidate functions, preserving the separate whole-pipeline integration limit.
The visibility witness checks zero health samples at early visibility and one
after re-await; the failure witness preserves actual usage and refusal facts
while retaining `transport_error`. The observation test also checks absence of
`__dict__` on the observation and its facts. These are source assessments of test
strength, not passed tests.

F3 is cured by assigning the arbitrary fictional `error.kind` after construction,
before the call raises. That reaches `_run_step`'s closed diagnostic guard.
The positive compatibility note is cured for the intended exact step-matching
contract model: `_own_output(step, output)` first serializes its `model_dump`,
then the collector reconstructs a distinct validated claim from owned JSON.

An AST comparison against the named predecessor found these seven added
top-level definitions: `_Completion`, `_Settled`, `_observed_tokens`,
`_own_output`, `_prompt_char_count`, `_settle_slot`, `_settled_metering`.
It found these six changed definitions: `_Slot`, `_await_round`, `_run_pass`,
`_run_step`, `_spawn`, `_wait_alive`, and no deleted definition. Imports and
module-level constants were inspected separately in the textual diff. No new
root-code blocker was found in this re-check.

**F1 is still open at this checkpoint.** The measured companion client is
`16b1f71ec5720a0e7afd6f595a594b09190e81b638a0ab64cb0592e212af07a2`,
and its three observation dataclasses still omit `slots=True`.
Companion provider is
`9eaba0c1b49948fd057eacef49c51a72b48d0348f2706d4e3b8586de4e21e108`.
The completion test's new no-`__dict__` assertions therefore cannot be claimed
green on that still-unfrozen dependency. Final source verdict waits on the
companion freeze and its exact-type interface re-check.

## Final bounded source verdict

**SAFE — source preparation only.** The three reported source/review findings
are resolved within this review's scope. This supersedes the open checkpoint
above; it is neither a green runtime result nor a landing/qualification verdict.
No uncured concrete defect was found in the bounded completion implementation.

Fresh `shasum -a 256` output at the final re-check:

```text
ffca55065be38efaa98ea386b7d7606a0695a096037c68398df4420a4a04bbe2  exchange/inference-attempt-completion-2026-09-19/candidate01/pipeline.py
b3981178dceb39a063ecf5590fc4da632cc1215b90aaba041a90e32f7815b83c  exchange/inference-attempt-completion-2026-09-19/test_completion.py
01ebcc0d4c57ebcce7b572775b704c582e1d1322757e47ca69b7ca84addaeb2c  exchange/inference-attempt-completion-2026-09-19/README.md
647c290f7aea128a260a5c3efb01a75af84b3c7d4442f37cc661fd0ab61fd008  exchange/inference-transport-observations-2026-09-19/candidate01/client.py
9eaba0c1b49948fd057eacef49c51a72b48d0348f2706d4e3b8586de4e21e108  exchange/inference-transport-observations-2026-09-19/candidate01/provider.py
```

The final companion interface was re-read directly: all three nested observation
dataclasses now declare `frozen=True, slots=True`; `WireObservation` demands exact
`ObservationFacts`, an exact tuple, and exact `IdentityObservation` members;
primitive fields and closed tuples are validated. The pipeline's exact-type
acceptance is compatible with that interface. `CallResult` retains its original
positional output/input-usage/output-usage/served-model compatibility and adds an
optional observation; the `ERROR_CODES` import supplies the closed runner guard.
F1's ordinary mutable-dictionary alias is closed. The new observation regression
would exercise that property once execution is independently admitted.

The final README states the test authoring order accurately relative to this
review's observed changes: initial eight methods, five added after review. It
also retains the unfinished durable, qualification, late-consumer, protected
identity and storage boundaries rather than presenting this packet as Q5
completion. The whole-pipeline refusal cause union is supported here by source
inspection only; execution through `_run_pass`, persistence and the shared queue
is not proven by these unit-test sources.

No tests were executed by this reviewer. AST parsing is syntax verification only.
No target imports, database/provider/network calls, parked-package access,
private-data reads, product edits, canon edits or Git mutations occurred. The
only authored file is this report. A shared dirty tree belongs to concurrent
work and is not evidence that this review changed other paths.

**Next action / explicit stop:** return this report to the accountable hand.
Any later execution must use an independently reviewed finite launcher with the
exact selected whole dependencies and honestly report its result. Actual
integration and the excluded Q5 work remain required in their own authorized
scope. This delegated source review stops here.
