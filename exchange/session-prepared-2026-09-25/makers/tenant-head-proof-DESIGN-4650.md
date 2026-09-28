*Landed copy: 1 occurrence(s) of the build machine's account name (in home-directory or scratchpad paths) are written as `~` / `<user>` (records door 4537, B4: the account name in such a path is person-data by shape) in this copy; nothing else differs from the report the agent wrote.*

# Tenant-head proof v1 — concrete design4650, not implementation authority

Source: W1 `~/.codex/worktrees/percard-sort-door/Libration AI Platform`, clean **2e140b58cd1e5432bf1260c780740799262f2356**, tree **e2dcebb6c6c61ee819e8a638e0d8f62f0fd97bb1**. T0 design only; proposed implementation T2/proof instrument, maker ≠ ordinary checker plus distinct bypass. No source/branch/dependency edits, project imports, tests, DB/container/TSA/network calls or resource lease. Prior AC13 report and PR59 source remain preserved.

## Contract and narrow entry point

Add a **distinct tenant-checkpoint record and versioned export wrapper**. Its RFC-3161 token covers the existing genesis-rooted tenant chain through an exact head. It supplements per-card proof; it never excuses a missing/invalid card Merkle proof. NULL-card events become covered only by this new verified tenant checkpoint. All-cardless nonempty tenants are supported coherently without minting a dummy card. Empty tenants are refused.

New library producer `checkpoint_tenant(conn, *, tenant_id, sign, trusted_ca_path) -> checkpoint_id`; new exporter `export_tenant(conn, *, tenant_id, checkpoint_id) -> dict`. Both are privileged internal helpers, with explicit matching session-tenant checks, no HTTP route. `export_card` remains the legacy entry point and retains legacy shape/refusals, including failure of NULL-card coverage. No member receives a whole-tenant bundle. Worker scheduling, real signer, member identity/content/retention, full AC13 and its120-case floor remain outside this unit.

Export requires an **explicit checkpoint ID** matching the full current chain head in the export's database snapshot. If that snapshot has advanced beyond the checkpoint, refuse “tenant checkpoint does not cover the snapshot head”; do not silently truncate to a signed prefix or select a stale “latest” checkpoint. A concurrent append after the snapshot remains possible: this proves that snapshot, not a promise of latestness at verification time. The independently supplied head decides whether that snapshot is the one the skeptic expects.

## Signed bytes and wire shape

Use existing SHA-256 and existing RFC-3161/OpenSSL query/token verification, no new cryptographic primitive. Tenant digest preimage is **exactly89 bytes**:

```
ASCII("Libration:tenant-head:v1") || 0x00       # 25 bytes including NUL
|| UUID(tenant_id).bytes                         # 16 bytes, RFC UUID network order
|| uint64_be(1)                                 # 8 bytes: genesis seq_from
|| uint64_be(seq_to)                            # 8 bytes: final event seq
|| head_row_hash                                # 32 raw bytes
D = SHA256(preimage)
RFC-3161 SHA-256 messageImprint = D
```

`scope=tenant`, format version1 and algorithm are fixed by the domain string; they cannot be caller-selected digest variants. `1 <= seq_to <= 2^63-1` (Postgres bigint); bool is not an int. Tenant text must equal its canonical lowercase hyphenated UUID rendering. Wire base64 is standard padded ASCII, strict-decodable and re-encodes identically. Checkpoint ID and database creation time are lookup/audit labels, **not signed facts**. Creation time is omitted from the bundle; signed genTime comes only from the token. Same valid token/commitment under a different unsigned checkpoint ID proves the same fact, never another tenant or time.

The new top-level JSON is deliberately nested, so an old verifier looking for top-level `events` refuses it rather than ignores a new proof field:

```json
{
  "format": "libration-tenant-proof",
  "version": 1,
  "scope": "tenant",
  "tenant_id": "00000000-0000-4000-8000-0000000000c4",
  "tenant_checkpoint": {
    "checkpoint_id": "00000000-0000-4000-8000-0000000000c5",
    "seq_from": 1,
    "seq_to": 7,
    "head_row_hash": "<canonical base64 of 32 bytes>",
    "tsa1_ref": "<canonical base64 RFC-3161 token>"
  },
  "card_proof": {"events": [], "card_merkle": [], "checkpoints": []}
}
```

