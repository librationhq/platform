# Report length and validation recovery

T0/off-cliff prospective preparation; no product or Git edit. The client now
counts the API's existing limit in Unicode code points, keeps overlength drafts
intact, and links an explanatory error to the field. It removes the textarea's
additional UTF-16 length restriction.

A returned 422 records a validation problem without releasing the frozen request
or asserting nonacceptance. Retrying keeps the identical request. Only the
reporter's explicit separate-report action preserves this rejected draft and its
affirmative choice for editing; the earlier submission remains unconfirmed and
the next identity is allocated only on a later deliberate send. Server error
bodies are not displayed. Successful receipts and late-response fencing retain
their existing meaning.

The original 18 tests remain an exact prefix. Seven tests were added: five fail
on v4 and two are preservation controls. Baseline: 20 passed, five failed;
candidate: 25 passed; TypeScript passes both. Snapshots and logs remain under
`baseline01/` and `candidate01/`. Two independent implementation reviews and the
new actual HTTP integration check are pending at this checkpoint.

`source-manifest.json` binds the selected source and parent; `input-recovery.patch`
is the complete three-file delta. The input investigation is separately recorded
in `../../r3-input-compatibility-2026-09-15/`. It established class-validation and
client behavior, not persistence for every character.

This change does not expand blank normalization, change the server's Unicode
policy, or establish all-script compatibility. Private-use and newly assigned
characters are not silently erased. Malformed-input persistence, native browser,
assistive technology, broader session/reload recovery and full R3 remain owed.
The two added feedback sentences are prospective routine copy; their independent
classification and required enactment remain separate from passing tests.

Independent review and integration closure: both nonauthor reviewers approve
this exact candidate. Reviewer ONE passed 25 ordinary plus seven independent
methods; reviewer TWO passed 25 ordinary plus eight independent methods. Both
candidate TypeScript checks passed. Root read their complete reports and probes,
verified ONE's 11 source bindings, TWO's ten evidence bindings and eight frozen
inputs, and both maker runs' six inputs. `EVIDENCE.json` binds the received
reports, probes and captures; it does not retroactively freeze reviewer probes
before execution. Both reviewers classify the two new sentences as prospective
D10 routine wording. D10's reserved enactment remains owed.

Actual HTTP run04, separately recorded in the intake HTTP packet, passed six
methods against frozen backend06: all 20,000 supplementary code points survived
unchanged in PostgreSQL, and a real validation rejection retained the draft
until an explicit separate-report action followed by a corrected successful
submission. These results do not close the separate backend association refusal
or qualify all Unicode, browser, accessibility or complete human response paths.
Both review runtimes and the owned HTTP/database fixture have completed.
