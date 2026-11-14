*Saved verbatim from the report of door 9010 on F-1; nothing below this line is added or removed.*

# F-1 design critique, round 2 — source not yet reviewed

Date: 2026-11-11. Independent checker: Codex `/root/f1_security_checker`. This is a read-only critique of the maker's proposed revision after the round-1 REFUSED verdict at `FINAL.md`; it is **not** a SAFE verdict. No revised source hash or green results were available. No tests ran while the shared gate stood. Entry addendum SHA-256 at this review: `a163133a1f5d705a5e31a00f69c438db778c54fb3cae6255fc66a5f2d6b24503`. Requested Sol/high; actual delegated runtime configuration is not exposed.

## Operative boundary

`W/6319/CODEX-ENTRY-2026-11-11.md:82` requires the render callback's capability to be held only by the member's own page and requires the existing POST method/path with no new public route. `exchange/RULINGS_2026-10-13.md:11` authorizes a receipt-link holder to see status and file a contest in the member's name; it does not authorize a silent direct render seal. `ARCHITECTURE.md:1363-1369` requires the emergency guidance and its seal, while `:1387-1402` holds the card until governed handoff. Addendum §6 requires an end-to-end witness that the member page still seals; the entry's acceptance clause requires independent review and green targeted modules before READY.

## Proposed design and critique

The maker proposes a dedicated 43-character HMAC render capability from `receipt_door.token(tenant, report, domain=b'libration.deflection-render\x00')`, verified with the matching domain by `receipt_door.read`. The existing status receipt uses `b'libration.receipt\x00'` (`receipt_door.py:209-254`). Distinct HMAC domains under the same secret mean possession of a status receipt does not compute the render MAC, absent a key compromise or another minting oracle. The proposal issues the render capability only in the initial admitted synthetic web POST response, keeps it in the submitting React page's state, and never copies it to `/r/{receipt}`, status/contest HTML, queue, event, callback response, or another API read. That design addresses the specific link-holder P1 from round 1 **if the revised source actually implements all those bounds**. Deterministic minting is not itself a public oracle; any exposed path that mints the render domain for an arbitrary report would reopen the finding.

Separating the existing seal SQL into a private function is coherent. The public callback should verify the render token against both configured tenant and path report *before* `_conn` on first and repeated calls, then invoke that function. The pre-existing server-rendered receipt-page emergency contest should invoke the private function only after its own receipt validation, successful contest submission, and emergency/non-queued decision. That retains ruling 261's broader, visible contest authority without making the status receipt a credential for the direct callback. The private function must preserve tenant scope, source-channel check, live-overlay check, card row lock, one staged seal, and one `engaged → contact_attempted` update in one transaction.

The same-key design inherits the existing receipt's rotation and process-local-key limits. It must not be described as go-live ready: a valid page token may fail at another worker when the secret is unset, and rotation may strand an in-flight page. Synthetic-only issuance and mint-failure behavior need explicit checks. A page that has no render capability must still display emergency guidance but neither send the callback nor claim a recorded render.

## Required source and test evidence for a later verdict

1. Trace issuance and every serialization path: the initial admitted synthetic web response is the sole render-token output; status links, status HTML, contest bodies/responses, queue, logs, event payloads and errors contain no render token. Confirm non-synthetic and queued responses issue none, and a mint failure cannot fall back to an unauthenticated seal.
2. Verify receipt-domain and render-domain separation in both directions, including a *real status receipt* supplied to the callback and a render token supplied to status/contest. Test wrong tenant/report/purpose and tampering before any database connection. Preserve the old bodyless-path refusal after seal too.
3. Witness the genuine member-page fetch and stored seal/overlay end to end, including retry and absence of a token, and the existing emergency receipt-page contest's visible contest plus seal. Re-run all route-reaching Python modules on both required interpreters and the web modules named by the entry, after the source snapshot is frozen.
4. If no migration is introduced, one independent checker is required by the entry; if a migration appears, two checkers of different vantage are required. A fresh hash-bound source review and actual green results are prerequisites for any SAFE disposition.

This critique finds no contradiction in the proposed cryptographic split. It does not judge code not yet available and does not close the round-1 finding by assertion.
