# System-event proof preparation

T0/off-cliff, prospective exchange-only work. The founder's complete-platform
goal authorizes preparation; this schema and verifier change remains a reserved
safeguard enactment. No numbered migration, product file, Git state, parked
campaign package, deployment, real data or production trust root is changed.

The next member journey requires appeals without an existing card and a sealed
answer. Current own-record reads also stage card-less access events. The existing
standalone verifier refuses coverage for such events; preserving rows or folding
them is insufficient to establish an externally anchored record.

Candidate01 reuses the existing tenant hash chain and RFC-3161 signer interface.
It adds an immutable tenant-head checkpoint with a versioned, domain-separated
digest binding the tenant UUID, positive PostgreSQL bigint sequence and exact
head hash. The independent verifier recomputes that digest without importing
the producer. A new-format proof must contain one contiguous tenant chain from
genesis and a timestamp for its exact final head. Every existing per-card
leaf/root/timestamp check remains required. Tenant timestamps cover card-less
events; they cannot replace missing card evidence.

`export_card` adds the format when its tenant chain contains card-less events.
`export_tenant` also supports a tenant with no cards. Both keep the complete
observed event prefix; later evidence reads are bounded to that head. A missing
matching timestamp refuses export, rather than silently choosing an older
prefix. Export does not claim its observed head is latest: the verifier retains
the caller's independent head pin and explicit unpinned warning. Existing
card-only bundles remain readable without the new format.

These exports contain whole-tenant history and remain privileged. They are not
member-readable own-record projections. One local timestamp also establishes
neither production TSA selection nor dual-TSA, external custody or witness
qualification. Appeal content storage, accountable workflow, proofed departed
access, privacy-safe member presentation and their end-to-end acceptance remain
separate unfinished work. P0's storage package is not duplicated or inspected.

The source manifest is `candidate01/SOURCES.json`. Independent tests and reviews
live under their own review directories. Actual results, source versions and
limitations are recorded separately after execution; this document makes no
test-pass, database-apply, oracle, landing or completion claim.

The prospective verifier now passes all 29 independent methods using genuine
local RFC-3161 tokens; the preserved predecessor fails six new-contract
expectations. Ten additional PostgreSQL methods pass through the actual public
fold, candidate checkpointer, file export/read and independent verifier. They
exercise non-superuser tenant isolation, mutation refusal including replica mode,
exact-head refusal after appends and a deliberately interleaved export. The latter
uses real second-connection commits, not a general concurrency stress test.

The database run applied exactly historical 0001–0123 plus the prospective schema
and disposable role grants. All 143 named bindings and 13 loaded repository
modules remained exact. Worker 4332, its child and temporary key/scratch material
were disposed of. The complete run took 17.516 seconds. Two independent reviews
accept these bounded source/evidence claims; neither is a landing approval.
See [root evidence](EVIDENCE.json), [first final review](db-tests/FINAL-REVIEW.md)
and [second final review](review-two/DB-INSTRUMENT-FINAL.md).

Review also found a parent cancellation defect before DB execution. Its preserved
modeled regression passes 3/8 conditions on the predecessor and 8/8 on the cure;
this does not establish actual operating-system signal qualification. The initial
no-service runner did not suppress bytecode caches. A named baseline cache was
observed afterward without a recorded before-state; it was not deleted. The
executed runner is retained, future runners prohibit bytecode, and no product
source changed in that correction.

Worker integration remains explicit unfinished work: public worker.py at
77f2e680c44b70d0f89690954b5a7640f301292770f84a9d824a1f6518880aef
still anchors only cards in its chain organ. Next, wire tenant checkpoints into
that existing cycle with no repeat signing on an unchanged head and honest
unconfigured/failure states, then qualify the worker integration. This component
also does not authenticate inherited event_id metadata: the signed event identity
is tenant/sequence/hash. The member appeal workflow, storage dependency and
privacy-safe answer presentation remain owed after that integration.
