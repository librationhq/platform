# Independent member-client review two — candidate06

T0/off-cliff, exchange-only nonauthor review, 2026-09-15. I read the full goal
objective, foundation INTERFACE.md, candidate README, all finite source/tests,
the source-only router change and root candidate06 results. I read no peer report
and changed no candidate, product, Git, authority or runtime service.

**Verdict: REFUSED.** One measured P1 member-journey defect remains in candidate06.
This verdict is prospective client preparation only; it is not a landing, API,
native-browser, assistive-technology, deployment or full-platform judgment.

## P1 F1 — a refused cookie removes the explicit sign-out recovery path

`frozen-web/src/MemberReport.tsx:30` makes `member` null whenever context is not
ready. Lines49–51 then render Sign out only for `member`; lines69–70 hide reporting
until ready. After a formerly valid cookie becomes invalid/expired/revoked, the
contract requires context401 rather than silent unverified fallback. The host
therefore removes both the report form and Sign out. Check session can only repeat
that refusal. The remaining sign-in form makes fresh credentials the only visible
way forward, although it tells this person sign-in is optional for reporting.

`frozen-web/src/ReviewerTwo.test.tsx:14` reproduces this with the actual host and
adapter: valid member context → persistent context401 on focus → another401 after
Check session → **Sign out is absent**. The fictional transport also provides a
successful durable-logout response and subsequent explicit member:null context,
but the user cannot invoke that existing action from this state. The failure is
at line33, with `expected null not to be null`; the remaining attempted steps do
not run. This is a frontend reproduction, not an executed cookie/server proof.

Required correction: keep an explicit session-ending/recovery action reachable
when context cannot be verified, including after an unsuccessful sign-out. Reuse
the existing bounded logout path, disclosure that local report state is cleared,
and successful server action followed by a fresh confirmed context. Do not treat
401 as anonymous, clear only a local flag, or pretend failed revocation succeeded.
The corrected journey must reach unverified reporting without new credentials
when logout and subsequent anonymous context succeed. Repeated logout failure
must remain honestly recoverable. This is ordinary product engineering within
the existing interface; no new anonymous/authentication authority is needed.

The consequence is a committed journey obstruction, not merely button placement:
a person with a refused cookie cannot use the available unverified report path
through the product until they authenticate again or manually alter browser state.

## Measured evidence

`INPUT-VERIFICATION.json` records all15 review input SHA-256 matches to
REVIEW-INPUTS-v6.json. All13 inputs selected by root candidate06 also match that
run's archived bytes and result hashes. The independent copy's important hashes:

- MemberReport.tsx: `117c7f375c30dae71949868caab90bb276a283936e2c523fb792e4f39f8acc48`
- memberReporting.ts: `719863ffd8b21beb18a961aae686e54130ab02e14f8eaa8af0a6890b88e21ecf`
- reportSession.ts: `132c7a8e51a6c28093876e78acf6ec7ad656ba48d825a6e9491e778951066dcc`
- reportSubmission.ts: `099f640d356fa081395b77533a0d31d89d48ac93b9fd39fe08e13ad0647e3b45`
- source-only router.tsx: `4cb466d63bc29bc0156a903982e034eee3dd44fe7ac55fe21edd8c889a875275`

I independently executed the exact finite candidate configuration using cached
Node22.23.2, Vitest's explicit runner config loader, jsdom and stubbed transports.
`INDEPENDENT-RESULTS.json` and `independent-*.log`: TypeScript exit0; **48/48 carried
cases pass across5 files**. This is my execution of the root's tests, distinct from
the root's own48 and from independently authored cases.

`PROBE-RESULTS.json` and `probes-*.log`: separately authored six cases, finite
TypeScript exit0; **5pass/1fail**. Passing cases establish, within the stubbed
boundary: old pending receipt cannot reappear after confirmed session replacement;
same-session acceptance arriving during hidden pause is held until recheck; late
older context cannot override newer unverified context; malformed successful
login payload is not treated as authority; backend-valid non-space whitespace
display text receives a neutral signed-in label. The one failing case is F1.
The test list and source are preserved in the reviewer-owned frozen-web directory.

## Bounded conclusions and remaining qualification

The reviewed implementation keeps explicit null-member context separate from
HTTP failure, uses a fixed expected-scope header and null body contact, preserves
same-scope retries/receipts and disposes changed scopes. These findings support
the bounded mechanics; they do not establish server authentication, acceptance
transaction scope comparison or actual durable logout. The reviewed client code
adds no browser persistence. I did not audit all dependency/runtime writes or
claim heap erasure; node_modules is a shared dependency symlink, not a read-only
mount. All explicit review artifacts are inside client-review-two/.

The prospective router was read only. Its complete tree, native browser cookies,
back/forward cache behavior, visual quality, keyboard/AT usability, real HTTP/API/
PostgreSQL interoperability and the full oracle remain unestablished here.
New wording and reserved enactments remain prospective. No stopped backend task,
parked package, real data, service, provider or secret was accessed or advanced.
A separately hash-bound successor needs review before this refusal can be closed.

REFUSED
