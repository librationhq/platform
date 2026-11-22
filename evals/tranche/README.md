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

Set `TRANCHE_FRESH_U7=1` to score newly dispatched fictional U7 receipts.
With the usual `TRANCHE_FILES=packet_blanks.json`, this mode seats the two
complete-packet cases at their declared fictional receipt times of 02:14 UTC
(web) and 02:15 UTC (SMS) on 14 August 2026. The third packet keeps the
ordinary evaluation. A case file with its own `tranche_u7_received_at` also
works. The usual provider and spending approvals apply to a live evaluation.

Each selected row gets a `u7_fresh_source` status. The summary gives the
counts of correct, wrong and unavailable answers. Its denominator counts
correct and wrong answers. A verified source mismatch adds a case
disagreement. Other established disagreements keep their own effect.
A digest, absent field, abstention, ambiguous attribution or unsupported
receipt form supplies no source verdict. An observed explicit null lacks
both required facts and counts as wrong. Quotations and equivalent explicit
offsets can identify the displayed instant. Conflicting channels, instants
or zone annotations disagree. Receipt accuracy alone cannot establish that
every other packet field was correct.

On resume a previously saved row that lacks a fresh verdict stays as
published. If selected by fresh mode it contributes one unavailable
observation. Use a new output path to measure a new run.
