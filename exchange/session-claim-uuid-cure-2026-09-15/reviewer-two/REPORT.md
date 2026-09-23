# Independent review TWO — signed session UUID SQL parameter

2026-09-15. T0/off-cliff exchange-only. **APPROVED for the exact two-target incremental delta. No material defect found.** I authored neither changed target. My adopted regression in the unchanged tenant/session parent is outside this approval; neither that parent nor all selected60 implementations receive a new approval here. No peer review was consulted.

| Subject | SHA-256 |
| --- | --- |
| source-manifest.json | `3d892b17e7840cd252c744a29bfb51bf85dfb848a88d06c527da18415a3e1e7a` |
| Two-target candidate.patch | `4ed9afab41eb42c5ef5d3f06f1835433375643440482cebcbd9554062dea1048` |
| session.py | `a86afabb8fbb746cfa6b8df2012096364afdbf1c25b8948ae03ab61c027c7cff` |
| test_session_claim_uuid.py | `c6f5fa0a53a67dc0390b9ebc2d147418b5671a63dddb8d7d32534014461c558f` |

The actual change is limited to canonicalizing the operator-ID SQL parameter in `_read_operator`, after the existing owned-transaction assertion. Existing public/private callers verify the signed cookie and validate its operator UUID and exact tenant claim first. Normalization preserves the UUID's meaning; it does not rewrite or re-sign the claim. All predicates, active-seat checks, selected identity fields, signatures, tenant comparison, IdP/password paths and exception handling are unchanged. There is no new strict JSON-claim schema: the previous claim-to-string coercion remains.

I independently ran **four methods: four passed, zero failures/errors/skips**, 15.3422 seconds including runner cleanup. Three are new counterexamples/controls; the fourth is an explicitly reused maintained database-fault test. Existing fixture/setup helpers are reused.

- Two further Python-accepted forms—a compound URN with braces and uppercase digits/letters, and a UUID using fullwidth numeric characters—both produce actual raw PostgreSQL22P02. The exact signed values now resolve through public and private readers to the same complete actor as a canonical claim. The signed payload retains its original spelling. The private connection returns IDLE with empty tenant and owner markers. This is observed parser-boundary behavior, not an unsigned-cookie bypass or a production-login failure.
- Replacing a signed URN's payload with its equivalent canonical UUID while retaining the old signature returns401 before checkout. A properly signed tenant URN also returns401 before checkout. The original signed operator URN remains usable. Operator normalization therefore does not become pre-signature or tenant normalization.
- Replacing the current seat's UUID while retaining its handle makes the old signed UUID refuse through both readers. Only a fresh claim for the replacement UUID resolves. Restoring the original UUID restores its claim. No handle-based identity transfer was observed.
- The maintained test produces actual SQLSTATE42703 through both readers, asserts the database exception rather than401, and then resolves normally after the test fault is removed. There is no new broad catch in the runtime.

The actual fixture login had both `current_user` and `session_user` equal to `spine_app`, NOSUPERUSER/NOBYPASSRLS. The fictional login configuration exists only in the disposable database. All281 finite recorded inputs remained unchanged. Assigned worker4319/localhost9820 used the existing pinned PG18 image, no pull, 1GiB/2CPU/256PIDs, and label-checked removal with volumes. Its absence is recorded. No other worker was touched.

Exact custody checks verified60 selected hashes and58 unchanged parent targets, compiled57 Python files, and reconstructed both the two-target patch and one-target runtime patch with zero fuzz/offset and exact result hashes. Removing just the canonical assignment and restoring the prior SQL argument makes the complete production AST identical to its predecessor. All32 FREEZE bindings were hash-verified. The new test module was read in full; ordinary module discovery finds14 unique locally defined cases, and the two existing collection/lifecycle checks pass when restricted to this one named module. My four executed methods are not the maker's14-case run and are not presented as its independent replay.

**Copy/authority:** no production string literal or exception handler changes. The flat401 remains the existing refusal for an unwitnessable signed claim. Actual infrastructure faults remain faults. Therefore no new product wording requires D10 classification or enactment in this delta. No tenant, seat or acting permission is granted.

Evidence under this reviewer directory:

| Artifact | SHA-256 |
| --- | --- |
| probes.py | `5e92bde38f743bae00490d8cf2a04a07a9b030b94d458c031f89972c44d20258` |
| actual01/results.json | `a6fbf1e3c9b1db15357fa2040144458b151187bab8d1b8799a41d59171651e0e` |
| discovery.json | `58a5b98f13b7be1a50cc4434b147998520ea162c0026674483be1e9acc8b8d9d` |
| source-verification.json | `2fcb6a6396d20592f159a5221aa875d40746a4cbfadf5977ad3e8d4a608cb30d` |

This is historical127 fictional component evidence. It does not qualify real IdP/provider/browser behavior, current migration composition, server transaction pooling, full role/tenant authorization or every possible signed claim schema. The separate Dispatch late-refusal expiry issue, strict wire/event P0, connection-loss work and all founder-reserved/parked boundaries remain outside this cure. No full oracle, product/canon/Git change, door, enactment or landing followed.

Bounded two-target approval only.
