*Landed copy: 2 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Tenant-head proof v1 — complete r2 design4650

**Design only; no implementation authority.** T0 source/design work; the proposed implementation is a T2 proof instrument requiring maker, independent ordinary and distinct bypass review. No source/branch/dependency changes, project imports, tests, DB/container/TSA/network calls or resource lease. W1 remains clean **2e140b58cd1e5432bf1260c780740799262f2356**. No member identity, appeal-content/retention, real authority, external head custody or admission promise is selected.

## Basis and correction ledger

S = `/private/tmp/claude-501/-Users-<user>/546409d0-03c1-4a0a-b71d-91c0cc884eb7/scratchpad`; W1 = `~/.codex/worktrees/percard-sort-door/Libration AI Platform`; companions are `S/makers/tenant-head-proof-DESIGN-CURE-4650-artifacts` (A).

Original design `S/makers/tenant-head-proof-DESIGN-4650.md` remains17,996 bytes, SHA256 **6aa4c7350a63440867fa58d913c9eea61dea8ae15ae1d578ab3621f98509a03e**. I read the complete independent review `S/doors/tenant-head-proof-DESIGN-REVIEW-4651.md`,11,940 bytes. Neither was overwritten. R2 accepts all three corrections: (1) capture CA bytes before signer, exact query/response and nonce/imprint semantics; (2) exclusive connection ownership and post-callback boundary rechecks; (3) acknowledged-commit versus unknown-commit distinction. It also resolves raw parsing and alternate-checkpoint fallback explicitly below. No reviewer result is presented as runtime evidence.

Read-only comparison to exact R10 **25b48aef2bdf9ff39e5f97ef9dab211c354ff136**, tree **15bb061cb1a7ac63765df02cffec658fdf252f5b**: all13 inspected proof/worker/test/binding files and all126 migrations are byte-identical to2e140; all14 source hashes match their actual R10 files, and six required selectors are unchanged. A/R10-comparison.json retains all139 comparisons. A/R10-seam-diff.patch is empty. The full inter-tree numstat has seven changed paths: generated map plus Stage2/namespace source/docs/tests. These do not alter the inspected proof seams; the map must later be generated from the actual implementation base. R10's ordinary review/full-oracle status is not established here. No checkout switch occurred.

Load-bearing R10 source: anchor.py:62–161 (request/reply APIs); worker.py:2137–2185 (CA custody); test_worker_seams.py:256–264 (same-digest, different-query nonce refusal); proof/verify.py:325–555 and public verifier:374–658 (legacy verification); export.py:69–137 (full chain);0002/0006/0047/0116 (schema, immutability, RI hardening, roles). Complete critical snapshots and exact identities are in A. Existing ordinary/instrument authority is100/64/89; all external, sealed and member-promise holds remain.

## Format and exact signed bytes

Add a separate tenant-checkpoint record and nested versioned export. It supplements, never replaces, every non-NULL card's existing Merkle/timestamp obligations. NULL-card events require a verified tenant checkpoint. Nonempty all-cardless tenants are supported without dummy cards; empty tenants refuse.

```
P = ASCII("Libration:tenant-head:v1") || 0x00  # 25 bytes including NUL
    || UUID(tenant_id).bytes                   # 16 network-order bytes
    || uint64_be(1)                           # 8 bytes, genesis seq_from
    || uint64_be(H)                           # 8 bytes, seq_to
    || head_row_hash                          # 32 raw bytes
len(P) = 89; D = SHA256(P)
q = make_query(D)                             # openssl -digest D.hex() -sha256
r = sign(q)                                  # immutable bytes: DER TimeStampResp
```

No `-data`, double hashing or `sign(D)`. Scope/version/algorithm are fixed by the domain. Require canonical lowercase hyphenated tenant UUID, `seq_from=1`, exact-int `1<=H<=2^63-1` (bool refused), hash32. This reuses SHA256/RFC3161, not a new algorithm.

Wire object:

```json
{
  "format":"libration-tenant-proof", "version":1, "scope":"tenant",
  "tenant_id":"00000000-0000-4000-8000-0000000000c4",
  "tenant_checkpoint":{
    "checkpoint_id":"00000000-0000-4000-8000-0000000000c5",
    "seq_from":1, "seq_to":7,
    "head_row_hash":"<canonical base64 of32 bytes>",
    "tsa1_ref":"<canonical base64 DER TimeStampResp>"
  },
  "card_proof":{"events":[], "card_merkle":[], "checkpoints":[]}
}
```

