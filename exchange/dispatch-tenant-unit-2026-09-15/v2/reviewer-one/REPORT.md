# Dispatch successor — independent runtime recheck

**P1 CLOSED on these exact successor bytes; bounded runtime cure APPROVED. This is not whole-delta maker-of-none approval.** I authored the two regression methods and wait helper adopted by this candidate, but none of its runtime change. Two other nonauthor whole-delta reviews remain required. The original REFUSED report (SHA `0672672d54be6ba686d39f9a6e596bb8ccf2aa63725186ddb47203f959d9f205`) and all initial candidate/parent failures remain unchanged.

## Subject and verification

- README `9572e463ef4f8723f941b43be22538f96e3cef09a8663cfea8445068d6af2208`.
- Selected60 source manifest `351f462cc96b4f2ad8d3a42a9cbc40fa52999717b52c4a464967216d47c62112`.
- Two-target successor patch `08efbcbdfac4bf8935b45e41c527749691f35762050d61d8789f54a5001b9aab`.
- Cumulative three-target patch `02ecc49720aaaa5867f308e653bb51202a83ed4359cf9fdd5dff4f648b8ee62c`.
- Evidence manifest `c4bfa537baaf8d02e754748b691e8c97f68111eef3bb6018479f9914115f6b98`; all19 named bindings verified, not counted as independent execution.
- Actual API source `0dda96a912782e267fd7c38abddd01693c4153fcf83f21a0a2934fd4904399e1`; ordinary regression source `6562169e3bc6228f7085e1fe1f92a1d66d2fd332cf2d3e62b46540cf0aeac078`.

All60 selected sources, parent and originals match. Both patches actually reconstruct exact bytes with zero fuzz/offset;57 selected Python sources compile. AST comparison establishes that production differs only by the narrow inner mapped-exception handler: its try body and all other functions/statements remain unchanged. All old transaction-test methods remain identical, and the adopted two tests plus `_after_wait` are AST-identical to my frozen source. The unchanged21-method dispatcher fixture remains intact. Ordinary discovery finds26 unique cases, and the two existing lifecycle/collection methods pass over exactly those two named test files. No full scanner or oracle ran.

## Original finding recheck and neighboring controls

The handler now catches LookupError/PermissionError/ValueError while the owned transaction and its locks still exist, invokes the existing session guard on that same connection, then reraises for rollback and outer mapping. Thus an expired/disabled session's401 replaces the target refusal before its details escape. It adds no second simultaneous checkout. Database errors outside these mapped Python exception types keep their existing propagation; the outer owner still covers COMMIT. The original successful-path actor/target comparison is unchanged. This is coherent for the measured domain-refusal paths, not a claim that arbitrary failed SQL leaves a usable transaction or every endpoint is covered.

I imported and ran the **unchanged original probe file**, SHA `223911ea5b8cd5d4e18a4e1501d235bf9f20b4d19aa3cda9ede8f506751a2bcb`, against the new frozen overlay. This differs from merely running the maker's adopted copies. The focused PostgreSQL run executed **6/6 methods**,0 failures/errors,46.51s:

- Original expired page preparation/final and other-seat assignment cases now return the existing flat401 after the actual page/card waits. Token verification is observed twice: initially valid, then invalid after controlled expiry. Valid-session controls remain409/403.
- A new deleted-page wait gives valid-session flat404 and expired-session401, with no target ID in either body and no acknowledgment event.
- A new directory-disable case keeps the cookie valid through both verifications but disables the actual operator while the request waits. It returns401 from the fresh directory read, with no target details.
- The original post-store owner-corruption control still rolls back page/event and returns409, then permits one successful acknowledgment. The maintained exact deferred `fictional_assignment_deferred`23514 remains500 with zero assignment/event, and recovery commits once on the same one-slot pool.

The rejected HTTP requests recorded no action. Page-conflict and disabled-seat fixtures retain exactly the legitimate blocking performer's one acknowledgment event; the refusal added none. Assignment events/state remain unchanged on refusal. The deleted-page case has zero acknowledgment events. Controlled token time is test instrumentation; actual PostgreSQL waits were observed against the exact blocker backend. No provider/outward page was sent.

`pg01/results.json` SHA `1d684afc55638751bc2107f34c65811f6ee35dd5ace790a0e63922a80afd961b` records the outcomes; `source-check.json` SHA `d908e7ef8f8f3bd090ad745897ed2f53261b0cc30d9a6f9171ede1d75df9581d` records the exact source checks. Prior passing counts are not added to this run as unique journeys.

## Copy, independence and remaining scope

No new phrase, business meaning or permission is introduced. The existing flat session401 and valid-session403/404/409 wording retain their factual meaning. Prior routine D10 classification of the unchanged transaction diagnostics does not enact D10 or authorize consequential copy. I read no current peer final report; my adopted-test authorship explicitly disqualifies this report from whole-delta maker-of-none counting.

Python3.12.14 and cached PG18.6 image `sha256:2ba9ca5f2e7daa0f0e7723cba1ee9167bab54efd3640516a44ac1a928dd67e7a` ran127 historical migrations on owned worker4317/loopback9818, capped1GiB/2CPU/256PIDs with no pull. All three class fixtures were label-checked (`dispatch-tenant-v2-review-one-20260915-4317`), removed with volumes, and final worker absence verified. All283 recorded inputs remain unchanged. App-role client-pool tests use SET ROLE spine_app; they do not qualify deployed app-login custody or a server transaction proxy.

Other API/worker units, complete role/zone/shield/officer authorization, current migration/P0 integration, the separate signed-UUID cure and strict wire/event debt, providers/IdP, later compositions, full oracle/adversarial qualification and landing remain open. Only this owned review folder, temporary reconstruction storage and the cleaned fictional fixture were used. No product/canon/Git, protected/parked, settings or provider changes occurred.

The original P1 is resolved on this exact runtime. Whole-delta acceptance and landing do not follow from this disposition.