The arrays above show field shape, not a valid empty proof. Require exactly these wrapper/checkpoint keys and types. A version string, bool/float version or sequence, unknown/missing scope/version, extra wrapper key, duplicate JSON member, malformed UUID/base64/hash length is UNUSABLE. Reject duplicate JSON members in the **new** format at every depth; preserve legacy parse semantics. Decoder may collect duplicate-key locations while parsing, then apply that refusal only once a versioned wrapper is recognized. Never coerce before checking type.

`card_proof` contains the existing three export arrays and uses their existing event canonical bytes: sorted-key compact JSON, ensure_ascii=True, encoded UTF-8. This is the repository's specified serializer, **not a newly claimed general RFC8785/JCS implementation**. No new JSON canonicalization signs the wrapper: the fixed binary preimage signs the tenant checkpoint. Nested event/leaf/hash decoding remains the existing public wire representation. New-format event seq must be exact integers, unique contiguous1..seq_to; every event tenant must equal the wrapper tenant; nonempty hashes are32 bytes; first prev_hash must be null and later ones32 bytes. Each event's canonical/chain hash still recomputes independently.

## Verification and compatibility

Library `verify_export(..., expected_head=None, expected_tenant_id=None)` and CLI gain version dispatch; CLI adds `--tenant UUID`. **New format requires both external tenant pin and external head pin**, plus existing caller-supplied CA. Expected head is `{seq: int, row_hash: bytes32}` or CLI `--head SEQ:64_HEX`; validate exact types/ranges. Missing/malformed pin is UNUSABLE, never a self-pin from the bundle. Existing unversioned bundles retain optional head behavior and existing diagnostics. A `--tenant` supplied on a legacy bundle is refused as unsupported rather than silently ignored. No CA, issuer selection or trust material is taken from bundle fields or environment fallback.

Processing order for v1: strict wrapper/type/depth/pin checks; full nested canonical and genesis-chain checks; exact tenant/sequence/head agreement with checkpoint and external pins; existing per-card Merkle and timestamp checks for **every non-NULL card**; tenant RFC-3161 token verification over D against the pinned CA; coverage. Return GREEN only if each non-NULL card passed its old checks and every NULL-card event is within the verified1..head chain. All-cardless data uses empty card_merkle/checkpoints arrays and skips the *card* work, not canonical/chain/head/tenant timestamp work. All-cardless with nonempty card arrays is UNUSABLE. A malformed sole tenant checkpoint never falls back to card-only GREEN. All-card-only v1 still requires the tenant token and both pins.

Factor the existing verification bodies into private decoded-data cores with the legacy wrapper preserving old ordering, diagnostics and checkpoint fallback rules. The new branch must explicitly carry a successfully verified tenant-checkpoint result into coverage, not accept a caller-supplied “skip coverage” boolean or treat any legacy failure as success. Per-card loops/checks remain the same. CLI independently implements digest/validation and imports no production/verifier library; it may refactor its own parsing boundary to reuse its own decoded core. Do not invoke the legacy CLI through a temporary-file workaround. Existing tests remain unchanged except the separately authorized census remeasurements below.

Library preserves VerifyResult; CLI preserves exit0 GREEN, exit1 readable-invalid RED, exit2 UNUSABLE. New schema/input failures are unusable; chain/head/tenant mismatch and invalid signed proofs are RED at named layers. New detail states `tenant prefix1..H verified; head pinned and reached`, cards counted separately; no false “anchored card” for NULL. Caller text is escaped to one line. Legacy unversioned paths must reproduce current verdict/diagnostic bytes. Unknown version never falls back. Removing the wrapper from a mixed/all-cardless file yields the old honest COVERAGE refusal; a card-only nested proof can still be valid as a separately identified legacy proof, but makes no tenant-proof claim.

## Additive store and permission shape

Proposed next migration filename `0127_tenant_head_checkpoints.sql` **only if127 remains the next slot at implementation base**; otherwise landing hand assigns the next number without changing old migrations. Schema sketch:

