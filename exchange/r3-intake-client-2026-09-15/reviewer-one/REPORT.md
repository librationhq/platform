# Independent review one — member intake client v1

**REFUSED — one reproduced P2 defect in receipt validation.** Scope is the exact three-file prospective client candidate, its finite TypeScript/jsdom harness and the stated dependency correction. T0, off-cliff, report-only. I authored none of the three selected targets. No product, canon, Git, provider, network, browser, database or reserved wording was changed or enacted.

Exact subject: source manifest `dc565b971ca33b8c3fd4efe87c1369ab86283fc70258c8e00367c4ec5e71afe4`; cumulative patch `5665461b964b835e5ccb7a8655ecacdefde0ed052f3898bb08d314e7af57e69e`. README `03301fb3662b5322cf111b9d526ada497cfe97f5b4d9eacc26f6528de9b1fea5`, maker evidence `bd344b0cd790f59462d2fda08052deccf0886e3732b05566208a353b2962d851`, and dependency correction `a9b94bb0f4631e8eb44c2c1382c2e0caeb202692968bff460c63eaee5b2d7e7b` all match the supplied bindings. The patch reconstructs all three targets exactly against the current ReportPage and two absent-file bases.

## P2 — Require a primitive admission-state string before confirming receipt

At [reportSubmission.ts:37](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/files/web/src/reportSubmission.ts:37>), the allowed-state check uses `String(v.admission_state)`. The returned receipt retains the original value at line 49. An ordinary JSON response with `admission_state: ["pending"]`, valid receipt/generation/request IDs, `disposition: "queued"`, null report/card IDs and a boolean emergency flag passes this check. It has no valid admission-state field.

The independent [regression:17](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/reviewer-one/independent.test.tsx:17>) reproduced all of the following through the actual candidate page and owner with stubbed fetch:

- The owner changes to `phase="received"` and the page displays **Received.**
- The stored receipt contains the array, so none of the page's four strict admission-state branches applies.
- The owner clears the retained request identity and narrative, losing its retry information after this malformed result.

This contradicts the packet's malformed-response boundary. It is one defect, represented by one failing test with five assertions, not five findings. The experiment does not establish whether any real server currently emits that malformed response.

**Repair:** require `typeof admission_state === "string"` before membership validation, without coercion; retain only the validated primitive. Preserve the uncertain phase, original request ID and exact body for invalid receipt shapes. Add this JSON-array regression; the existing seven malformed cases did not include a coercible non-string value. No API or copy-policy change is needed to repair this boundary.

## Actual verification and other reviewed behavior

The isolated reviewer run used existing Node 22.23.2 and installed Vitest 4.1.10. TypeScript passed. **Nine maker methods passed; four independent methods ran, three passed and one failed. Total: 12 passed, 1 failed.** Logs and machine-readable outcomes are under [run01](</Users/deepankerseth/.codex/worktrees/c380/Libration AI Platform/exchange/r3-intake-client-2026-09-15/reviewer-one/run01/results.json>). The runner itself records test exit code 1; its successful Python process exit is not a claim that tests passed.

The three passing independent controls establish, in jsdom with stubbed fetch:

- Ownership persists across unmount/remount while headers have arrived but JSON body completion is delayed. Edit, separate-intent and repeat-send calls cannot replace that in-flight request; its eventual response is associated with the original owner.
- Affirmative emergency guidance stays visible after a valid receipt even when its `emergency_redirect` flag is false; no legacy render/contact call is made.
- The owner rejects 20,001 narrative characters even with affirmative intent and accepts the 20,000-character boundary.

The source and existing tests also support same-ID/same-body retries, suppression of concurrent sends, explicit separate-report intent after uncertainty, an earlier-unconfirmed warning, and local preparation failure before transport. A request remains locked until transport/body parsing settles; no bounded timeout or user-initiated uncertainty transition is implemented. Reload/tab-close recovery and campus/session switching remain expressly unqualified. I do not promote those declared limits into a claim of durable client recovery.

The owner writes no browser storage, does not display server error detail, and clears its retained request/text fields after accepted receipt validation. This is application-state cleanup, not a claim that all browser/network memory has been erased. The dependency symlink is not a read-only mount. This run used a reviewer-local cache and `configLoader=runner`; only the finite source/config bindings were checked for immutability, not the complete dependency tree. Twenty-three external bound inputs and five reviewer source/config inputs were unchanged after execution; the post-run binding record also verifies the three copied candidate targets.

## Compatibility and authority limits

The current ReportPage was read and its source hash verified. This candidate requires the prospective backend request/receipt generation; the maker's API agreement and stubbed response fixtures are not integrated HTTP evidence. In particular, old-backend acceptance of the new request fields is not established. Receipt IDs, pending/admitted display and guidance remain distinct from human reading, responsibility acceptance or actual contact.

The affirmative control, emergency help, responsibility statement and separate-report consequences remain explicitly prospective governed wording. This engineering review does not ratify their bytes, enact the reserved guard, or supply an independent D10 wording approval. The existing disclosure is retained, but native controls and jsdom do not establish real-browser keyboard behavior, layout, screen-reader or language adequacy. Complete source-generation, guarded transfer, protected access, backend, provider and full R3 qualification remain outside this review.

Root received the exact reproduced finding before preparing any successor. The frozen v1 inputs and failed regression are preserved. A repaired, newly bound version needs review before this refusal can be superseded.
