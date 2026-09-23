# Contact task: actual local browser, API and database witness

This is a bounded fictional integration witness for backend patch
`a63a7805fd770ec15f220c1f61188d22bc96afb7411fbb7cf2d8e36a6ad27493`
and frontend v6 patch
`73f81f6cd9a3779e45c2c07ee4177723a4c6444a926474a0187188f8afdf89de`.
`verification.json` binds the fixture, source snapshot and captures; its SHA is
`4348c49ae76bc4a703dcf951e488e820b6c333779efe9edea00e8f36430681ed`.
It does not qualify the later contact-retention or Dispatch candidates.

The browser used actual fetch requests through local Vite to the real FastAPI
application and disposable PostgreSQL. No browser fetch interception was used.
The existing fictional sandbox login, witnessed cookie, directory and WhoAmI
route supplied identity; no forged cookie or substituted authorization helper
was used. Signed-out access returned401 with the neutral admission and no
person rows. Fictional sign-in returned200 and the actual queue exposed two
seeded contact tasks.

For the normal task `9194ab44-42eb-4549-9269-033611c06891`, review returned200.
An authenticated fixture-only read then showed no closure and no staged event
for either task. Native final activation returned200; the real queue reread
removed the row and the persistent status identified Dean Rivera. Database
inspection found the exact fictional reason, `resolved_by=dean-rivera`, and
one `restore_reach.resolved` staging event with the same task, actor and reason.
The recorded timestamp is `2026-09-14T13:49:51.258621+00:00`.

For task `f5390d91-1dbd-4a92-bdea-feecf24b8808`, review returned200 with owner
`ops-lead`. A bounded fixture endpoint changed only that notice's owner to
`r-okafor`. Submitting the old review returned409, focused the refusal status
and left final activation disabled. The final database record retained null
closure fields and zero staged closure events. `database-result.json` and
`server-output-v2.txt` preserve the evidence; root assertions compared the
normal task's one event with the stale task's zero events.

The fixture creates known contact tasks through existing test helpers; earlier
provider delivery is simulated. This therefore establishes the contact-task
tail, not report-to-provider end-to-end operation or actual contact with anyone.
Its two extra authenticated endpoints expose only the two known fictional
task outcomes or mutate one known fixture owner. The database uses the existing
elevated local test role, not production least privilege. This run does not
qualify SSO, RLS, RDS, a folded immutable chain, provider delivery, load,
assistive technology or the full platform oracle.

The fixture remounted Escalations after sign-in. It does not establish the
actual ConsoleShell identity-change flow: subsequent inspection found that
the unkeyed real lane retained old reads across WhoAmI changes. That gap and
sibling-refresh uncertainty loss are being cured separately in
`../r6-contact-attempt-retention-2026-09-14/`. The earlier successful transport
sequence is not used to conceal that untested boundary.

Setup defects remain visible. The first attempt's API SPA fallback consumed a
later-added fixture GET route, and a broad Vite proxy consumed the fixture TSX
entry, returning HTML. `first-fixture-attempt/` preserves those sources and the
database result with both tasks still unclosed. The final fixture mounts the
unchanged product app after the two fixture routes, narrows the proxy prefix,
and requests evidence without cached fallback HTML. One hot reload reset the
fixture's identity label; sign-in was repeated before the final sequence.
The initial sandbox-only Docker failure happened before a container was started.

The owned worker4273 was loopback-bound, resource-limited, created from the
existing image without pulling, and removed only after checking its ownership
label. The server's final capture confirms absence after cleanup. Both owned
server processes terminated, and browser tab3 was closed. No provider purchase,
external send, secret seating, product edit, Git mutation or deployment occurred.