```sql
CREATE TABLE spine.tenant_checkpoints (
  checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
  tenant_id uuid NOT NULL REFERENCES spine.tenants(tenant_id),
  proof_version smallint NOT NULL CHECK (proof_version = 1),
  scope text NOT NULL CHECK (scope = 'tenant'),
  seq_from bigint NOT NULL CHECK (seq_from = 1),
  seq_to bigint NOT NULL CHECK (seq_to >= seq_from),
  head_row_hash bytea NOT NULL CHECK (octet_length(head_row_hash) = 32),
  tsa1_ref text NOT NULL CHECK (length(btrim(tsa1_ref)) > 0),
  created_at timestamptz NOT NULL DEFAULT now(),
  FOREIGN KEY (tenant_id, seq_to) REFERENCES spine.events(tenant_id, seq)
);
```

Use existing events' UNIQUE(tenant_id,seq); no old-table key/migration change. The FK binds tenant and existence, not head hash equality or token validity: producer checks both; verifier independently rejects forged direct inserts. Add explicit FORCE+ENABLE RLS, tenant policy with USING and WITH CHECK current_tenant, and one statement-level BEFORE UPDATE OR DELETE OR TRUNCATE house `forbid_release_mutation()` trigger, ENABLE ALWAYS. Existing0047 DDL hardening covers both FKs; measure it, do not duplicate/downgrade it. No SECURITY DEFINER. Explicitly revoke PUBLIC privileges and inherited/default UPDATE/DELETE/TRUNCATE from spine_app on this **new table**, then grant spine_app SELECT,INSERT only. No role/login/default-privilege change; no old grants touched. This narrows0116's default UPDATE grant locally. Existing owner/superuser retains its normal powers subject to guards; no universal malicious-superuser protection is claimed.

No unique “one token per head” constraint: repeated successful calls append separate immutable checkpoint records. No exactly-once signer claim. No exported lookup field can authenticate the checkpoint independently of its signed commitment.

Producer/exporter require autocommit=True and an idle connection at entry, refusing an enclosing transaction before signing. This narrow new API avoids describing a caller's savepoint as a committed checkpoint. Producer: short read-only REPEATABLE READ transaction, guard tenant, read chain_state and matching committed event head, require nonempty head, head hash agreement and contiguous1..H event extent; release snapshot; sign D outside DB transaction; verify returned token against caller's CA using existing token verification; fresh short write transaction, guard tenant again, recheck immutable event H/hash, insert complete token+checkpoint. An appended H+1 does not invalidate a checkpoint of H. Return only after write commit. Signer/token/commit failure raises; token creation followed by DB failure may leave an unused external/local artifact but no successful stored checkpoint. No automatic retry or scheduler is added.

Exporter uses a short read-only REPEATABLE READ snapshot, matching context and checkpoint tenant, validates checkpoint H/hash equals snapshot chain_state and final event, reads **all tenant events**, old card leaves/checkpoints and exactly the selected tenant checkpoint. No filtering to a member/card or trimming to H. Snapshot consistency prevents separately read current head and older rows from being combined. Independent verifier still recomputes all hashes and refuses corrupted store state. Caller must obtain expected tenant/head independently; neither helper supplies an authoritative pin automatically.

## Exact proposed paths and metadata

Core: `packages/spine/store/anchor.py`; `packages/spine/proof/export.py`; `packages/spine/proof/verify.py`; `verifier/verify_libration_export.py`; `verifier/EXPORT_FORMAT.md`; the one additive migration. New tests: `packages/spine/tests/test_tenant_head_proof.py` (real store/role/sign/export/CLI) and `packages/spine/tests/test_tenant_head_format.py` (independent exact vectors/parser/mutations). No new shared implementation helper imported by the public CLI. Generated `ARCHITECTURE_MAP.md` only through its unchanged generator.

Separately disclosed instrumentation metadata: `packages/spine/tests/test_migrations.py` and `packages/spine/tests/test_tenant_coherence.py` exact census/docstring/annotation updates only. Parent explicitly permits proposing these remeasurements, preserving every negative predicate. Predictions, **not measurements**: ALWAYS source67→68, RLS source56→57, governed FK35→36, internal RI348→356 (two FKs ×4); noninternal spine ALWAYS62→63, RLS tables52→53. Recompute raw/source/distinct/live counts rather than assume these. No dynamic syntax to evade a scanner. Old negative test bodies/assertion relationships remain, only measured exact totals and their dated explanations move.

