*Saved by the orchestrator from investigator 4753 (TH-1 plan)'s own hand-back call in its transcript, byte for byte (the harness's standing instruction to sub-agents refuses a report file, and the agent did not route around that). Nothing is changed; the two-space indentation the harness adds when it DISPLAYS a hand-back is not in the text the agent wrote. This is hand-back 1 of 1 in that transcript.*

# PLAN — TH-1: a proof over the whole campus chain, so a record with no card is covered (investigator 4753; ruling 158)

## Basis

**Tips read.** `origin/main` = `aec4670ba83f7613a85f83a33628e2034ffa5c3e` (my detached scratch worktree, since removed). `claude/r17-integration` = `d3c31be4c45adb9e415cb00cef0437f7988480dd`, read through `git show`/`git grep` against the object store W2 (no worktree). The records checkout C was read at `83721028b`. Where r17 moved a line I use, I give both lines. r17 does not touch `proof/*`, `store/anchor.py`, `verifier/*`, `test_governed_handoff.py` or `test_terminal_organ.py` (`git diff --stat aec4670b d3c31be4`). It does move `worker.py`, the three census tests and one bound digest (journey 1).

**Effort.** My definition pins extra-high; the founder asked for high. I ran as defined.

**Measured, in my own container `spine-intake-test-pg-4753` (worker 4753), at main.** Scripts and logs are in `<S>/4753/`.
- `drive_th1.log`, a campus with one card first:
  - `CONTROL verifier head pinned exit 0` / `GREEN: 1 anchored card(s); all 1 events covered and verified against your CA bundle(s) (head pinned and reached)`.
  - After a named human ratifies the handoff (card-free, seq 2): `CARDFREE verifier head pinned exit 1` / `RED [coverage]: event seq 2 rides under no verified checkpoint`.
  - `Ran 1 test in 16.921s`.
- `drive_f.log`, the fixture this plan's witnesses use:
  - Chain: ratify at seq 1, then a member report (card A) at seq 2, then revoke at seq 3.
  - Route export keys: `['card_merkle', 'checkpoints', 'events']`.
  - Published CLI, head pinned: `F CLI exit 1` / `RED [coverage]: event seq 1 rides under no verified checkpoint`.
  - Library: `F LIB False coverage` / `event seq 1 (card None) is covered by no verified checkpoint — it cannot ride inside a green proof`.
  - The two verifiers print the identical `anchored: card …` line after the first line.
- `drive_f.log` T, a second campus with a ratification and a card at the terminal's gate:
  - `T beat2 … 'terminal': {'resolved': 0, 'returned': 0, 'held': [{… 'layer': 'coverage', …}]}` and `T card base resolved_pending_proof`.
  - `Ran 2 tests in 17.793s`.
- `shards.py`:
  - My copy of `partition` equals the real one at main (153 modules).
  - At `d3c31be4`, the name `test_whole_chain_proof` lands in shard 2 and moves 2 modules: `test_worker_seams` 2→3 and `test_writer_order` 3→4. It does the same at `aec4670b`.
  - Rejected names: `test_chain_proof` moves 134 modules; `test_proof_chain` already exists.
- Python arithmetic:
  - Tag `b"Libration:chain-head:v1\x00"` = 24 bytes; chain preimage = 80 bytes; card preimage = 48 bytes.
  - `uuid.UUID(t).bytes == bytes.fromhex(t.replace('-',''))` is True.
  - 86400/30 = 2880, 2×2880 = 5760, 86400/300 = 288.
- Pins read at r17:
  - `test_migrations.py:1731` **106** and `:1737` **64**.
  - `test_tenant_coherence.py:285` **53** and `:387` **456**.
  - `test_access_matrix.py:254` **85**.
  - `INSERT_ONLY_TABLES` = **23** names (counted by `ast`), `spine.chain_checkpoints` not among them.
- Bound digests: `verifier/verify_libration_export.py` = `8efda8b7…` and `test_third_party_verifier.py` = `82314367…`, at main by `shasum` and at r17 by `git show | shasum`. Both equal `tools/stranger_sources.json`.

**Where the unit brief differs from the bytes:**
1. **The brief's list of records with no card is incomplete.** The page lane already seals card-free rows on main, with payload `scope: "system"`:
   - `page.sent` (`packages/spine/paging.py:281-287`);
   - `page.stale_escalated` (`:141-150`);
   - `page.acknowledged`, a human's act (`:328-337`);
   - e.g. a fold-quarantine page (`subject_kind="fold_quarantine"`, `:239`).
   This is by reading, not driven.
2. **There is a second, larger consequence on main today: no card on such a campus can finish.** The terminal organ verifies the whole-campus export before every proof seal: *"ONE export per beat: it carries the tenant's whole chain, so one GREEN verdict proves every pending card, and one refusal holds them all"* (`worker.py:1409-1410` main; `:1431` r17). So on any campus with a card-free record, no card reaches `resolved`. Driven (drive_f T). r17's `close_unverified` rides the same gate (r17 `worker.py:1639`).
3. **The overlap with the held unit is four files, not six.** The held unit's six (the record: `DOCKET-2026-09-26.md:283`; cost ledger `:167`) include `test_proof_verify.py` and `test_third_party_verifier.py`. This design changes neither; all witnesses go into a new module.
4. **Only one bound digest moves:** the CLI's (1 of 14). `test_third_party_verifier.py` stays byte-identical. That depends on the CLI gaining no import (see §4).
5. **TH-1 is NOT FOUND in `PROGRAM-PHASE-1.md`.** It is ruling 158's new unit.
6. **The old twelve-path scope omitted two instruments that move:** `test_access_matrix` (surface count) and `test_schema_immutability` (`INSERT_ONLY_TABLES`).
7. **Confirmed as the brief states:**
   - door 4741's `we1_A.log` line;
   - `EXPORT_FORMAT.md:199-206`;
   - `export.py:19-22`;
   - `anchor.py` per-card only (`:165-214`);
   - canon's card-free arms (`ARCHITECTURE.md:1564-1587`).

## §0 What exists