Empty arrays illustrate shape, not a valid empty proof. Require exactly those wrapper/checkpoint keys and exactly three array keys inside card_proof. Checkpoint UUID is an unsigned lookup label; swapping it does not prove a new fact. Database creation time is omitted; signed genTime comes only from the validated response. No bundle field supplies trust. The response is retained whole in tsa1_ref: existing OpenSSL uses `-in` without `-token_in`, so a bare TimeStampToken is the wrong contract despite historical variable/docstring names.

## Producer trust and connection contract

New `checkpoint_tenant(conn, *, tenant_id, sign, trusted_ca_path) -> checkpoint_id` is an internal privileged helper, not HTTP. Require **exclusive caller-granted ownership for the full call**, live connection, autocommit=True and transaction status IDLE. Refuse an enclosing transaction before any signer call. Callback must not use the connection; boundary checks detect persistent violations but do not sandbox arbitrary in-process code or undo its unrelated side effects.

Read CA bytes **once before calling sign** into an immutable bytes pin; unreadable pin refuses before sign. Never reopen the caller path or trust signer.pin/bundle/authority-directory content after callback. Construct a private temporary CA file from captured bytes for verification, preferably after callback; no authority selection from that temporary filename. A signer replacing the original CA file with a foreign CA cannot authorize its own response.

Short read-only REPEATABLE READ snapshot: assert matching session tenant; read chain_state and immutable event head; require nonempty, matching hash, contiguous1..H extent. End snapshot before signing. Build immutable q, obtain immutable DER response r. **Immediately after sign**, recheck connection live/IDLE/autocommit; refuse changed state without commit/rollback of caller work. Verify `verify_reply(q,r,pinned_copy)` against original request, including its nonce; separately apply existing `token_refusal(r,D,pinned_copy)` SHA256-imprint/D semantics. Both must pass. A response to a fresh different query for the same D is insufficient for the original request.

Recheck live/IDLE/autocommit **again after verification, immediately before write**. Begin fresh write transaction, reapply session-tenant guard, recheck immutable event H/hash, insert complete checkpoint+response. Return only after acknowledged COMMIT. H+1 appended while signing leaves a valid checkpoint of H. Callback exceptions or state changes do not justify cleanup of someone else's transaction. No automatic retries or exactly-once signer claim.

Known server rejection plus confirmed transaction rollback can establish this helper's attempted checkpoint did not persist. Lost COMMIT acknowledgement is **uncertain**: the immutable row may exist despite an exception. Retain attempted checkpoint UUID in the uncertain outcome; never guess absence or retry. A later privileged reconciliation is outside this unit. The helper promises no successful return without acknowledgement, not “nothing was written whenever an exception occurred.” Multiple successful calls for one head may create multiple immutable rows.

Producer/library use existing strict native verification. Public CLI retains its existing narrowly triggered ESS-certificate-id CMS fallback, checking signature/chain and exact SHA256 imprint equality, not arbitrary fallback after any failure. Offline verification checks D and trust **without the original query nonce**; request/response validation is the producer's separate obligation. Local fixture equivalence is measurable; universal library/CLI equivalence for real tokens and real signer qualification are not claimed.

## Export, parsing and verification

New `export_tenant(conn, *, tenant_id, checkpoint_id) -> dict` also requires exclusive ownership, live idle/autocommit entry and a read-only REPEATABLE READ snapshot. Explicit selected checkpoint must belong to session tenant and equal that snapshot's full chain head/hash. Read **all** tenant events, old card arrays and the selected tenant checkpoint within that snapshot. If head advanced beyond checkpoint, refuse; do not truncate to H or guess which checkpoint is latest. An append after snapshot does not change the exported snapshot; external pins decide whether it is the expected one. No member/card filter, member response or new HTTP route. `export_card` remains legacy.

Library `verify_export` gains optional expected_tenant_id beside expected_head; CLI adds `--tenant`. V1 requires independently obtained tenant, head `{seq:int,row_hash:bytes32}` / `--head SEQ:64_HEX`, and caller CA. Missing/malformed pins are UNUSABLE. Legacy retains optional head; `--tenant` on legacy refuses unsupported use rather than ignoring a pin. A trusted timestamp commits bytes, not their human truth, membership, entitlement or perpetual latestness.