CLI is one of14 Stage1 bindings: `tools/stranger_sources.json` requires one separately reviewed exact CLI hash update after final freeze; other13 hashes, reviewed-base semantics and six required selectors remain. This is source-binding maintenance, not Stage1 execution/admission. Thus proposed total is13 paths (six core, two new tests, map, two census files, binding file =12; **correction: twelve paths**). Records/register/revert drafts remain scratch for parent, not additional maker-owned canon. No sealed file, existing acceptance negative, route, member data or real credential changes are authorized by this design.

## Witness-first contract and bounded cases

First commit defines independent v1 bytes/vectors and the new desired round trip while production remains exactbase. Keep two distinct baselines: a real mixed chain's existing legacy COVERAGE refusal is **correct and stays a passing negative**; a preconstructed correctly signed v1 wrapper is rejected/unsupported by the old public CLI (no top-level events), and the desired v1 acceptance assertion is genuinely red before implementation. Capture actual outputs; a missing function/import alone is insufficient. The new producer end-to-end case becomes executable with its implementation. No frozen prior helper is silently edited to manufacture baseline behavior.

| Family | Meaningful later cases/controls |
|---|---|
| Positive | Mixed card+NULL chain, all-cardless, all-card-only v1; old legacy green; exact independent digest vector; separate published CLI agrees with library. |
| Domain and trust | Substitute card token as tenant token; different tenant token/CA; modified version/scope/range/head; no trust-by-bundle; genuine local token positive beside each signature family. |
| Completeness | Drop middle/tail; append beyond checkpoint; seq gap/duplicate/bool; rechain altered payload/actor; wrong external tenant/head; old NULL coverage refusal conserved. |
| Per-card conservation | Valid tenant proof cannot rescue missing leaf, wrong root, missing card timestamp or bad card token; old malformed-checkpoint fallback/diagnostics unchanged. |
| Parsing | Unknown/missing version, wrong exact JSON types, duplicate keys, extra wrapper fields, depth, hash/base64 lengths, malformed/missing pins; no traceback or injected verdict line. |
| Store/roles | Owner and spine_app normal insert/read; wrong/missing tenant; app cannot update/delete/truncate; owner origin/replica named immutability refusals; actual composite FK refusals; no old grant change. |
| Boundaries | Signer raises/invalid token; committed snapshot followed by append; concurrent two checkpoints; actual DB commit refusal after real signing; exporter snapshot versus append; no successful return/durable row on failed commit. |

Use fictional DB and existing local RFC-3161 fixture only, independently constructed mutation bytes, isolated owned resources with exact closure, and separate-process CLI. No seed padding or fullAC13 claim. Ordinary and distinct bypass review must test downgrade/domain confusion, uncovered tail, cross-tenant and nested-transaction limits. Draft register identifies version, signed bytes, negative obligations and local-authority ceiling; revert is additive code disablement leaving immutable records and old migrations/history intact, never deleting checkpoints to make a test green.

No consequential new member promise is selected. Proof-format engineering is delegated under100 and instrument64/89; external authority/head custody, real use, identity and retention remain held. Design awaits independent review and an exact implementation brief. W1 stays clean2e140; no background work/resources.

**Dispatch precision at final review:** recognition is triggered by the presence of **any** reserved wrapper key (`format`, `version`, `scope`, `tenant_id`, `tenant_checkpoint`, `card_proof`), not only a correct format string. Once triggered, require the exact whole wrapper or return UNUSABLE; never fall back to unversioned verification. A legacy object without those keys follows the unchanged legacy path. This closes a missing/unknown-version object carrying extra top-level legacy arrays. The official legacy exporter emits only events/card_merkle/checkpoints; no new wrapper key was part of that contract.

**Source-read qualification:** the census changes above are predictions awaiting real measurement. A guessed0051 filename was absent during a read; the actual0047 hardening function and0035 event-trigger precedent, as described by0047, are the basis for the FK proposal. No substitute migration syntax was executed. The apparent13-path arithmetic is corrected inline to12; this is a design path budget, not a committed diff. Prior report's source snapshots are reused by exact identity; added compact companions pin the additional schema/role/census sources.