**The proof mechanisms TH-1 reuses or changes (main lines; r17 in brackets where moved):**
- `packages/spine/store/anchor.py::checkpoint_digest:43`: *"The 32 bytes the TSA actually signs — the Merkle `root_hash` bound to the seq RANGE the checkpoint covers"*. Its preimage is root(32)‖seq_from(8)‖seq_to(8) = 48 bytes, with no tag.
- `::make_query:62`: *"Form the RFC-3161 timestamp REQUEST over `digest`"*.
- `::checkpoint_card:165`: *"Checkpoint AND anchor a card in one immutable record"*. It reads rows, signs outside the transaction (*"Sign OUTSIDE the transaction — openssl is slow and the digest is already fixed"*, `:198-200`), then INSERTs in one transaction (`:203-214`).
- `::local_tsa_signer:135`.
- `packages/spine/worker.py::_unanchored_cards:1189 [1211]`: *"anchor what is not yet anchored. A campus with nothing new to seal signs nothing."*
- `::_seal:1220 [1242]`: *"Fold, then anchor."* and *"A REFUSAL KEEPS WHAT MOVED"*. Card loop `:1243-1250 [1265-1272]`; report keys `sealed, quarantined, anchored, anchoring` (`:1235-1236 [1257]`).
- `::_terminal:1388 [1410]`: exports and verifies the whole tenant (`:1521-1533`), then holds every move on a verdict short of GREEN (`:1551-1556`). Its ponytail comment reads *"a per-tenant head checkpoint (export.py's named residual) and a skip while the chain head has not moved are the upgrades"* (`:1467-1471 [~1502-1506]`).
- `::assemble_signer:2142 [2190]`: *"EVERY TOKEN IS VERIFIED BEFORE ANYTHING CAN STORE IT"*. The pin is read once at boot, and every reply is checked by `verify_reply` against its own query and the pin.
- `BEAT_SECONDS = 30` (`:343 [344]`). The chain organ is `organ("chain", …)` (`:1736 [1784]`) and runs before the terminal.
- `packages/spine/store/fold.py::fold_staging:194`: *"chain_state locked FOR UPDATE, seq assigned densely"* (`:2-3`).
- `packages/spine/proof/export.py::export_card:69`: returns exactly `{"events", "card_merkle", "checkpoints"}` (`:135-136`). It refuses a card with no events or a tenant with no checkpoint (`:108-111`, `:131-134`).
- `::read_export:147`: tolerates a malformed checkpoint row for the verifier to name (`:174-179`).
- `packages/spine/proof/verify.py::verify_export:325`: COVERAGE `(e)` at `:538-547`; the floor *"no checkpoint verified — the export anchors nothing"* at `:539-541`.
- `verifier/verify_libration_export.py::verify_export:374`:
  - parse block `:382-424`;
  - per-card loop `:508-585`;
  - COVERAGE `:587-593` (floor `:588-589`);
  - helpers `b64:143`, `printable:149`, `UUID:158`, `shown:161`, `row_defect:194`, `verify_token:278`, `gen_time:347`.
- `packages/spine/api/console_api.py::console_card_export:1496`: *"the bytes it serves are the bytes `write_export` writes"* (`:1506-1507`).
- The named replay's conclusion grammar (bound file `packages/spine/tests/stranger_capture.py:62-63`) is `GREEN: …` or `RED [canonical|chain|truncation|merkle|timestamp|coverage]: …`. **A new RED layer name would break it.**
- The CLI's import set is pinned exactly by the bound file `test_third_party_verifier.py:1044-1051`: `{argparse, base64, binascii, datetime, hashlib, json, re, shutil, subprocess, sys, tempfile, pathlib}`. **A new import would break it.**

**The store and what its guards admit:**
- `spine.events` (`0002:109-129`): `UNIQUE (tenant_id, seq)` (`:122`), INSERT-only (`:145-153`, ENABLE ALWAYS).
- `spine.chain_state (head_seq, head_hash)` (`:217-221`), updated by the fold in the same transaction.
- `spine.checkpoints` (`0002:241-251`): no scope column; `tsa2_ref` has no product writer (grep finds only `0002:250`). `checkpoints_insert_only` BEFORE UPDATE OR DELETE OR TRUNCATE → `spine.forbid_release_mutation()`, ENABLE ALWAYS (`0006:202-205`; function `0005:266`).
- Checkpoint rows have no states and no transitions: they are born complete and are never updated.
- Card-free rows need payload `scope` (canon `ARCHITECTURE.md:1567-1569`).
- `spine_app` gets SELECT, INSERT, UPDATE on every new `spine` table by `0116:67-68` default privileges; 0128 relied on this with no GRANT.