**Raw entry:** any occurrence of a reserved top-level key (`format`,`version`,`scope`,`tenant_id`,`tenant_checkpoint`,`card_proof`) triggers strict v1 parsing, even with a wrong value or duplicate. Unknown/missing version never falls back. Official three-array legacy exports and incumbent legacy test diagnostics remain; formerly tolerated extra-key objects containing reserved names are intentionally narrowed.

Before recursive JSON decoding/canonicalization, apply an iterative lexical depth guard (existing100 container limit, top object depth1), respecting strings/escapes. Parse into pair-preserving objects so key occurrences are not lost. Inspect top-level keys for dispatch; for v1 reject duplicates at **every depth**, then iteratively materialize dictionaries. Legacy preserves last-key-wins semantics. Catch decode/hook/recursion failures as single-line UNUSABLE; malformed JSON is never a traceback. Decoded-dict library calls enforce depth/shape/types but **cannot detect duplicates already discarded upstream**. Only the raw entry points claim duplicate detection. Keep existing depth diagnostic and test its boundary, braces inside strings, escaped quotes and hook failures.

New strict rules apply to wrapper, tenant checkpoint, pins and events: exact types; canonical UUID/base64; head/hash lengths; exact integer contiguous unique1..H sequence; one tenant; null genesis prev_hash,32-byte later links. Event canonical bytes retain sorted compact ensure_ascii JSON/UTF8, **not a new RFC8785 JCS claim**. Recompute canonical and full genesis chain, compare checkpoint/head and both pins.

Nested **per-card candidate** rules remain existing: no blanket exact-type/base64 prepass over all card checkpoints. Retain row-by-row `_defect`/decode behavior, unreadable-root candidate handling, named malformed diagnostics and valid-alternative fallback. A bad alternate card checkpoint beside a valid one cannot globally fail merely because v1 is wrapped around it. Existing card leaf/type and no-valid-candidate refusals remain. Raw duplicate keys are a distinct v1 syntax refusal even in an alternate candidate.

Private decoded cores may factor old loops, with legacy wrapper preserving its behavior. V1 then verifies every non-NULL card's old Merkle/timestamp obligations, verifies the tenant response over D, and applies coverage. No caller “skip coverage” flag or catch-and-promote of a legacy failure. No tenant proof rescues a bad card. All-cardless uses empty old card arrays and skips only card work; nonempty arrays there are UNUSABLE. Every v1, including card-only, requires the tenant proof. Removing a mixed/cardless wrapper retains legacy COVERAGE refusal; stripped card-only data may be a legitimate **legacy** proof but cannot claim tenant proof. Old verifiers reject intact v1 because top-level events is absent.

UNUSABLE/CLI2: malformed schema/version/types/extent (seq_from not1, invalid/gapped/duplicate seq or H mismatch in counts), raw parser failures, malformed/missing pins. RED/CLI1: well-formed tenant/head pin disagreement, canonical/hash linkage failure, missing/invalid required card proof or false tenant timestamp. GREEN/CLI0 only after all checks. New messages name the layer with escaped one-line caller values; existing per-card diagnostic continuation lines remain individually safe. State tenant prefix1..H and pinned head; count cards separately. No “anchored card” claim for NULL events.

## Store and twelve-path scope

One new migration, numbered127 only if still the next implementation-base slot:

```sql
CREATE TABLE spine.tenant_checkpoints (
 checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
 tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
 proof_version smallint NOT NULL CHECK(proof_version=1),
 scope text NOT NULL CHECK(scope='tenant'),
 seq_from bigint NOT NULL CHECK(seq_from=1),
 seq_to bigint NOT NULL CHECK(seq_to>=seq_from),
 head_row_hash bytea NOT NULL CHECK(octet_length(head_row_hash)=32),
 tsa1_ref text NOT NULL CHECK(length(btrim(tsa1_ref))>0),
 created_at timestamptz NOT NULL DEFAULT now(),
 FOREIGN KEY(tenant_id,seq_to) REFERENCES spine.events(tenant_id,seq)
);
```

