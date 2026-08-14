# The sequencer's first honest increment: fold staged rows into the sealed
# chain (0002). Per tenant, one transaction per batch: chain_state locked
# FOR UPDATE, seq assigned densely, canonical bytes STORED, row_hash =
# sha256(prev_hash ‖ canonical_bytes) — the same recomputation the shipped
# verifier will make (D-014).
#
# **THE FOLD IS DETERMINISTIC IN THE ORDER IT SEALS (0096, C2-1), and that
# is a property of the chain and not of this file's tidiness:** the order
# below assigns `seq`, `seq` is inside the canonical bytes, and the bytes
# are what the hash covers — so two folds of the same staged facts must
# produce the same chain or "the record cannot be quietly rewritten" is a
# claim about luck. See the ORDER BY's own note for what was measured.
#
# Canonicalization (D-081.5's declared gap): sorted-key minimal-separator
# JSON — full RFC 8785 number/string canonicalization hardens at the D-014
# verifier slice; the canonical bytes are stored, so later
# re-canonicalization is verifiable against these exact bytes.
import hashlib
import json


def _canonical(envelope: dict) -> bytes:
    return json.dumps(envelope, sort_keys=True,
                      separators=(",", ":"), ensure_ascii=True).encode()


def fold_staging(conn, *, tenant_id: str) -> dict:
    """Fold this tenant's staged rows; return {'sealed', 'quarantined'}.

    POISON ISOLATION (§5.7's B-19a cure, due once a second staging writer
    existed — the deflection seal made it so): an unfoldable row cannot
    stall the tenant's whole chain across all namespaces. Each row folds
    inside its own SAVEPOINT; a row that throws is rolled back, PRESERVED
    whole in `staging_quarantine` for human reconciliation, marked folded
    so it blocks nothing, and COUNTED in the return — never silently
    dropped. `paged_at` stays NULL because no pager is wired to this
    process yet; the count is how the caller learns it must page (the
    pager wire is docketed).
    """
    folded = 0
    quarantined = 0
    with conn.transaction():
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.chain_state (tenant_id) VALUES (%s) "
                "ON CONFLICT (tenant_id) DO NOTHING", (tenant_id,))
            cur.execute(
                "SELECT head_seq, head_hash FROM spine.chain_state "
                "WHERE tenant_id = %s FOR UPDATE", (tenant_id,))
            head_seq, head_hash = cur.fetchone()
            prev = bytes(head_hash) if head_hash is not None else b""
            # **THE ORDER IS THE CHAIN (0096, founder ruling C2-1).** This
            # ORDER BY assigns `seq`, and `seq` is inside the canonical bytes
            # the row hashes — so it is not a display preference, it decides
            # what the record IS. `created_at` DEFAULTs to `now()` =
            # transaction start, so every event a producer stages in ONE
            # transaction ties to the microsecond, and the old tiebreak
            # (`staging_id`, a random uuid) resolved that tie BY COIN TOSS:
            # measured 27/200 folded in insertion order, flat across all six
            # permutations. `notify/send.py::run_send` has staged
            # `notice.dispatched` plus one `delivery.endpoint_suppressed` per
            # withheld leg in one transaction since it was written, so this
            # was live, not hypothetical.
            #
            # CLOCK FIRST, SEQUENCE SECOND — 0093's reasoning, and
            # deliberately not the reverse: sequence values are drawn before
            # COMMIT, so two SEPARATE transactions can commit in the opposite
            # order to the values they drew, and the meaningful order of two
            # different transactions is the clock. Within one transaction the
            # clock is a constant and the sequence is the whole answer.
            cur.execute(
                "SELECT staging_id, card_id, literal, payload "
                "FROM spine.event_staging WHERE tenant_id = %s "
                "AND folded = false ORDER BY created_at, staging_seq",
                (tenant_id,))
            rows = cur.fetchall()
            for staging_id, card_id, literal, payload in rows:
                try:
                    with conn.transaction():  # savepoint per row
                        # NEVER mutate the staged payload (door F4): a
                        # savepoint rolls back the DATABASE, not this
                        # dict, so popping here would strip the actor
                        # from the quarantined copy of a row a human
                        # then has to reconcile.
                        # **⚑ OWED, NOT BUILT — raised by the C5-7 door
                        # (2026-08-14), recorded here because this line is
                        # where the next reader meets it.** A staged row with
                        # no `_actor` is DEFAULTED to `system_job` /
                        # `unattributed` rather than refused. For a machine's
                        # own act that is the right and honest answer. For a
                        # literal that exists to record A NAMED HUMAN'S act —
                        # `quarantine.readmitted` (0102), `restore_reach.
                        # resolved` (0095), `claim.ratified` — it means the
                        # MACHINE CAN INHERIT A HUMAN'S ACT BY OMISSION: drop
                        # the `_actor` key at the producer and the chain still
                        # folds, reading `system_job` where a person is
                        # accountable, with nothing anywhere going red.
                        # `test_console_quarantine.py::test_the_REVERSAL_
                        # SEALS_…` catches it for ONE literal by asserting
                        # `actor_type == 'human'`; nothing structural forces
                        # the class. THE CURE IS A PRODUCTION CHANGE WITH ITS
                        # OWN DOOR — a set of human-act literals that REFUSE
                        # to fold without an `_actor`, quarantined like any
                        # other poison rather than silently re-attributed —
                        # and it is deliberately not smuggled in here.
                        actor = payload.get("_actor") or {
                            "type": "system_job", "ref": "unattributed"}
                        sealed = {k: v for k, v in payload.items()
                                  if k != "_actor"}
                        seq = head_seq + 1
                        envelope = {
                            "tenant_id": str(tenant_id), "seq": seq,
                            "card_id": str(card_id) if card_id else None,
                            "literal": literal, "actor": actor,
                            "payload": sealed,
                        }
                        canonical = _canonical(envelope)
                        row_hash = hashlib.sha256(prev + canonical).digest()
                        cur.execute(
                            "INSERT INTO spine.events (tenant_id, seq, "
                            "card_id, literal, actor_type, actor_ref, "
                            "payload, canonical_bytes, prev_hash, row_hash) "
                            "VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)",
                            (tenant_id, seq, card_id, literal,
                             actor["type"], actor["ref"], json.dumps(sealed),
                             canonical, prev if prev else None, row_hash))
                        cur.execute(
                            "UPDATE spine.event_staging SET folded = true "
                            "WHERE staging_id = %s", (staging_id,))
                except Exception as exc:  # the row is poison, not the chain
                    with conn.transaction():
                        cur.execute(
                            "INSERT INTO spine.staging_quarantine "
                            "(tenant_id, staging_row, reason) "
                            "VALUES (%s, %s, %s)",
                            (tenant_id, json.dumps({
                                "staging_id": str(staging_id),
                                "card_id": str(card_id) if card_id else None,
                                "literal": literal, "payload": payload}),
                             f"unfoldable staging row: "
                             f"{type(exc).__name__}"))
                        cur.execute(
                            "UPDATE spine.event_staging SET folded = true "
                            "WHERE staging_id = %s", (staging_id,))
                    quarantined += 1
                    continue
                head_seq = seq
                prev = row_hash
                folded += 1
            cur.execute(
                "UPDATE spine.chain_state SET head_seq = %s, head_hash = %s "
                "WHERE tenant_id = %s",
                (head_seq, prev if prev else None, tenant_id))
    return {"sealed": folded, "quarantined": quarantined}