**What is witnessed today about card-free events** (all on bundles with no whole-chain checkpoint):
- `test_proof_verify.py::ProofVerify::test_an_export_of_ONLY_SYSTEM_EVENTS_says_it_ANCHORS_NOTHING` (`:669-714`, the floor's words);
- `…::test_a_real_export_VERIFIES_and_every_forgery_FAILS` leg (e) (`:766-788`);
- `test_third_party_verifier.py::TheStandaloneVerifier::test_an_UNANCHORED_event_is_refused_by_name` (`:352`).

**Not witnessed today:** a product-sealed card-free record going through the route export to the published CLI. `test_governed_handoff.py::GovernedHandoffCutBExportTransport` disclaims exactly that (`:2748`, `:2864`, `:2872-2873`).

**INV-4728's finding X** (a row staged in campus A's name carrying campus B's card id is sealed, and the stranger reads GREEN). A whole-chain proof changes nothing a stranger can tell there. The bundle carries no card register, so no verifier can tell a foreign or phantom card id from a real one. The head stamp binds A's chain as sealed, that row included. The cure is S-2 in EM-1's plan; TH-1 does not design it.

## §1 The design

**One digest.** The whole-chain digest v1 is:
```
D = sha256( b"Libration:chain-head:v1\x00"        # 24 bytes, fixed tag
            ‖ tenant_id as 16 bytes               # bytes.fromhex(uuid text without hyphens)
            ‖ seq_to as 8 bytes big-endian        # the head; extent is seq 1..seq_to
            ‖ head_hash )                         # 32 bytes: row_hash of the event at seq_to
```
- The preimage is 80 bytes and begins with the tag. A card checkpoint's preimage is 48 bytes and begins with a Merkle root. A token over one cannot verify as the other without a SHA-256 collision.
- The head's `row_hash` chains every earlier canonical envelope, each of which carries `tenant_id` and `seq`. So the digest binds the whole chain from genesis, the campus and the head.
- The producer computes the tenant bytes with `uuid.UUID(t).bytes`. Both verifiers accept only `UUID.fullmatch(t)` text and use `bytes.fromhex(t.replace("-", ""))`, which is equal (measured above). **The CLI must not import `uuid`** (the pinned import set).

**Store: a new typed table.** Migration `db/migrations/01NN_the_chain_has_a_head.sql`, following 0128's precedent (no GRANT):
```sql
BEGIN;
CREATE TABLE spine.chain_checkpoints (
    checkpoint_id uuid PRIMARY KEY DEFAULT gen_random_uuid(),
    tenant_id     uuid NOT NULL REFERENCES spine.tenants (tenant_id),
    seq_to        bigint NOT NULL CHECK (seq_to >= 1),
    head_hash     bytea NOT NULL CHECK (octet_length(head_hash) = 32),
    tsa1_ref      text NOT NULL,
    issued_at     timestamptz NOT NULL DEFAULT now(),
    FOREIGN KEY (tenant_id, seq_to) REFERENCES spine.events (tenant_id, seq)
);
ALTER TABLE spine.chain_checkpoints ENABLE ROW LEVEL SECURITY;
ALTER TABLE spine.chain_checkpoints FORCE ROW LEVEL SECURITY;
CREATE POLICY tenant_isolation ON spine.chain_checkpoints
    USING (tenant_id = spine.current_tenant());
CREATE TRIGGER chain_checkpoints_insert_only
    BEFORE UPDATE OR DELETE OR TRUNCATE ON spine.chain_checkpoints
    FOR EACH STATEMENT EXECUTE FUNCTION spine.forbid_release_mutation();
ALTER TABLE spine.chain_checkpoints ENABLE ALWAYS TRIGGER chain_checkpoints_insert_only;
INSERT INTO spine.schema_migrations (version, file_sha256)
VALUES ('01NN', '(computed by the apply harness at apply time)');
COMMIT;
```
- **What the table deliberately does not have:**
  - no `version` column (the tag carries v1; a later version adds a column with DEFAULT 1, which is not a flagged weakening);
  - no `tsa2_ref` (no writer yet);
  - no UNIQUE on `(tenant_id, seq_to)`: a stored row that does not verify must never block a good one beside it, which is P-1's any-verifies rule;
  - no BEFORE INSERT check of `head_hash` against the event; the verifiers are the judges, as they are for `root_hash`.
- `NOT NULL` column types are bigint, bytea and text. All three are in `test_rls_probe.FILL`; `smallint` would not be, and that is one reason there is no version column.

**Producer (`store/anchor.py`).**
- `CHAIN_TAG` and `chain_digest(tenant_id, seq_to, head_hash) -> bytes`. Docstring: *"MUST match both verifiers byte for byte"*.
- `checkpoint_chain(conn, *, tenant_id, sign) -> tuple[str, int]`:
  1. `assert_session_tenant`.
  2. Read `SELECT seq, row_hash FROM spine.events WHERE tenant_id=%s ORDER BY seq DESC LIMIT 1` as one autocommit statement. If there is no row, raise `ValueError("… no folded events — a chain head over nothing proves nothing")`.
  3. `sign(make_query(chain_digest(...)))` outside any transaction and holding no lock.
  4. INSERT one row inside `with conn.transaction()`, and return `(checkpoint_id, seq_to)`.
- It seals **no event**: a stamp that sealed a card-free event would put that event above the head it signed, uncovered by construction.
- It takes `sign` exactly as `checkpoint_card` does. The pin custody (boot-read pin; every reply verified against its own query) lives in `assemble_signer` unchanged. Contract: the connection is autocommit, and `sign` must not use it (the same as `checkpoint_card` today).

**When: inside the existing chain organ, in `worker.py::_seal`, after the card loop, in its own `try`.**
```python
# new, beside _unanchored_cards
def _uncovered_card_free(conn, *, tenant_id) -> bool:
    # SELECT EXISTS (SELECT 1 FROM spine.events e WHERE e.tenant_id=%s AND e.card_id IS NULL
    #   AND e.seq > COALESCE((SELECT max(seq_to) FROM spine.chain_checkpoints WHERE tenant_id=%s), 0))
# in _seal, after the card loop's try/except (unchanged):
    try:
        if _uncovered_card_free(conn, tenant_id=tenant_id):
            _, report["chain_head"] = checkpoint_chain(conn, tenant_id=tenant_id, sign=sign)
    except Exception as exc:  # noqa: BLE001
        raise _Partial(report, "chain_head " + (f"ValueError: {exc}" if type(exc) is ValueError
                                                  else type(exc).__name__)) from exc
```
- **The report gains `chain_head` only when a stamp was written.** That is the `closed`/`recalled` precedent (r17 `worker.py`, "rides out only when non-zero"). Four incumbent whole-dict asserts stay true: `test_terminal_organ.py:688`, `test_worker_seams.py:383, :439, :456`.
- `_seal` runs in the chain organ every beat, and again in `_terminal` after it sealed (r17 `:1639`). So card-free records sealed by the terminal's own fold are covered in the same beat.
- `_terminal` itself is unchanged, apart from a dated note on its ponytail comment: the head checkpoint now exists, for card-free records only, and the skip is still the upgrade.

**Transaction boundaries and locks.** The read is one autocommit statement; the sign runs with no transaction; the INSERT is one statement in one transaction. TH-1 takes no locks. The fold's `chain_state FOR UPDATE` belongs to the fold, and a batch is committed atomically, so the head read never sees a partial batch. The only timeouts are the existing openssl bounds (`anchor._TIMEOUT = 30` s, the CLI's `TIMEOUT = 30` s per call).

**Idempotence.** The condition is recomputed from the store on every `_seal`, so a campus already covered signs nothing. Stamps are not idempotent: a lost stamp is re-made on the next beat. There is no exactly-once claim.

**Failures:**

