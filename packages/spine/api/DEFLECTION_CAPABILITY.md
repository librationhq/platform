# The page's authority to confirm a render

**Context.** The public queue exposes report IDs. The former bodyless
`POST /api/reports/{report_id}/deflection-rendered` let an ID holder stage
`redirect.deflection_sealed` and advance the live overlay. Channel and overlay
checks did not establish possession of the submitting page's capability.

**Options.** The shareable status receipt is too broad: its holder may read
status and file a recorded contest, but must not silently confirm a render.
A random token with a stored digest would isolate the purpose, at the cost of
another persistence path. The existing HMAC framing supports separate purposes.

**Decision.** Issue a dedicated render token using the receipt algorithm with
`libration.deflection-render\0` as its domain. Return it only in an initial
admitted web report response, including calm reports whose later contest may
render emergency guidance. Keep it in page state, outside links, storage,
cookies and contest bodies. Require it in the callback's JSON body and verify
both tenant and report before any database connection, including on retries.
The status receipt is never accepted by this callback. Existing receipt-page
emergency contests retain their visible contest record and server-rendered
answer, then invoke the same private sealing operation. No public route is added.

**Consequences.** A token is a bearer capability, not proof of human perception
or acknowledgment. It is not emitted by status, queue or contest responses,
recorded in events, or echoed by callback errors. Queued submissions receive
none. A mint failure still returns the saved report and guidance; a page without
a render token cannot seal or claim a recorded render. The token carries the
report ID and a purpose-specific MAC; the existing session signing key's
rotation and process-local fallback limits remain. No expiry or key lifecycle
is added. Non-synthetic flag fixtures still require the token, while drafted
confirmation words remain conditional on a status receipt. This does not
establish real-campus readiness or authorize activation.

**Gate check.** `test_deflection_capability.py` covers the old bodyless path,
status-link forgery, cross-purpose and tenant/report substitution, validation
before database access, real intake, later emergency contests, repeat calls,
non-disclosure and mint failure. Existing route, channel, handoff, race and
journey checks carry the initial response's render token. Web witnesses check
the exact request, confinement to page state, and help without a token.
Independent review, the page-to-store witness and landing checks remain required;
this record is not their verdict.

**Prime Directive trace.** Knowledge of a public ID or shared status link must
not create false evidence that emergency guidance was rendered. Refusing that
write must not take away the member's guidance.
