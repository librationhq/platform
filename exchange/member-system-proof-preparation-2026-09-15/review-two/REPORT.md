# Independent source review — tenant-head proof extension

**No blocking source finding identified.** This is ordinary, bounded source
review, not runtime qualification or landing approval. I authored none of the
candidate sources and read no peer review. No candidate import/execution,
OpenSSL, database, service or test was run.

Subject: candidate01 `SOURCES.json`
`842e95db0b84c79c64c57a0de81db4fe24f089b84b335a2cc80b120500b44822`.
All 15 named hashes match. [BINDINGS.json](BINDINGS.json) records every exact
version, including the three additional authorized SQL predecessors. Candidate
anchor is `20401f27…`, verifier `71e965fc…`, exporter `5124f02a…`, and proposed SQL
`5b4dec45…`; Merkle and tenancy are unchanged.

The new commitment independently reconstructed by the verifier is domain-separated
and binds canonical tenant UUID, positive 64-bit sequence and 32-byte head hash.
The new format requires one tenant, unique event references and contiguous
sequences from one, then checks canonical bytes and hash linkage. An exact
matching tenant-head timestamp is required under the caller-supplied CA. Existing
card leaves, roots and timestamps remain required; a tenant anchor waives none.
Unknown format markers fail rather than silently selecting legacy verification.
The out-of-band head pin still determines completeness relative to an externally
known head; an unpinned result says so.

`export_card` retains the legacy format for ordinary card-only inputs. NULL-card
events require the new format; `export_tenant` explicitly selects it. Export fixes
the observed event prefix first, then restricts leaves/checkpoints to that prefix
and demands its exact tenant checkpoint. Concurrent appends can therefore produce
an older observed prefix or a refusal, not a silently selected older checkpoint
for a newer head. Producer signing likewise identifies an immutable observed head;
it does not establish latest-head freshness.

The proposed SQL references the actual unique `(tenant_id,seq)` key from 0002.
Its FORCE RLS policy uses 0001's context function, and its ALWAYS statement trigger
uses 0007's unconditional mutation refusal for UPDATE/DELETE/TRUNCATE. Source
inspection supports these declarations; actual role isolation, constraint and
replication-mode behavior remain unexecuted.

Three boundaries must remain explicit:

- The FK binds tenant/sequence, not stored hash equality or token authenticity.
  The producer reads the matching event hash; export matches it; verification
  checks the signed digest. This review establishes no SQL-only authentication.
- Whole-tenant export carries other members' event material. Session-tenant
  agreement is not individual authorization. The new helper adds no endpoint;
  caller privilege and any future distribution path require separate evidence.
- Inherited canonical envelopes omit `event_id`. Changing that metadata alone is
  not detected by the tenant-head digest; authenticated content is identified by
  tenant/sequence/hash. This extension must not imply UUID-metadata authenticity.

Stop recorded: source review complete. Root owns the finite qualification harness
and any source successor. No candidate was changed.