| Case | What happens |
|---|---|
| No events | The condition is false; a direct call raises `ValueError`. |
| Signer refuses | No row; `errors["chain"] = "chain_head ValueError: …"`; the next beat retries. |
| Transaction fails after signing (DB refusal or a dropped connection) | The single-statement transaction rolls back; `_Partial` names it `chain_head <Class>`; a dead connection leaves the beat as it does today; retried. |
| The COMMIT acknowledgement is lost | A row may exist. The next `_seal` reads `max(seq_to)` and re-signs only if the row is absent. Named, not witnessed. |
| Restart between signing and storing | The stamp is spent and no row is stored; the next beat re-signs. |
| Concurrent append while a prefix is signed | The row covers 1..H exactly. The new event at H+1, if it has no card, stays uncovered and is refused until the next `_seal` stamps it. |
| Two workers | Two rows at one head, both valid, both exported; one `anchored:` line. |
| Clock moved | No clock logic. `issued_at` (the DB clock) only orders the export rows; the time a stranger reads is the authority's genTime. |
| A human acts at the same moment | Same as the concurrent append. |
| A row written by another writer whose token does not verify, with a high `seq_to` | It silences the anchor until a later card-free event rises above it. The verdict refuses honestly and the terminal holds visibly. Same class as a stray `card_merkle` leaf today. Named ceiling. |
| Seam absent (`sign is None`) | `_seal` returns before anchoring, as it does today. |

**Export (`proof/export.py::export_card`).**
- After the three reads, add:
  `SELECT checkpoint_id, tenant_id, seq_to, head_hash, tsa1_ref FROM spine.chain_checkpoints WHERE tenant_id=%s AND seq_to <= %s ORDER BY issued_at, checkpoint_id` with the highest seq just read.
- If rows exist, add `export["chain_checkpoints"] = [{"checkpoint_id": str, "version": 1, "tenant_id": str, "seq_to": int, "head_hash": base64, "tsa1_ref": str}, …]`.
- **With no rows the key is absent, so the legacy bundle is byte-identical.** `test_governed_handoff.py:2841`'s `set(original) == {'events','card_merkle','checkpoints'}` stays true.
- The `seq_to <= head` clause keeps a row committed after the events read from being named `unverified` beside a bundle it cannot cover.
- `read_export` decodes `head_hash` with the same tolerance as `root_hash` (a malformed row is left for the verifier to name).

**Both verifiers: the same rules, re-stated, no shared code.**
```
parse (inside the CLI's existing try; before events in the library):
  rows = export.get("chain_checkpoints", [])
  if not a list -> UNUSABLE: the bundle cannot be read (chain_checkpoints is not an array)   [exit 2 / "unusable"]
  for i, c in enumerate(rows): defect = chain_row_defect(c)   # asked in this order, first named:
     [row] not a JSON object | [version] missing|null|not 1 (type(v) is int and v == 1)
     | [tenant_id] missing|null|not a UUID | [seq_to] missing|null|not an integer (type is int; bool refused)
     | [seq_to] out of range (1 <= v < 2**63) | [head_hash] missing|null|not base64|not 32 bytes
     | [tsa1_ref] missing|null|not base64 | [checkpoint_id] not printable (asked last)
     malformed -> line "malformed: chain checkpoint row #i (checkpoint K) [field] defect", appended after the
     card rows' malformed lines; the row covers nothing; a chain row never makes a bundle UNUSABLE except the non-list case
after the per-card loop (a card RED still returns first — a chain row never rescues a card):
  for each readable row, sorted by name (shown(id) or "#i"):
     H = seq_to; prefix = events[:H]                       # events already seq-sorted
     chain match iff len(prefix) == H                      # checked FIRST (a huge H costs nothing)
                 and [e["seq"] for e in prefix] == list(range(1, H+1))
                 and every e["tenant_id"] == row tenant_id
                 and prefix[-1]["row_hash"] == head_hash
     no match -> failed [chain]; match -> token verified over chain_digest by the existing
     verify_token (CLI: both paths, ESS fallback) / _token_refusal (library); fails -> failed [timestamp]
  covered_to = max H of verified rows (0 if none)
  line "anchored: chain seq 1..H of campus <tenant_id> at <genTime> (chain checkpoint K)" for the max-H row
     (earliest verifying genTime among ties; unreadable sorts last), then one
     "unverified: chain checkpoint K [chain|timestamp]" per readable row that failed
COVERAGE:
  if no card verified and covered_to == 0 -> the incumbent floor, words unchanged
  for i, e in enumerate(events): covered iff e["card_id"] in verified
                                           or (e["card_id"] is None and i < covered_to)
  first uncovered -> "RED [coverage]: event seq <repr> rides under no verified checkpoint" (CLI) and the
  library's incumbent words — unchanged
GREEN first line: unchanged shape; "HEAD NOT PINNED" still printed without --head
```
- Coverage is by index because a verified row proves `events[:H]` carry exactly seqs 1..H. So there is no comparison across types, and `--explain` logs one chain line.
- **No new RED layer, no new CLI option, no new import.**

## §2 What the machine may not do

- It never seals an event for its own chain stamp.
- It never covers a record with no card above the head it signed. Such a tail is refused at COVERAGE until a later stamp covers it.
- It never lets a chain checkpoint rescue a card that fails its own MERKLE or TIMESTAMP.
- It never chooses the stranger's trust: the CA still comes only from `--ca`. It never claims completeness: without `--head` the verdict still says `HEAD NOT PINNED`, even when a chain row reaches the last event.
- It never stamps a campus that has no card-free record, so those bundles are unchanged.
- It never contacts a real authority. The signer seam is unchanged; only the local test authority is used, and activation is his (rulings 138, 139).
- It never rewrites or deletes a chain checkpoint (insert-only, ENABLE ALWAYS).
- It never claims that a `card_id` names a card of the campus.
- It never turns the whole-campus export into anyone's own-record answer (door 4651's line; E10.6 is a different door).
- It never retries a stamp inside one `_seal`, and claims no exactly-once.
- It decides no human act, and every human act is unchanged.

## §3 What a person sees

**The stranger (published CLI; the library prints the same lines after the first).** This is the specified behaviour:
- **Lawful:** `GREEN: 1 anchored card(s); all 3 events covered and verified against your CA bundle(s) (head pinned and reached)`, then `anchored: card <A> at <T> (checkpoint <X>)`, then `anchored: chain seq 1..3 of campus <campus> at <T3> (chain checkpoint <K3>)`.
- **No chain rows:** exactly today's lines, e.g. `RED [coverage]: event seq 1 rides under no verified checkpoint`.
- **Chain rows that do not cover:** `unverified: chain checkpoint <K> [chain]` or `[timestamp]`, beside the verdict. The verdict is `RED [coverage]: event seq <n> …` when a record with no card is then uncovered.
- **Malformed rows:** `malformed: chain checkpoint row #<i> (checkpoint <K>) [<field>] <defect>`. A non-array is one `UNUSABLE:` line, exit 2.
- **A bundle whose every event is card-free and covered:** `GREEN: 0 anchored card(s); …`.
- **A verifier older than TH-1** ignores the unknown key and refuses such a bundle at COVERAGE, as it always has. It never passes it.

