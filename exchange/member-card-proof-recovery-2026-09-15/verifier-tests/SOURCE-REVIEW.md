# Independent verifier source review — 2026-09-15

**Disposition: APPROVED for this bounded source change and subsequent qualification.** I authored the independent probes, not the verifier. This is T0/off-cliff exchange preparation, not a landing approval or a runtime result. No material defect was found in the reviewed change.

Subject: `candidate01/verify.py`, SHA-256 `8c989e38be373407d01d05860c0beb74109fbe2ee85a584f02f8cd1ae6f86631`. The complete source and patch were read. Static reconstruction confirms that `verify.patch` exactly describes the difference from the frozen tenant-proof predecessor. Bindings and instruments are in `SOURCE-REVIEW-EVIDENCE.json`.

The recovery boundary is coherent:

- Lines 158–164 and 313–318 retain strict checkpoint structure: 32-byte root, integer non-boolean bounds within the exported chain, and a required token field. A null, empty or malformed token **value** cannot veto an independently valid replacement; a missing field or malformed checkpoint object still refuses the format.
- Lines 337–358 retain every same-root receipt, select only the card's actual first/last sequence, derive the digest from that actual range, and require at least one token verified against the caller's CA. Neither list order nor a valid signature over the wrong range establishes acceptance. Invalid older roots remain historical entries; they do not substitute for the current complete root.
- Canonical bytes, genesis linkage, caller-supplied head, each required card leaf and every card's complete root remain mandatory. Tenant-head coverage still follows all card checks and only supplements coverage for system events. Bundled trust material is not adopted.

Exact-range enforcement now also applies to the legacy format. Valid historical producer checkpoints already commit that range; this deliberately refuses mismatched signed ranges that the old reader could accept. It is therefore a stricter compatibility boundary, not a promise to preserve acceptance of every formerly accepted artifact. The change does not provide comprehensive shape validation for the legacy event/leaf envelope.

The frozen eight-method independent suite challenges replacement order, invalid-only receipts, genuinely signed wrong ranges, structural corruption, growing roots, canonical/chain/leaf/head/CA damage and missing tenant authority in both applicable formats. Its source remains unchanged at `43de4ce0b237815ceb0033f1d08f23b2b95d7cb8721672a7c19858550a9d509e`; the original 29-method helper/suite is untouched.

Only file reads, SHA-256, exact diff comparison and Python AST parsing were performed. No subject import, test execution, OpenSSL, database, worker or service ran. Actual baseline/candidate results, database recovery and worker scheduling remain separate evidence. Stopped after this report.
