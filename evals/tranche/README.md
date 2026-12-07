# evals/tranche — the tranche runner

`run_tranche.py` drives ratified corpus cases through the **production**
understanding pipeline on a real provider and grades the in-process claims
(STRUCTURE STRICT, PROSE CARRIED); `run62.sh` stands up a scratch campus,
applies the whole migration chain, and runs all six corpus files through it.
`run_tranche.py::stop_reason` is the **stop law** — one gating class, a
MISSED EMERGENCY — witnessed by
`packages/spine/tests/test_tranche_stop_law.py`.

Committed 2026-08-21 (Book II §8.4 D-2): this runner produced
`evals/records/the-62-2026-08-20-stopped.json` while existing only in a
hand's scratch directory, so the record proved a law had run that no code in
the repository could emit.

**MIND-RUNS ARE HELD on the founder's §5.1 fork (D-104).** These scripts
spend real money on a real wire; running one is his call, and no gate runs
them.
**⟢ EVENT (2026-08-22): superseded for THE 62 by D-116 Q1** — the founder
ruled *"Accept ~10%-to-human"*; the 62 resumes at case 3 carrying cases 1–2
(`run62.sh`'s carry block is the mechanism). The paragraph above stands as
history; the 824 and any other paid run remain held on his word.

A fictional case can opt in to U7 source capture by supplying
`tranche_u7_received_at`, an ISO timestamp with an explicit offset. The runner
seats that time on the report and adds `u7_source_capture` to the case result.
Its report and run IDs identify the single report and accepted U7 seal on the
synthetic card. During native U7 prompt construction the runner binds the
complete rendered report block and its database ID in one read snapshot.
Only the corresponding dispatched prompt can supply the source field. A
substitute prompt builder has no verified report identity. The header records
the channel and receipt time as displayed to U7. The runner checks the
dispatched prompt against the seal's prompt hash.

The capture preserves explicit JSON null and short strings containing only
receipt vocabulary. For other strings, `string_sha256` identifies the original
field without copying its prose. Missing fields, abstentions and ambiguous
attribution have an unavailable reason. The existing case and stratum grades
keep their original meaning. Previously checkpointed cases retain their original rows when resumed under
the same authored case; adding `tranche_u7_received_at` to an earlier
unenrolled case changes the authored case and marks the saved pass unverified.

Newly acquired cases also carry `u7_source_observation`. A channel or a time is
recorded only when a supported label or a JSON key binds it as its own value;
everything else leaves the field `partial` with no claim. Bare channel words,
the bare channel in `<channel> received <time>`, and bare top-level times are
not recorded. Its `channels` and
`instants` are sorted lists of distinct claims from the retained source field.
An instant is UTC in `YYYY-MM-DDTHH:MM:SS[.fraction]Z` form. Fractional
hours, minutes and seconds are converted exactly. Only trailing fractional
zeros are dropped. Conflicting duplicate fields preserve each distinct claim.
A recognized but invalid value sets `invalid`, including a timestamp with
missing or contradictory zone information.

`coverage` is `complete` when the field is understood, including explicit
null, blank, and channel-only receipts. A complete empty list records that
the field supplies no claim of that kind. `partial` records unsupported
syntax and keeps any independent known claims. Both lists can be empty
when the entire retained expression uses unsupported syntax. `unavailable`
records that acquisition supplied no readable attributed field, including
digest-only captures. Its lists are empty and `invalid` is false. Recognition
takes the retained field and the channel vocabulary as inputs.

Set `TRANCHE_FRESH_U7=1` to grade newly dispatched fictional cases whose
`expect_model.u7` declares `source_and_timestamp`, or whose fixture declares
`tranche_u7_received_at`. The report row supplies the receipt time shown to
the model. An explicit zoned fixture timestamp overrides the database clock.
An invalid explicit timestamp leaves the capture unavailable.

The separate `u7_fresh_source` result compares the recognized channels and
UTC instants with the report header for that U7 run. A known contradiction,
invalid claim, or fully understood receipt missing a required fact scores
wrong. Fully understood matching claims score correct. Unread or unattributed
evidence stays unavailable. The source summary counts correct and wrong
receipts in `n` and lists unavailable receipts separately.

The whole-case grade combines this receipt measurement with evidence for the
authored packet fields and the sealed U7 outcome, in addition to the usual
route and other step comparisons. A known disagreement fails the case. A
case with outstanding evidence and zero disagreements has `passed: null`.
`unavailable_fields` identifies outstanding comparisons even when another
field failed. Each stratum reports its measured cases in `n` and its missing
grades in `unavailable` when applicable.

Set `TRANCHE_FRESH_U7=measure` to measure receipts for fixtures declaring
`tranche_u7_received_at` while retaining ordinary case grades. Leaving the
variable unset keeps ordinary case grading and existing capture behavior.
Saved case rows retain their original grades on resume under the same authored
case. An enrolled row sealed without a source measurement stays unavailable for
this metric. Each new result saves its enrollment in `u7_source_enrolled`. On
older rows, a saved source capture or measurement establishes enrollment. If
neither exists, the report lists the row under `enrollment_unknown`, outside
both `n` and `unavailable`. A confirmed unenrolled row contributes to no count.
Once a summary exists, subsequent checkpoints keep reporting the series
even when fresh measurement is disabled or the selected corpus changes.