**What `EXPORT_FORMAT.md` newly tells a stranger** (draft for the builder, as a dated appended section plus a dated amendment of the COVERAGE section):
- the `chain_checkpoints[]` table;
- the digest layout above and its 80/48-byte separation;
- the covering rule;
- the amended COVERAGE rule (a card still verifies on its own; a record with no card is covered only at or below a covering row's head; the floor is unchanged except for the all-card-free case);
- the three line kinds;
- that an old verifier refuses such bundles;
- what the stamp does not prove: completeness (pin `--head`), and — D-10, optional — that the bundle has no card register;
- the producer's order promise, marked as not checked;
- that a campus without card-free records exports no key.

`verifier/README.md` layer 5 gets a dated amendment and the three line kinds.

**The maintainer.** The beat line carries `chain: {…, "chain_head": H}` on a stamp. On a refusal: `errors: {"chain": "chain_head <sentence>"}`. The terminal's `held` entries at `coverage` disappear once covered.

**Operator, member, reporter, recipient: nothing new.** No new word, no new screen, no DESIGN derivation, no mark. The one change an operator notices is that cards on such campuses reach `resolved` instead of holding.

## §4 The paths

**Migration.** Yes: `01NN`, the next slot in r17's queue at integration.

**Files a maker may change:**

| File | Why |
|---|---|
| `db/migrations/01NN_the_chain_has_a_head.sql` (new) | The table |
| `packages/spine/store/anchor.py` | `CHAIN_TAG`, `chain_digest`, `checkpoint_chain` |
| `packages/spine/worker.py` | `_uncovered_card_free`, the chain step in `_seal`, the import, the dated note in the `_terminal` comment |
| `packages/spine/proof/export.py` | Dated header amendment (the "NOT DONE" residual); `export_card`; `read_export` |
| `packages/spine/proof/verify.py` | Dated docstring amendment of `(e)` LIMITATION; export shape; `_CHAIN_TAG`, `_chain_digest`, `_chain_defect`; parse, chain and COVERAGE regions of `verify_export` |
| `verifier/verify_libration_export.py` (**BOUND**) | The same in the CLI, plus its docstring. `main()` is unchanged |
| `verifier/EXPORT_FORMAT.md`, `verifier/README.md` | The drafts in §3 |
| `packages/spine/tests/test_whole_chain_proof.py` (new) | The **witness maker's** file only |
| `packages/spine/tests/test_governed_handoff.py` | Dated words only at `:2748`, `:2864`, `:2872-2873`, pointing at the new witnesses. PR-164: words are not a checker change; disclosed, as in PR-174 |
| `packages/spine/tests/test_migrations.py` | Anchors 106→107 and 64→65, re-measured, with the docstring and `_WEAKENING` note |
| `packages/spine/tests/test_tenant_coherence.py` | Governed foreign keys 53→54 (`(tenant_id, seq_to)→events`); internal RI triggers 456→464 (two FKs × 4) |
| `packages/spine/tests/test_access_matrix.py` | Surfaces 85→86 |
| `packages/spine/tests/test_schema_immutability.py` | `INSERT_ONLY_TABLES` + `"spine.chain_checkpoints"` (23→24) |
| `ARCHITECTURE_MAP.md` | Regenerated by `tools/archmap.py` |
| `tools/stranger_sources.json` | The CLI's digest only, in its own commit after the refusal is recorded |

The anchor numbers are **predictions at r17**; the builder measures them at its base.

**Incumbent instruments and the lawful move for each:**
- `test_migrations`: the two anchors (an instrument change under ruling 64). `ALLOWED_WEAKENINGS`: none — the migration has no GRANT, DROP, ALTER POLICY or REPLACE. `KNOWN_WIDENINGS`: none — `seq_to >= 1` is not an IN-vocabulary. `GLOBAL_TABLES`: none.
- `test_tenant_coherence`: the two pins; there are no offenders (the key is composite and NOT NULL).
- `test_rls_probe`: probes the table automatically, with no edit.
- `test_access_matrix`: the surface count moves. `GRANTED` is unchanged and the role count stays 5. `test_assignment_words`: no literal, unchanged.
- `test_console_lexicon` and `DESIGN.md` §11: no event word.
- `test_human_act_actor`: no literal and no staging writer.
- `test_notice_templates`, `test_statespec`: untouched.
- `test_living_loop` (**BOUND**): no organ is added, and its campus has no card-free record, so it is unchanged and must pass.
- `test_archmap`: `python3 tools/archmap.py --check` exits 0.
- `test_suite_integrity`: the new class calls `start_db()` in its own `setUpClass`; no skip or expectedFailure. It imports test **modules**, never TestCase classes, so no incumbent class is re-collected.
- `db/apply_harness.py`: the catalog, policy and anti-witness steps are generic. No edit; it runs in the full oracle.
- `test_capability_ledger` (**BOUND**): unchanged.
- `test_stranger::test_source_contract_matches_actual_capture_bindings`: red until the re-binding. That is the refusal to record first.
- Must pass byte-unchanged: `test_third_party_verifier` (**BOUND**), including the pinned import set — **the CLI uses `bytes.fromhex` and the existing `UUID` regex, never `uuid`** — and `test_proof_verify`.
- The six other sealed-set paths the standing brief names, and canon, are on no list.

**Held unit overlap** (commit `4b28f9a3` not opened; the record says it drops *"the redundant per-card sort … in both verifiers"*, per-file `export.py 4/2, verify.py 9/3, EXPORT_FORMAT.md 19/0, verify_libration_export.py 9/3` plus the two test files):

| File | What TH-1 changes | Relation to the held unit |
|---|---|---|
| `proof/verify.py` | Module docstring `(e)`; `verify_export`'s parse region (`:340-368`), a new block after the per-card loop, and COVERAGE (`:538-547`) | The held sort sits at `:479`, inside the per-card loop. Different hunks, same function |
| CLI | Docstring; `verify_export`'s parse block (`:382-424`), after the loop, COVERAGE (`:587-593`) | The held sort sits at `:533` |
| `export.py` | Header `:19-22`; `export_card` after `:130`; `read_export` `:174-180` | The held unit's region is **not established** |
| `EXPORT_FORMAT.md` | An end-of-file append | Both units append → a textual conflict |

Neither verifier needs a new function signature.

## §5 The witnesses, red first

**Module and cost.**
- Module: `packages/spine/tests/test_whole_chain_proof.py`, **one class `WholeChainProof`, one container.** At r17 it lands in shard 2 and moves 2 modules. Re-run the partition at integration: other queued modules shift it.
- `setUpClass`:
  - `db_util.start_db()`;
  - `importlib.import_module("packages.spine.api.app")`;
  - two local authorities made with `local_tsa.py::_generate_local_tsa:15`: the pinned one via `worker.py::assemble_signer:2190`, as `test_terminal_organ.py:136-147` does, and a second with `name="Foreign Chain TSA"`, signed through `anchor.py::local_tsa_signer:135`.
- `setUp`: `test_governed_handoff.py::handoff_fixture:130`.
- Seconds: **estimated 45-75 s, not measured.** Anchors: my drives ran 1 class in 16.9 s and 17.8 s, each with a container, beats, routes and verifier runs.
- No waits, no clock override, no trigger disablement, no `session_replication_role`, no network. Every test is finite.

**The lawful fixture F.** It is built lazily once per class on the seed campus (whichever test asks first), by `_lawful()`:
1. `cutc_ratify:3252` → seq 1;
2. `cutc_beat:3384` with sign;
3. `POST /api/reports` (reporter `wren@example.edu`) → card A;
4. `cutc_revoke:3269` → seq 3 (staged after the report);
5. a second beat;
6. a route export, written to a file.

Post-build the specified rows are K1 (H=1) and K3 (H=3). `_lawful()` asserts nothing.

**Helpers.**
- `_both(path, cas, head)` runs the CLI in its own process and `verify_export(read_export(path))`, then asserts agreement: exit 0↔`ok`; exit 1↔`failed_layer` = the CLI's bracketed layer; exit 2↔`unusable`; lines after the first are equal.
- `_rows(obj)` first asserts `sorted(obj) == ['card_merkle','chain_checkpoints','checkpoints','events']`. Pre-build it fails with `Lists differ` — measured: the route exports three keys, `drive_f.log`.
- Negatives are built by the test from F's file by one named edit. Where a test re-derives hashes it uses `hashlib` itself, never product encoders. Names and docstrings say what is verified: our own format on fictional data. No word of attack.

**The witnesses:**

1. **W-1, end to end (the decisive red).**
   - Failure mode: a campus whose record has no card exports a proof the published verifier refuses.
   - Checks: F's route export; CLI with CA and head pinned; the library.
   - Asserts, in order: exit 0; the GREEN first line; the `anchored: card` and `anchored: chain seq 1..3 of campus …` lines; library agreement; the reports' `chain_head` 1 and 3; the **independent digest vector**. For the vector, the test builds the 80-byte preimage itself, checks `head_hash == row_hash(seq 3)`, and runs `openssl ts -verify -digest <D> -in <K3 reply> -CAfile <ca>` → `Verification: OK`.
   - First red: `AssertionError: 1 != 0 : RED [coverage]: event seq 1 rides under no verified checkpoint` (measured, `drive_f.log` F).
   - σ: drop `export["chain_checkpoints"] = …`; or drop the chain step in `_seal`; or drop the CLI's `i < covered_to` clause.
2. **W-2, end to end, the terminal.**
   - Failure mode: no card on such a campus ever finishes.
   - Construction: a campus from `GovernedHandoffCutBRemaining._second_tenant:2583` under `cutc_on:3239`; ratify; a gate card by `test_terminal_organ.py::TheTerminalHolds._card:166` bound as a staticmethod; beat with sign; beat with sign and CA.
   - Asserts: beat 1 errors `{}`; `terminal == {"resolved": 1, "returned": 0, "held": []}`; base `resolved`; `chain_head == 2`; the route export → CLI GREEN.
   - First red: the terminal dict with `'layer': 'coverage'` (measured, `drive_f.log` T).
   - σ: drop the library's COVERAGE clause. W-1 shares this σ through its library-agreement check; kept as the AC-1 end-to-end (D-6).
3. **Converse.**
   - Failure mode: without a chain row, the verdict would drift from today's.
   - F minus the key → exactly `RED [coverage]: event seq 1 rides under no verified checkpoint` in both verifiers.
   - First red: `_rows`. σ: treat a missing key as covering.
4. **Omitted event.**
   - Failure mode: a bundle that omits a middle or final event is covered.
   - Middle: drop seq 2, re-derive seq 3 → RED coverage seq 3 plus `unverified: chain checkpoint K3 [chain]`.
   - Final: drop seq 3 → GREEN (HEAD NOT PINNED) plus that `unverified` line; with `--head 3:…` → `RED [truncation]`.
   - σ: drop the `[chain]` unverified line. The middle leg has two guards, disclosed.
5. **Substituted event.**
   - Failure mode: a payload or actor substituted on seq 3, re-derived, is covered.
   - Expected: RED coverage seq 3 plus `[chain]`.
   - σ: drop the head-hash comparison.
6. **Relabeled row.**
   - Failure mode: a row's campus, head or range changed is used.
   - K3's tenant set to a fictional `…c0f1` → `[chain]`; `seq_to` 2 with `head_hash` = rh2 → `[timestamp]`; `head_hash` = rh2 → `[chain]`. Each → RED coverage seq 3.
   - σ: drop the tenant comparison (the campus leg asserts `[chain]`), or pass the token check.
7. **Crossed tokens.**
   - Failure mode: a card token serves as the campus's, or the reverse.
   - K3 given card A's token → `[timestamp]`, RED coverage. Card A given K3's token → `RED [timestamp]: card A …` although the chain rows are valid.
   - σ: pass the chain token check; skip a failed card.
8. **Wrong authority.**
   - Failure mode: an authority the stranger did not pin covers the chain.
   - K3 re-signed over the independently computed D by the foreign authority. Pinned CA only → `[timestamp]`, RED coverage. Both CAs → GREEN.
   - σ: check the chain token against the first CA only.
9. **Appended tail.**
   - Failure mode: an event appended past the signed head is covered.
   - A card-free event at seq 4, linked → RED coverage seq 4; pinned → `RED [truncation]`.
   - σ: cover every card-free event once any row verifies.
10. **Sequence integrity.**
    - Failure mode: a duplicated or gapped sequence is covered.
    - The test re-derives the chain and stamps the new head with the **pinned** authority (models a producer bug). Gap [1, 3′] with `seq_to` 3 → `[chain]`. Duplicate [1, 2, 2′, 3′] with `seq_to` 4 → `[chain]`.
    - σ: drop the length check (gap); drop the seq-list check (duplicate).
11. **Malformed row.**
    - Failure mode: a malformed row crashes the verifiers or is used.
    - Every defect class in both verifiers gives the named `malformed:` line and RED coverage seq 3; a non-array gives UNUSABLE exit 2.
    - σ: drop any one defect check; drop the non-array check.
12. **All card-free.**
    - Failure mode: an all-card-free bundle that is covered is refused with false words.
    - F cut to seq 1 with K1 only, `--head 1:…` → `GREEN: 0 anchored card(s); …`.
    - σ: leave the floor as `if not verified`.
13. **Legacy, a conservation witness (green before and after; no red first by nature).**
    - Failure mode: a campus with no card-free record gains stamps or bytes.
    - A second campus with a report and two beats. Asserts `chain == {"sealed": 1, "quarantined": 0, "anchored": 1, "anchoring": "on"}`, then no `chain_head`, then export keys are the three, then CLI GREEN.
    - σ: the exporter always emits the key; the worker stamps whenever the head moves.
14. **No re-stamp.**
    - Failure mode: a covered campus is stamped again.
    - Ratify, beat → `chain_head == 1`; beat → no `chain_head`; revoke, beat → `chain_head == 2`.
    - First red: `None != 1`. σ: `>` changed to `>=`.
15. **Lost stamp.**
    - Failure mode: a stamp obtained, then the beat dies before storing.
    - A campus with no card (so only the chain step signs), ratify, beat with a wrapper that gets the real reply then raises. Asserts `errors["chain"] == "chain_head ValueError: <its words>"` and no `chain_head`. Then a real beat → `chain_head == 1`, with 2 authority replies for 1 row.
    - First red: `None != …`. σ: swallow the chain step's exception.
16. **Race.**
    - Failure mode: a record sealed while the head is being signed is covered.
    - Card A is anchored in a prior beat; ratify (seq 2). Beat with a wrapper whose first call revokes through the route, folds on a **second** connection (seq 3), then returns the real reply. Asserts `chain_head == 2`; the export gives RED coverage seq 3 plus `anchored: chain seq 1..2`, in both verifiers; the next beat → `chain_head == 3` and GREEN.
    - First red: `None != 2`. σ: read the head again after signing.

**Not witnessed separately, with the reason:**
- "No events": no σ that W-13 does not already catch.
- Two workers racing: the outcome is harmless.
- A lost COMMIT acknowledgement, and the export's `seq_to <= head` race: nondeterministic without hooks.
- "A chain never rescues a card" is W-7's second leg.

## §6 Decisions for the orchestrator

- **D-1 Store.**
  - First recommendation: a new typed table.
  - Second: a scope column on `spine.checkpoints`. That needs an ALTER on an insert-only table, a scope filter in every reader (`export_card`, `_checkpoint_over`, both verifiers, and the `test_terminal_organ` joins on `seq_from`), and it changes every campus's `checkpoints[]` bytes.
  - Cost of the first: five pins plus one set name.
- **D-2 The floor.**
  - First: fire only when neither a card nor the chain verified (W-12).
  - Second: keep it as is, which prints "no checkpoint verified" when one did.
- **D-3 Campus pin.**
  - First: no `--tenant`. The head pin already binds the campus, because every canonical envelope carries `tenant_id`, and the `anchored: chain` line names it.
  - Second: add `--tenant`.
- **D-4 Row verification.**
  - First: verify every readable row (never drop a line). Ceiling: one openssl call per row.
  - Second: verify from the highest head down and stop.
- **D-5 UNUSABLE.**
  - First: only a non-array `chain_checkpoints` is UNUSABLE.
  - Second: mirror card rows' "all malformed → UNUSABLE".
- **D-6 Keep W-2.**
  - First: yes (AC-1 on such campuses).
  - Second: fold it into W-1's class as one leg.
- **D-7 Strict types on chain rows** (bool refused, no coercion).
  - First: strict, since new rows have no legacy.
  - Second: mirror card rows.
- **D-8 The `chain_head ` prefix on refusals.**
  - First: prefix.
  - Second: none.
- **D-9 Register entries.**
  - First: two — the verifiers' COVERAGE path plus the pins, and the re-binding (precedent: entries 14 and 23).
  - Second: one.
- **D-10** Whether `EXPORT_FORMAT.md` says the bundle has no card register.
  - First: yes, as a limitation, without describing INV-4728's store gap.
  - Second: omit.
- **D-11 Who answers ruling 123's second question.**
  - First: the bypass door, in a separate written answer (door 4704's precedent).
  - Second: a separate re-binding door.

## §7 Forks for the founder

**F-1: the held per-card verifier unit (`4b28f9a3`) and TH-1's order.**
- His ruling 124: *"All stand; new work is outside"*. The hand's reading of 158: *"if the fresh plan's path needs a held file, that is brought to him and not worked around"*.
- Evidence: the overlap table in §4. Whichever lands second must rebase and re-bind the CLI digest. Landing TH-1 first would move the held unit's base further and decide its fate by accident.
- Options:
  - (a) Re-door the held unit on r17's base and land it first; TH-1 rebases (INV-4736 Q6c, B).
  - (b) Park or retire it; TH-1 proceeds (Q6c, A).
  - (c) Keep the hold; TH-1 lands and the held unit, if ever lifted, rebases.
- First recommendation (a): one verifier lineage, a small cure of a named crash. Second: (b).
- **Built without waiting:** everything through the doors on the r17 branch. Only the landing order waits.

**F-2 (already before him).** The public verifier mirror (INV-4736 Q5; PF-5). TH-1 pushes nothing, and the public copy will lag the shipped rules. Nothing in TH-1 waits.

**F-3 (pre-existing, not TH-1's to settle).** Canon says *"every export declares its format version"* (`ARCHITECTURE.md:1249-1250`); legacy bundles declare none. Lawful default kept: legacy bytes are unchanged and TH-1 versions only its own rows.

**None of these:** words to seat, provisional numbers (the condition is derived from the record), canon cells (no literal).

## §8 The cut

1. **Plan door** on this plan.
2. **Witness maker** (not the builder), on the r17 queue base. It writes only `test_whole_chain_proof.py` (plus the map if `archmap --check` differs) and commits red. Done:
   ```
   env SPINE_TEST_WORKER=<id> PYTHONPATH=<wt> python3 -m unittest -v packages.spine.tests.test_whole_chain_proof
   ```
   The expected result is a FAIL (not an ERROR) at each first assertion named in §5 — W-1's line exactly as measured — with witness 13 passing. The run's `Ran … in …` is recorded.
3. **Builder,** in the migration slot `01NN`: every §4 path except the witness file and `stranger_sources.json`. Done:
   - the witness module `OK`;
   - each of these runs `OK` by the same command form: `test_proof_verify`, `test_third_party_verifier`, `test_proof_export`, `test_terminal_organ`, `test_worker_seams`, `test_living_loop`, `test_governed_handoff`, `test_journey_5_verifier_establishes`, `test_migrations`, `test_tenant_coherence`, `test_access_matrix`, `test_schema_immutability`, `test_rls_probe`, `test_suite_integrity`;
   - `python3 <wt>/tools/archmap.py --check` exits 0;
   - each §5 σ is applied once, reddens its witness, and is recorded as a diff.
4. **The refusal, recorded first** (docket): at the build head with the base contract, `tools/stranger.py::check_source()` must refuse with `Refused: source differs from reviewed contract: verifier/verify_libration_export.py`.
5. **Doors:**
   - an ordinary door on product plus witnesses;
   - the bypass door: every check before and after, including the verifiers' new acceptance path and the five pins plus the set name;
   - its written answer to ruling 123's question.
6. **Re-binding commit.** One line; the digest equals `shasum -a 256 verifier/verify_libration_export.py` at the bytes the ordinary door signed. The other 13 digests, `reviewed_base` and `required_ids` are unchanged. `check_source()` passes with 14 files. What the named replay proves after: the five journey campuses have no card-free record, so their bundles carry no new key and the conclusion grammar is unchanged; the replay itself still has to be run (§9).
7. **Full oracle** on the integrated tip (the orchestrator's), then landing with the register entries, the revert (`git revert` of the re-binding, then the build, newest first) and the digest.
8. **Records after landing.**
   - E\* admission of W-1 and W-2 under ruling 159.
   - No ledger row changes state; AC-13 does not move on a prerequisite.
   - The dated words of `test_governed_handoff.py` land with the build.

**Order and neighbours.**
- Queue it early. It unblocks AC-1 on any campus using the handoff or the quarantine page lane, MB-4/MB-7, and the later batched anchor.
- It depends on nothing, but must follow F-1's answer for landing.
- Shared-file owners:
  - `worker.py` (IF-2, EM-3, MD-1): the `_seal` region only;
  - `export.py` (SH-3);
  - both verifiers and `EXPORT_FORMAT.md` (PF-2, PF-3, the held unit);
  - the three census tests and `stranger_sources.json` (every migration or bound unit), serialized by the queue.

**Stamp budget (item 3).**
- On the local authority, TH-1 adds one sign per `_seal` run that finds a card-free event above every chain checkpoint's head, plus one per retry. `_seal` runs once per beat, plus once after a terminal seal.
- Bounds: ≤ 5,760 per campus per day at the 30 s beat, and never more than the number of card-free records folded plus retries. It is 0 for a campus without them, and 2 for fixture F.
- **Later unit "AN-1: the per-campus batched anchor"** (named, not built):
  - The chain checkpoint covers card events too, so the verifiers accept a card event at or below a verified head, with the legacy behaviour unchanged for bundles without chain rows.
  - The worker stamps once per campus per cadence (a provisional number, ruling 72; at ≤ 5 min that is 288/day, 576 at two authorities, INV-4736 Q4) instead of per card per beat.
  - The terminal's seal names a chain checkpoint when a card has none.
  - `tsa2_ref` is added on chain rows for the second authority (G-A12-a).
  - Size: about the size of TH-1's verifier part plus a worker change; one bound re-binding; perhaps one additive column.
  - TH-1 does not make it harder: v1 already binds the whole chain head, so AN-1 needs no new digest or table.

## §9 What I could not establish

- Post-build behaviour. All §3 and §5 outputs are specifications; only the pre-build first reds of W-1, W-2 and the three-key export were measured.
- The witness module's runtime and its shard wall. The r17 oracle capture prints no per-shard wall.
- The held unit's exact regions: commit not opened.
- The named replay before and after: not run, needs its own resource window.
- The full oracle, `db/apply_harness.py`, CI and Linux OpenSSL: never-line or not run.
- The ESS-fallback path on chain tokens: not exercised.
- Whether the fictional campus produces page-lane card-free records in practice: by reading only.
- MB-2's `access.member_view` producer does not exist yet.
- Whether the ledger should gain a row for this capability.
- The lost-COMMIT-acknowledgement path and the export filter's race: unwitnessed by design.

## Closure

- My detached scratch worktree `<S>/4753/wt` was removed (`git worktree remove --force`, exit 0; `git status --porcelain --ignored` was empty before removal).
- My container `spine-intake-test-pg-4753` is gone (`docker ps -a --filter` printed nothing, twice).
- No other agent's container or worktree was touched (door 4741's `<S>/4741/wt2` left alone).
- Written, only under `/private/tmp/claude-501/-Users-deepankerseth-Work-Libration-AI-Platform--claude-worktrees-libration-platform-continuation-2d201c/1aea38f1-ddbd-4a84-92fa-e5260d6cc5d1/scratchpad/4753/`: `drive_th1.py`, `drive_th1.log`, `drive_f.py`, `drive_f.log`, `shards.py`, and an empty `tmp/`.
- No walled path was opened. The held commit was not opened. The refused witness files were not reconstructed. No harness refusal occurred.
- **One slip, disclosed:** one read-only shell command began with `cd /tmp 2>/dev/null;` before a loop over absolute paths — a `cd` in a command chain, the class of errors-ledger E-3. It changed nothing, and everything it read was by absolute path.
- Clock at the end: Wed Sep 30 22:02:07 IST 2026 (`date`).
