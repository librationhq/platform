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
keep their original meaning. Previously checkpointed cases retain their
original rows when resumed.

Newly acquired cases also carry `u7_source_observation`. Its `channels` and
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
takes the retained field and the channel vocabulary as inputs. Each fresh
case keeps its existing grade. A resumed run reads the original saved row.

Set `TRANCHE_FRESH_U7=1` to score newly dispatched fictional U7 receipts.
With `TRANCHE_FILES=packet_blanks.json`, the two complete-packet cases use
their recovered receipt times of 02:14 UTC (web) and 02:15 UTC (SMS) on
14 August 2026. A case with its own `tranche_u7_received_at` also qualifies.
The usual provider and spending approvals apply to a live evaluation.

The selected case row records `u7_fresh_source`. Its comparison uses the
channel and whole-second UTC instant displayed on the SQL-attributed report.
The source grade is correct when a completely read answer supplies both
facts and every claim agrees. A known conflicting claim or an invalid value
counts wrong, even alongside unsupported text. A fully read answer that
omits either requested fact also counts wrong. Remaining partial, unreadable,
or unattributable answers are unavailable.

The summary counts correct, wrong and unavailable answers, with a denominator
of correct plus wrong. A wrong source adds one case disagreement. An unavailable
source leaves an otherwise passing case unmeasured in its stratum. Other case
disagreements retain their effect. Each saved case carries its original grade
on resume. A selected row from a prior run without a fresh source grade
contributes one unavailable answer. Use a new output path for a new measurement.