Use existing UNIQUE(tenant_id,seq), no old schema/key edit. ENABLE+FORCE RLS and tenant USING/WITH CHECK; one statement BEFORE UPDATE OR DELETE OR TRUNCATE trigger using house forbid_release_mutation, ENABLE ALWAYS.0047's DDL hardening governs both FKs and must be measured. Explicit new-table PUBLIC revoke; remove inherited/default spine_app UPDATE/DELETE/TRUNCATE and grant SELECT,INSERT only. No role/login/default/old-table grants change or SECURITY DEFINER. FKs prove tenant/existence, not hash/token validity; direct INSERT is not proof authority. No malicious-superuser guarantee.

Exactly12 proposed paths: store/anchor.py; proof/export.py; proof/verify.py; public verifier script; EXPORT_FORMAT.md; new migration; new tests/test_tenant_head_proof.py and test_tenant_head_format.py; generated ARCHITECTURE_MAP.md; test_migrations.py; test_tenant_coherence.py; tools/stranger_sources.json. Paths resolve under existing packages/spine or verifier directories as in r1/source index. CLI independently implements digest/parser/verification, importing no project verifier/producer. No helper path or incumbent acceptance-negative edit is implicitly added.

The two old test files change **only** exact measured census totals and dated explanations, preserving every negative predicate. Predictions remain unmeasured: ALWAYS source67→68, RLS56→57, governed FK35→36, internal RI348→356, noninternal spine ALWAYS62→63, RLS tables52→53. Recompute raw/source/distinct/live counts; no scanner evasion. Rebind exactly final CLI hash among14 Stage1 files; preserve other13 hashes, reviewed-base semantics and six IDs. A binding update is not replay/admission.

## Later witness-first contract and review

Commit independent format/digest vectors and signed-wrapper acceptance witness before production. Real mixed chain's old COVERAGE refusal remains a passing negative. A correctly locally signed v1 wrapper is unsupported by the old public CLI: retain that actual acceptance red, not merely a missing import. Then run new checkpoint→export→file→separate CLI with externally pinned public inputs. Current task ran none.

| Family | Required bounded witnesses and controls |
|---|---|
| Positive/legacy | Mixed, cardless, card-only v1; exact independently computed digest; official legacy green/NULL refusal; valid alternate card checkpoint beside malformed one retains diagnostics. |
| Trust/request | CA path replaced by signer plus valid foreign reply refuses; correct pinned reply passes; second query/same D response fails original nonce but validates its own query; wrong imprint/algorithm/CA, bare token vs response, card token substituted as tenant proof. |
| Connection | Entry non-idle/autocommit false refuses before callback; signer leaves transaction open, changes autocommit or closes connection; verify no helper commit/rollback of caller work; post-verification recheck. |
| Commit | Deterministic real DB deferred commit rejection with separate-connection absence; separately a labeled acknowledgement-loss simulation over an actual committed row, raised uncertain result and durable-row readback. Never label the latter a natural network fault. |
| Concurrency | Append while signing preserves prefix checkpoint; exporter refuses later snapshot tail; snapshot read versus append remains consistent; concurrent checkpoints may both persist; signer/token failures do not attempt helper insertion. |
| Integrity | Wrong tenant/head, middle/tail omission, added tail, rechain payload/actor; valid tenant token cannot rescue bad leaf/root/card timestamp; malformed sole tenant proof never falls back. |
| Syntax | Reserved-key+legacy-array hybrids; duplicates top/deep; bool/float/range/base64; depth/string escapes; missing pins; diagnostics injection; decoded API duplicate limitation explicitly tested/documented. |
| Store | Owner/app isolation and legitimate writes; origin/replica FK and named immutability refusals; app grants, no old grant change; actual schema census. |

Mutations are independently constructed, not derived from producer expected output; report semantic cases separately from methods/reseeds. Preserve legacy ESS fallback distinction rather than demand universal token parity. Known rollback and uncertain commit cases must retain their different outcomes. Proposed register names v1 bytes, local-authority ceiling, parser/coverage obligations and independent doors; additive revert disables new production/verifier path while preserving immutable records, migrations, old-format behavior and historical evidence. No checkpoint deletion to manufacture green.

Design awaits independent r2 check and a separately scoped implementation dispatch/resource lease. W1 remains clean2e140, with no resources or background work.
