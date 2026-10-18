Saved complete original 5557 report; original body SHA256 92ce16a85f0f99d41ede000f23538b45935c47c62bc5a41f72a025353d73396e; all target execution UNRUN.

# 5557 — one shared receipt deadline: regression witness correction

The one-file test supplement is prepared for independent review. It addresses5555 F1 without changing production: the inspected client already keeps one4000ms timer across fetch and body. All37 frontend cases remain UNRUN; this is no runtime, integration or acceptance claim.

Exactly one candidate: web/src/ReceiptGuidance.test.tsx, 31641bytes, SHA256 1ee88017a4accab9bcc8d2fb32162fe26c6f6d0e9ae999f87bfd1a4427fa5e8b. Its entire24033-byte5548 predecessor is preserved unchanged before the appended helper and tests. Source manifest and patch identify the exact delta; no current worktree source was edited.

The new fixture returns a real Response with a controlled ReadableStream, delaying its headers separately from completion of its valid JSON body. Each negative schedule measures elapsed time from actual fetch invocation: headers at3000ms, still pending at3999ms, then failed at4001ms with aborted signal, one stream cancellation and released lock. GET must retain null guidance; POST must not confirm or retry automatically. Both supported acknowledgement schemas are represented. POST's16ms visibility RAF is explicitly observed before beginning its request-relative schedule.

The late producer attempts to enqueue valid data after timeout, and the already-cancelled real stream rejects that enqueue. The state then remains unchanged. This does not pretend a value successfully traversed the closed stream. Existing late-fetch and immediate-body witnesses remain byte-identical and cover their own phases.

Paired positive cases deliver valid urgent guidance or each exact acknowledgement JSON body at3500ms using the same delayed-header fixture. They must succeed and stay successful after elapsed4000ms. These controls prevent a broken fixture or unconditional refusal from satisfying the whole added set.

Four new declarations expand to six authored cases; the previous31 cases are preserved. File/hash/text-only checks confirm exact prefix preservation, append-only patch, the independent time-origin/phase assertions, no production change and clean added-line whitespace. No JS/TS parser, compiler, imports, test runner, browser, native stream, network or target process was executed. No observed baseline failure, green run or mutation result is claimed.

The required later sensitivity experiment keeps the initial fetch timeout but clears/restarts it when on-time headers arrive. Source reasoning predicts that mutation stays pending at elapsed4001 and fails these assertions. That experiment and unchanged-source qualification require their own admitted execution; both remain UNRUN. A meaningful test failure must identify this deadline behavior rather than setup, schema or unrelated cleanup failure.

Full5555 refusal was read, verified and saved verbatim before editing. The original5548 artifacts remain unchanged. Production request/watch/record source was read whole; the prior test's helper/fixture and appended streaming ranges were read, while all prior bytes were mechanically retained. READ-PROVENANCE distinguishes those semantic scopes. All runtime STOPs and5214round4NOT_READY remain; no stopped review was retried or replaced, and no public act, settings or authority change occurred.

Root owns this maker preparation and cannot supply its independent approval. Separate ordinary and bypass review, integration and qualified actual evidence remain owed. The complete platform goal remains active.
