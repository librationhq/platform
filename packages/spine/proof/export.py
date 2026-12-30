"""G-22 arc step 5 — the SEALED PROOF-REPORT EXPORT (a file a skeptic runs the
verifier against, and the surface will one day render).

`export_card` reads a card's sealed proof from the DB and returns a
JSON-SERIALIZABLE dict; `write_export`/`read_export` round-trip it to and from
a FILE. The file is the ONLY thing a skeptic needs from us — they pair it with
`proof/verify.py` and a `trusted_ca_pem` they pin OUT OF BAND. The file may
carry a claimed CA for a human to read, but `verify_export` never trusts one
from the export (a door proved a self-authored bundle must not verify).

**THE EXPORT CARRIES THE TENANT'S FULL GENESIS-ROOTED CHAIN, not just the
card's events.** The verifier proves genesis-rooting — a chain that starts
mid-stream cannot prove its own prefix — so the whole chain from seq 1 must
travel. Genesis-rooting binds the chain's PREFIX; the HEAD is bound by
D-141's checkpoint-digest (`seq_to` is signed) plus an out-of-band pinned
head the verifier checks — a skeptic pins the head exactly as they pin the
CA. Deleting a whole TRAILING card leaves a validly genesis-rooted prefix
that the chain alone cannot tell from the complete record (the reckoning's
BLOCKER); it is caught only when the true head is pinned. ~~**NOT DONE (named
residual):** a tenant carrying `card_id=NULL` system events would need a
per-tenant checkpoint over the chain head to cover them — until that exists,
such an export fails COVERAGE rather than passing a partial proof as whole.~~
— RETIRED 2026-10-31 (proof-tenant-checkpoint): the per-tenant checkpoint
exists (`store/anchor.py`'s `checkpoint_tenant`, signed by the worker's
`_seal` whenever the chain's head has moved past the newest one), and the
export now declares
`format_version` 2, under which the verifiers cover a `card_id=NULL` event
inside a verified tenant checkpoint's signed range. Such an event AFTER the
newest tenant checkpoint still fails COVERAGE, as before.

**THE FORMAT VERSION (2026-10-31; the forever-compatibility law,
ARCHITECTURE.md).** Every bundle shipped before this declared none: that is
version 1, and both verifiers still give it exactly the verdict they gave
it (a `card_id=NULL` event is never covered under version 1). This
producer writes `"format_version": 2`; nothing else in the bundle changes
shape (the tenant checkpoint is one more row of `checkpoints`, recognised
by the verifier from its recomputed root, never by a declared kind). A
version a verifier does not know is refused `unusable`, never read as 1.

**BULK PERSON-DATA EXPORT DUAL CONTROL (Phase 3 [P0], 0157 / 3_Engineering.md
section 7 & section 8).** Both `export_card` (full tenant chain) and
`export_card_scoped` (single card's events) enforce two-person dual control
(`dual_control.POWER_BULK_PERSON_EXPORT`) whenever the exported bundle's
subject count — computed by `packages.spine.proof.export_subjects` — exceeds
the live ratified threshold in `spine.send_policy` (`policy_key =
'blast_radius_cap'`, fail-closed if missing or malformed). Reads run inside a
consistent `REPEATABLE READ READ ONLY` transaction on `IDLE` connections; when
dual control is required, consumption runs at live `READ COMMITTED` isolation
with single-use commitment binding over `(tenant_id, export_scope,
subject_count, query_hash)` and zero PII in refusal messages.

`export_card` refuses only the TOTAL-ABSENCE case (no checkpoint at all in the
tenant — the export would anchor nothing). Rejecting an unanchored card is the
verifier's job: a card that HAS events but no matching checkpoint fails at its
MERKLE layer (its recomputed leaves match no stored `card_merkle` root), and a
`card_id=NULL` system event with no anchor fails at COVERAGE — never a false
green either way.

**SERIALIZATION.** The bytea columns (`canonical_bytes`, `prev_hash`,
`row_hash`, `leaf_hash`, `root_hash`) travel as base64 strings; `payload` is
already JSON; the RFC-3161 `tsa1_ref` token is already base64 text.
`read_export` reconstitutes the bytes so `verify_export` consumes the file with
no code change, and decodes with `validate=True` so a corrupted bundle is
REPORTED (raised), never silently munged into a wrong-but-decodable value.

**ORDER (P-1, door 4470 §7, 2026-09-24).** Every list is read in ONE stable
order — events by `seq`, `card_merkle` by `(card_id, event_id)`,
checkpoints by `(issued_at, checkpoint_id)` — so the same store yields the
same bytes, and `write_export`'s sha256 is a fact about the record, not
about the heap. Before this the two later reads had no ORDER BY: a
`CLUSTER` moved the file's bytes with no row changed, and the verifiers'
"last checkpoint per root" then chose a different one. Each checkpoint
now carries its `checkpoint_id`, so a verdict can NAME one that fails.
"""
from __future__ import annotations

import base64
from collections.abc import Callable
from datetime import datetime
import hashlib
import json
from typing import Any
from unittest.mock import Base as _MockBase

import psycopg

from packages.spine import dual_control as _dual_control
from packages.spine.proof.export_subjects import (
    EXPORT_QUERY_HASH_DOMAIN,
    canonicalize_exact_uuid,
    compute_export_query_hash,
    estimate_exported_subjects,
    export_scope_for_card,
    read_bulk_export_threshold,
    read_events_naming_people,
    read_snapshot_notice_links,
    read_snapshot_subject_sum,
)
from packages.spine.proof.verify import (
    _NON_EXACT_VALUE, FORMAT_VERSION, MAX_BYTES, MAX_DEPTH, VerifyResult,
    _find_string_defect, verify_export)
from packages.spine.tenancy import assert_session_tenant

# The bytea columns per row-kind — the ONLY fields that need base64 transit.
_EVENT_B64 = ("canonical_bytes", "prev_hash", "row_hash")
_MERKLE_B64 = ("leaf_hash",)
_CHECKPOINT_B64 = ("root_hash",)
_MISSING = object()
_MAX_TRUSTED_CA_PEM_BYTES = 1_048_576  # 1 MiB, matches store/anchor.py
#: The most rows the worker's self-check reads, writes or parses at a time.
_PAGE_ROWS = 500
#: What `verify_export` counts for an event row beside its canonical bytes and
#: the same content as JSON: the ids, the hashes and the names of the columns.
#: Only says when to ask it (`_read_newest_events`), but must not be more than
#: it counts: asked too soon, it is not sure, and then every row is read.
_ROW_BYTES = 156
_SNAPSHOT_ISOLATION_LEVELS = ("repeatable read", "serializable")


def _enc(b: bytes | None) -> str | None:
    return None if b is None else base64.b64encode(b).decode("ascii")


def _dec(s: str | None) -> bytes | None:
    return None if s is None else base64.b64decode(s, validate=True)


def _is_unittest_mock(obj: object) -> bool:
    """Strict C-level subtype check for `unittest.mock.Base` instances
    (zero `sys.modules` lookup, immune to `__module__`, `__class__`, and
    metaclass `__eq__`/`__subclasscheck__` spoofing)."""
    return issubclass(type(obj), _MockBase)


def _check_conn_health_flag_value(
    val: object, *, caller: str, conn_is_mock: bool
) -> None:
    vt = type(val)
    if vt is bool:
        if val:
            raise RuntimeError(f"{caller} refused: connection is closed or broken")
        return
    if vt is int:
        if val != 0:
            raise RuntimeError(f"{caller} refused: connection is closed or broken")
        return
    if conn_is_mock and _is_unittest_mock(val):
        return
    raise RuntimeError(f"{caller} refused: connection is closed or broken")


def _check_conn_autocommit(
    conn: object, *, caller: str, conn_is_mock: bool
) -> None:
    try:
        ac = getattr(conn, "autocommit", _MISSING)
    except Exception as exc:
        raise RuntimeError(
            f"{caller} refused: connection autocommit state unreadable"
        ) from exc
    if ac is _MISSING:
        return
    at = type(ac)
    if at is bool:
        return
    if at is int and ac == 0:
        return
    if conn_is_mock and _is_unittest_mock(ac):
        return
    raise RuntimeError(f"{caller} refused: connection autocommit state invalid")


def _conn_snapshot_mode(conn, *, caller: str = "proof export") -> str:
    """Classify connection snapshot mode fail-closed:
    - `'open_readonly'`: healthy `IDLE` connection with callable `transaction()`.
    - `'in_tx'`: healthy `INTRANS` caller-owned transaction.
    - `'stub'`: minimal offline test double without `.info` or direct
      `unittest.mock` test double.
    Raises `RuntimeError` on `None`, closed/broken/invalid flags, invalid
    `autocommit`, non-exact `TransactionStatus`, `INERROR`/`UNKNOWN`/`ACTIVE`,
    or `IDLE` without callable `conn.transaction()`.
    """
    if conn is None:
        raise RuntimeError(f"{caller} refused: connection is None")
    conn_is_mock = _is_unittest_mock(conn)
    try:
        closed_val = getattr(conn, "closed", False)
    except Exception as exc:
        raise RuntimeError(
            f"{caller} refused: connection closed state unreadable"
        ) from exc
    _check_conn_health_flag_value(
        closed_val, caller=caller, conn_is_mock=conn_is_mock
    )
    try:
        broken_val = getattr(conn, "broken", False)
    except Exception as exc:
        raise RuntimeError(
            f"{caller} refused: connection broken state unreadable"
        ) from exc
    _check_conn_health_flag_value(
        broken_val, caller=caller, conn_is_mock=conn_is_mock
    )
    _check_conn_autocommit(conn, caller=caller, conn_is_mock=conn_is_mock)
    try:
        info = getattr(conn, "info", None)
    except Exception as exc:
        raise RuntimeError(
            f"{caller} refused: connection info unreadable"
        ) from exc
    if info is None:
        return "stub"
    if conn_is_mock and _is_unittest_mock(info):
        return "stub"
    try:
        status = getattr(info, "transaction_status", _MISSING)
    except Exception as exc:
        raise RuntimeError(
            f"{caller} refused: connection transaction_status unreadable"
        ) from exc
    if conn_is_mock and _is_unittest_mock(status):
        return "stub"
    tx_cls = psycopg.pq.TransactionStatus
    if type(status) is tx_cls and status is tx_cls.IDLE:
        try:
            tx_fn = getattr(conn, "transaction", None)
        except Exception as exc:
            raise RuntimeError(
                f"{caller} refused: connection transaction() unreadable"
            ) from exc
        if not callable(tx_fn):
            raise RuntimeError(
                f"{caller} refused: IDLE connection "
                "does not support conn.transaction()"
            )
        return "open_readonly"
    if type(status) is tx_cls and status is tx_cls.INTRANS:
        return "in_tx"
    if (
        status is tx_cls.ACTIVE
        or status is tx_cls.INERROR
        or status is tx_cls.UNKNOWN
    ):
        raise RuntimeError(
            f"{caller} refused: connection "
            f"transaction_status is {status.name} (expected IDLE or INTRANS)"
        )
    raise RuntimeError(
        f"{caller} refused: connection "
        "transaction_status has invalid type (expected IDLE or INTRANS)"
    )


def _can_open_readonly_snapshot(conn, *, caller: str = "proof export") -> bool:
    """Decide whether to open a `REPEATABLE READ READ ONLY` transaction.

    Matches `console/ledger.py`'s `_read_snapshot` contract with strict pointer
    identity and fail-closed health checks (#3497):
    - `conn is None`, closed/broken, invalid `closed`/`broken`/`autocommit`:
      fail closed with `RuntimeError`.
    - `IDLE` (whether `autocommit` is `True` or `False`): returns `True` so all
      chain reads execute in ONE MVCC snapshot and `conn` returns cleanly to
      `IDLE` on both normal return and exception.
    - `INTRANS`: returns `False` to preserve the caller-owned transaction.
    - Minimal offline test doubles without `.info` or direct `unittest.mock`
      mocks: returns `False`.
    - Any other status (`INERROR`, `ACTIVE`, `UNKNOWN`, non-exact `int`/`bool`/
      spoofer, or `IDLE` without callable `conn.transaction`): fails closed
      with `RuntimeError` without ever calling `repr()` on untrusted values.
    """
    return _conn_snapshot_mode(conn, caller=caller) == "open_readonly"


def _assert_in_tx_snapshot_isolation(cur, *, caller: str) -> None:
    """Refuse torn multi-table chain reads inside a caller-owned `INTRANS`
    transaction unless server-side `SHOW transaction_isolation` is
    `'repeatable read'` or `'serializable'` (#3497)."""
    cur.execute("SHOW transaction_isolation")
    row = cur.fetchone()
    iso = (
        row[0]
        if (type(row) is tuple or type(row) is list) and len(row) == 1
        else None
    )
    if type(iso) is not str:
        raise RuntimeError(
            f"{caller} refused: unreadable transaction_isolation inside "
            "caller-owned transaction"
        )
    iso_lower = str.lower(iso)
    if iso_lower not in _SNAPSHOT_ISOLATION_LEVELS:
        raise RuntimeError(
            f"{caller} refused: caller-owned transaction isolation must be "
            "repeatable read or serializable (refusing READ COMMITTED tear)"
        )


def _validate_trusted_ca_pem(trusted_ca_pem: Any) -> bytes:
    """Validate `trusted_ca_pem` up front before any DB or disk access:
    require non-empty exact `bytes` bounded to `_MAX_TRUSTED_CA_PEM_BYTES`."""
    if type(trusted_ca_pem) is not bytes:
        raise ValueError("trusted_ca_pem must be non-empty exact bytes")
    if len(trusted_ca_pem) == 0 or len(trusted_ca_pem) > _MAX_TRUSTED_CA_PEM_BYTES:
        raise ValueError("trusted_ca_pem must be non-empty exact bytes")
    return trusted_ca_pem


_READ_EVENTS = (
    "SELECT event_id, tenant_id, seq, card_id, literal, actor_type, "
    "actor_ref, payload, canonical_bytes, prev_hash, row_hash "
    "FROM spine.events WHERE tenant_id = %s ")


def _event(row: tuple) -> dict:
    (eid, tid, seq, cid, lit, at, ar, payload, canon, prev, rh) = row
    return {
        "event_id": str(eid), "tenant_id": str(tid), "seq": seq,
        "card_id": str(cid) if cid is not None else None,
        "literal": lit, "actor_type": at, "actor_ref": ar,
        "payload": payload,
        "canonical_bytes": _enc(bytes(canon)),
        "prev_hash": _enc(bytes(prev)) if prev is not None else None,
        "row_hash": _enc(bytes(rh)),
    }


class _SureRefusal(Exception):
    """The verifier refuses this campus whatever its unread rows hold.
    Carries the verifier's own `VerifyResult`."""


def _refused_already(newest: list[dict]) -> VerifyResult | None:
    """What `verify_export` says of the whole campus, if the `newest` events
    alone decide it; else None. EMPTIES `newest`.

    **THE VERIFIER DECIDES.** It walks a bundle from its newest event back
    and refuses at the first defect, or once it has counted `MAX_BYTES`. In
    the place of the older events stands one value that no parsed file can
    hold: it costs what any event costs at the door and is always refused.
    So any OTHER refusal was given before the verifier got past that door,
    and no older event can change it. That is the verifier: the parser before
    it raises `ValueError` for text no file can hold, and names such an event
    among the `newest`, where the whole file could name an older one."""
    pages, _sha = _write_pages({
        "format_version": FORMAT_VERSION, "events": newest,
        "card_merkle": [], "checkpoints": []})
    bundle = parse_export_bytes(pages)
    # a file past the parser's own depth has no events, and is refused as it is
    bundle.get("events", []).insert(0, [_MISSING])
    verdict = verify_export(bundle, trusted_ca_pem=b"no token is reached")
    return None if verdict.detail == _NON_EXACT_VALUE else verdict


def _read_newest_events(cur, tenant_id: str) -> tuple[list[dict], bool]:
    """The tenant's events by `seq`, read `_PAGE_ROWS` at a time from the
    newest back; and whether older ones were left unread, which is so once
    those read are more than the verifier reads. For the worker's self-check
    ONLY: it needs ONE snapshot over all its statements.

    A page starts below the last row read by `(seq, event_id)`, so even two
    rows of one seq are both read, and the verifier names them.

    **NO ROW IS LEFT OUT UNSAID.** An export carries every row of the campus,
    so a card must not close over fewer: the first page has no upper end (it
    had one, and the row at that very key was on no page), and events read to
    the last page are as many as the server counts, or this refuses. Not
    counted when older ones are left unread: that campus is refused already."""
    events: list[dict] = []
    counted, below = 0, None
    while True:
        cur.execute(
            _READ_EVENTS
            + ("AND (seq, event_id) < (%s, %s) " if below else "")
            + f"ORDER BY seq DESC, event_id DESC LIMIT {_PAGE_ROWS}",
            (tenant_id, *(below or ())))
        page = cur.fetchall()
        keys = [(row[2], str(row[0])) for row in page]
        if below and any(key >= below for key in keys):  # or it never ends
            raise RuntimeError(
                f"the events of tenant {tenant_id} were not read in order: "
                f"a page below seq {below[0]} does not start below it")
        for row in page:
            events.append(_event(row))
            # as the verifier counts: the canonical bytes, their content once
            # more as JSON without commas, and the columns outside them
            counted += 2 * len(row[8]) - bytes(row[8]).count(b",") + _ROW_BYTES
        last = len(page) < _PAGE_ROWS
        if last or counted > MAX_BYTES:
            break
        below = min(keys)
    if last:
        cur.execute("SELECT count(*) FROM spine.events WHERE tenant_id = %s",
                    (tenant_id,))
        (there,) = cur.fetchone()
        if there != len(events):
            raise RuntimeError(
                f"the events of tenant {tenant_id} were not all read: "
                f"{len(events)} came in pages, {there} are there")
    events.sort(key=lambda e: (e["seq"], e["event_id"]))
    return events, not last


def _no_events(card_id: str, tenant_id: str) -> ValueError:
    return ValueError(
        f"card {card_id} has no events in tenant {tenant_id} — "
        "there is nothing to export")


def _no_checkpoint(tenant_id: str) -> ValueError:
    return ValueError(
        f"tenant {tenant_id} has no checkpoint — the export would anchor "
        "nothing; refusing to mint a proof that proves nothing")


def _read_chain_rows(
    cur,
    *,
    tenant_id: str,
    card_id: Any,
    strict_card_id: bool = True,
    stop_when_refused: bool = False,
    before_card_id_check: Callable[[], None] | None = None,
    after_card_id_check: Callable[[], None] | None = None,
    before_reading: Callable[[str], None] | None = None,
) -> tuple[str, list[dict], list[dict], list[dict]]:
    """Read `(canon_card_id, events, card_merkle, checkpoints)` on an open
    cursor after enforcing `assert_session_tenant(cur, tenant_id)` and
    verifying both that `card_id` has events and that the tenant has at least
    one checkpoint.

    Validates `card_id` STRICTLY ONCE via `canonicalize_exact_uuid` STRICTLY
    AFTER `assert_session_tenant` (and any `before_card_id_check`) and BEFORE
    `after_card_id_check` or any table reads, so an unbound or wrong-tenant
    session is always refused before secondary argument validation or table
    reads and no caller can ever trigger a double-`str(card_id)` split.

    `stop_when_refused` (the worker's self-check, through
    `_read_chain_snapshot`, and nobody else) raises `_SureRefusal` as soon as
    the newest events alone make the verifier refuse. The two refusals above
    still come first.

    An export asks the database for both first, in that order; then
    `before_reading` (given the canonical card id) may refuse as well. The
    record is read for an export that none of them refused.
    """
    # Refuse loudly if this session cannot see `tenant_id`. ~~"with the
    # GUC unset RLS empties every read below, and an empty chain would be
    # minted as a 'proof' of nothing"~~ — RETIRED 2026-08-21 (the
    # re-door's quarantine F-2): `conn` is caller-supplied, and every
    # caller in the tree today — `console_api.py`'s export route plus
    # `test_proof_export.py`, `test_walk_join.py`, `test_console_
    # ledger.py` — hands it a `postgres` connection
    # (rolsuper/rolbypassrls), so RLS does not bind and an unset GUC
    # empties nothing. WHAT THE SILENT-ZERO LAW REALLY BUYS HERE: the
    # `WHERE tenant_id = %s` below scopes the chain, but nothing in it
    # asks whether this SESSION may see that tenant at all — so without
    # this guard what gets minted is not an empty proof of nothing, it
    # is a full and valid-looking proof of the WRONG campus's chain.
    # (The same call `checkpoint_card` makes before it reads.)
    assert_session_tenant(cur, tenant_id)
    if before_card_id_check is not None:
        before_card_id_check()
    card_str = (
        canonicalize_exact_uuid(card_id, field="card_id")
        if strict_card_id
        else str(card_id)
    )
    if after_card_id_check is not None:
        after_card_id_check()
    if stop_when_refused:
        events, older_unread = _read_newest_events(cur, tenant_id)
    else:
        cur.execute("SELECT 1 FROM spine.events WHERE tenant_id = %s "
                    "AND card_id = %s LIMIT 1", (tenant_id, card_str))
        if cur.fetchone() is None:
            raise _no_events(card_str, tenant_id)
        cur.execute("SELECT 1 FROM spine.checkpoints WHERE tenant_id = %s "
                    "LIMIT 1", (tenant_id,))
        if cur.fetchone() is None:
            raise _no_checkpoint(tenant_id)
        if before_reading is not None:
            before_reading(card_str)
        cur.execute(f"{_READ_EVENTS}ORDER BY seq", (tenant_id,))
        events, older_unread = [_event(row) for row in cur.fetchall()], False
    has_events = any(e["card_id"] == card_str for e in events)
    if older_unread and not has_events:
        # No index leads from a card to its events, one leads to its leaves:
        # by them first, and through the unread events only without any.
        cur.execute("SELECT 1 FROM spine.card_merkle m JOIN spine.events e "
                    "USING (tenant_id, event_id) WHERE m.tenant_id = %s "
                    "AND m.card_id = %s AND e.card_id = %s LIMIT 1",
                    (tenant_id, card_str, card_str))
        has_events = cur.fetchone() is not None
        if not has_events:
            cur.execute("SELECT 1 FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s LIMIT 1", (tenant_id, card_str))
            has_events = cur.fetchone() is not None
    if not has_events:
        raise _no_events(card_str, tenant_id)
    # beside events left unread these two only say whether there is a row:
    # one, by the order an index has, or the server would sort them all
    cur.execute(
        "SELECT card_id, event_id, leaf_hash FROM "
        "spine.card_merkle WHERE tenant_id = %s "
        "ORDER BY card_id, event_id" + (" LIMIT 1" if older_unread else ""),
        (tenant_id,),
    )
    card_merkle = [{"card_id": str(c), "event_id": str(e),
                    "leaf_hash": _enc(bytes(le))}
                   for c, e, le in cur.fetchall()]
    cur.execute(
        "SELECT checkpoint_id, root_hash, tsa1_ref, seq_from, "
        "seq_to FROM spine.checkpoints WHERE tenant_id = %s "
        "ORDER BY " + ("checkpoint_id LIMIT 1" if older_unread
                       else "issued_at, checkpoint_id"),
        (tenant_id,),
    )
    # seq_from/seq_to travel so the verifier can recompute the signed
    # checkpoint digest (D-141): the token binds the root TO its range,
    # so a fabricated bundle cannot relabel the range without the token
    # refusing. They are plain integers, not bytea — no base64 transit.
    # `checkpoint_id` travels as a NAME only (no digest covers it, like
    # `event_id`); `issued_at` orders the list and stays home — it is
    # our clock, and the time a reader believes is the token's genTime.
    checkpoints = [{"checkpoint_id": str(k), "root_hash": _enc(bytes(r)),
                    "tsa1_ref": t, "seq_from": sf, "seq_to": st}
                   for k, r, t, sf, st in cur.fetchall()]
    if not checkpoints:
        raise _no_checkpoint(tenant_id)
    if older_unread:
        refusal = _refused_already(events)
        if refusal is not None:
            raise _SureRefusal(refusal)
        # the count was wrong and the verifier wants the older rows: all of
        # them, in one statement, as an export reads them
        return _read_chain_rows(cur, tenant_id=tenant_id, card_id=card_str)
    return card_str, events, card_merkle, checkpoints


def _read_chain_snapshot(
    conn,
    *,
    tenant_id: str,
    card_id: Any,
    strict_card_id: bool = True,
    caller: str = "terminal seal verification",
) -> tuple[list[dict], list[dict], list[dict]]:
    """Read `(events, card_merkle, checkpoints)` inside one consistent
    `REPEATABLE READ READ ONLY` transaction whenever `conn` is `IDLE`
    (regardless of `autocommit`), verifying `SHOW transaction_isolation` is
    `'repeatable read'` or `'serializable'` when `conn` is already `INTRANS`,
    and failing closed on abnormal states such as `INERROR`. Raises
    `_SureRefusal` as `_read_chain_rows` does with `stop_when_refused`, whose
    pages of events need that one snapshot."""
    mode = _conn_snapshot_mode(conn, caller=caller)
    if mode == "open_readonly":
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
                _card, events, card_merkle, checkpoints = _read_chain_rows(
                    cur,
                    tenant_id=tenant_id,
                    card_id=card_id,
                    strict_card_id=strict_card_id,
                    stop_when_refused=True,
                )
                return events, card_merkle, checkpoints
    with conn.cursor() as cur:
        if mode == "in_tx":
            _assert_in_tx_snapshot_isolation(cur, caller=caller)
        _card, events, card_merkle, checkpoints = _read_chain_rows(
            cur,
            tenant_id=tenant_id,
            card_id=card_id,
            strict_card_id=strict_card_id,
            stop_when_refused=True,
        )
        return events, card_merkle, checkpoints


def verify_export_for_terminal_seal(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    trusted_ca_pem: bytes | None = None,
) -> tuple[VerifyResult, str, set[tuple[str, str]]]:
    """Internal non-exporting chain self-verification for the worker's terminal
    organ (`worker._terminal`).

    Validates `trusted_ca_pem` (non-empty exact `bytes`) and `tenant_id` up
    front BEFORE touching the DB or disk, reads the tenant's sealed chain
    inside a consistent snapshot (enforcing `SHOW transaction_isolation` on
    caller-owned `INTRANS` connections and `assert_session_tenant` before
    validating `card_id` or reading rows), serializes, SHA-256 hashes, parses,
    and verifies the bundle strictly IN MEMORY (zero plaintext campus PII ever
    written to disk), extracts ONLY the proved `verification.class_selected`
    `(card_id, event_id)` pairs, and returns ONLY
    `(verdict, export_sha256, proved_selections)` — never raw bundle bytes,
    event payloads, or person data, and accepting zero caller-supplied
    bundle-receiving callbacks.

    A campus the verifier is sure to refuse from its newest events alone is
    refused without reading the rest: its verdict, `""` for the sha256 (there
    is no file) and no selections.

    Because nothing is exported out of process, this internal self-check stays
    strictly internal to terminal sealing without returning any export bundle.
    """
    validated_ca = _validate_trusted_ca_pem(trusted_ca_pem)
    canon_tenant = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    # Nothing here becomes a prepared statement: PostgreSQL may plan one for a
    # campus of average size, and beside small campuses it then reads and
    # sorts every older event of a large one for each page.
    prepare_after = getattr(conn, "prepare_threshold", None)
    if prepare_after is not None:
        conn.prepare_threshold = None
    try:
        events, card_merkle, checkpoints = _read_chain_snapshot(
            conn,
            tenant_id=canon_tenant,
            card_id=card_id,
            strict_card_id=True,
            caller="terminal seal verification",
        )
    except _SureRefusal as sure:
        # no file was made, so there is no hash of one
        return sure.args[0], "", set()
    finally:
        if prepare_after is not None:
            conn.prepare_threshold = prepare_after
    # Each form of the chain is let go as the next is made: the rows as their
    # page is written, the page as it is parsed. Nobody reads them again, and
    # each is as large as the campus's whole history.
    pages, export_sha256 = _write_pages({
        "format_version": FORMAT_VERSION,
        "events": events,
        "card_merkle": card_merkle,
        "checkpoints": checkpoints,
    })
    bundle = parse_export_bytes(pages)
    from packages.spine.store.anchor import outage_as_refusal, run_openssl
    with outage_as_refusal():
        verdict = verify_export(bundle, trusted_ca_pem=validated_ca, run=run_openssl)
    proved_selections: set[tuple[str, str]] = set()
    if verdict.ok:
        proved_selections = {
            (e["card_id"], e["event_id"])
            for e in bundle["events"]
            if e["literal"] == "verification.class_selected"
            and isinstance(e["payload"], dict)
            and type(e["payload"].get("leaf_proof_version")) is int
            and e["payload"].get("leaf_proof_version") == 1
        }
    return verdict, export_sha256, proved_selections


def _validate_dual_control_args(
    *,
    dual_control_request_id: str | None,
    dual_control_now: datetime | None,
    dual_control_zone: str | None,
    executed_by_ref: str,
) -> tuple[str | None, datetime | None, str]:
    """Validate optional dual-control parameters after session tenancy and
    before any table reads, rejecting subclasses on `dual_control_now`,
    `dual_control_request_id`, and `executed_by_ref`."""
    if dual_control_zone is not None:
        raise ValueError(
            "bulk_person_export is campus-wide and does not accept dual_control_zone"
        )
    if dual_control_now is not None:
        if type(dual_control_now) is not datetime:
            raise ValueError(
                "dual_control_now must be an exact timezone-aware datetime"
            )
        try:
            validated_now: datetime | None = _dual_control.validate_clock(
                dual_control_now
            )
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "dual_control_now must be an exact timezone-aware datetime"
            ) from exc
    else:
        validated_now = None
    if dual_control_request_id is not None:
        canon_req = canonicalize_exact_uuid(
            dual_control_request_id, field="dual_control_request_id"
        )
        validated_req_id: str | None = _dual_control.validate_request_id(canon_req)
    else:
        validated_req_id = None
    if type(executed_by_ref) is not str:
        raise ValueError("executed_by_ref must be an exact str")
    validated_executor = _dual_control.validate_target_ref(executed_by_ref)
    return validated_req_id, validated_now, validated_executor


def _read_export_snapshot(
    conn,
    *,
    tenant_id: str,
    card_id: Any,
    scoped: Any,
    validate_dc_args: Callable[[], tuple[str | None, datetime | None, str]] | None = None,
    refuse_unread: bool = False,
) -> tuple[
    str,
    tuple[str | None, datetime | None, str] | None,
    list[dict],
    list[dict],
    list[dict],
    int,
    int,
    list[tuple[str, str, str]],
]:
    """Read `(canon_card, dc_args, events, card_merkle, checkpoints, threshold,
    snapshot_sum, snapshot_notice_links)` inside one consistent
    `REPEATABLE READ READ ONLY` transaction whenever `conn` is `IDLE`.

    Enforces connection health (`_can_open_readonly_snapshot`) and session
    tenancy (`assert_session_tenant`) STRICTLY BEFORE validating `scoped`,
    `card_id`, or optional dual-control arguments, and validates all secondary
    arguments strictly BEFORE reading any table rows.

    `refuse_unread` (the full export): when no approval is named, the
    threshold is asked first of the database's own cut of the record
    (`read_events_naming_people`), by the same count and with the same words.
    An export that passes is counted from the record itself, so what is
    served is decided on what is served.
    """

    def _run_reads(
        cur,
    ) -> tuple[
        str,
        tuple[str | None, datetime | None, str] | None,
        list[dict],
        list[dict],
        list[dict],
        int,
        int,
        list[tuple[str, str, str]],
    ]:
        dc_args_box: list[tuple[str | None, datetime | None, str] | None] = [None]

        def _validate_scoped() -> None:
            if type(scoped) is not bool:
                raise ValueError("scoped must be a bool")

        def _validate_dc() -> None:
            if validate_dc_args is not None:
                dc_args_box[0] = validate_dc_args()

        def _refuse_unread(card: str) -> None:
            if dc_args_box[0] is None or dc_args_box[0][0] is not None:
                return
            threshold = read_bulk_export_threshold(cur)
            snapshot_sum = read_snapshot_subject_sum(
                cur, tenant_id=tenant_id, card_id=None)
            events = read_events_naming_people(cur, tenant_id=tenant_id)
            _enforce_bulk_export_dual_control(
                conn,
                tenant_id=tenant_id,
                card_id=card,
                scoped=False,
                subject_count=estimate_exported_subjects(
                    events,
                    snapshot_subject_sum=snapshot_sum,
                    snapshot_notice_links=read_snapshot_notice_links(
                        cur, tenant_id=tenant_id, card_id=None)
                    if any(e["literal"] == "impact.assessed" for e in events)
                    else [],
                ),
                threshold=threshold,
                dual_control_request_id=None,
                dual_control_now=None,
                executed_by_ref=dc_args_box[0][2],
            )

        canon_card, events, card_merkle, checkpoints = _read_chain_rows(
            cur,
            tenant_id=tenant_id,
            card_id=card_id,
            strict_card_id=True,
            before_card_id_check=_validate_scoped,
            after_card_id_check=_validate_dc,
            before_reading=_refuse_unread if refuse_unread else None,
        )
        threshold = read_bulk_export_threshold(cur)
        snapshot_sum = read_snapshot_subject_sum(
            cur,
            tenant_id=tenant_id,
            card_id=canon_card if scoped else None,
        )
        has_impact_assessed = any(
            type(e.get("literal")) is str
            and e.get("literal") == "impact.assessed"
            and (not scoped or e.get("card_id") == canon_card)
            for e in events
        )
        snapshot_notice_links = (
            read_snapshot_notice_links(
                cur,
                tenant_id=tenant_id,
                card_id=canon_card if scoped else None,
            )
            if has_impact_assessed
            else []
        )
        return (
            canon_card,
            dc_args_box[0],
            events,
            card_merkle,
            checkpoints,
            threshold,
            snapshot_sum,
            snapshot_notice_links,
        )

    if _can_open_readonly_snapshot(conn):
        with conn.transaction():
            with conn.cursor() as cur:
                cur.execute(
                    "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ READ ONLY"
                )
                return _run_reads(cur)
    with conn.cursor() as cur:
        return _run_reads(cur)


def _enforce_bulk_export_dual_control(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool,
    subject_count: int,
    threshold: int,
    dual_control_request_id: str | None,
    dual_control_now: datetime | None,
    executed_by_ref: str,
) -> None:
    """Enforce campus-wide `bulk_person_export` two-person dual control when
    `subject_count > threshold`, consuming the grant at live `READ COMMITTED`.

    When `dual_control_now is None`, passes `now=None` into
    `dual_control.authorize_bulk_person_export` (`consume_dual_control` ->
    `_consume_dual_control_in_tx`) so `SELECT clock_timestamp()` is evaluated
    strictly AFTER acquiring all three locks (`dual_control_requests FOR UPDATE`
    -> `operators ORDER BY operator_id ASC FOR SHARE` ->
    `LOCK TABLE spine.operator_roles IN SHARE MODE`)."""
    if subject_count <= threshold:
        return
    if dual_control_request_id is None:
        raise PermissionError(
            f"bulk person-data export ({subject_count} subjects exceeds "
            f"threshold {threshold}) requires two-person dual-control "
            "authorization (pass dual_control_request_id)"
        )
    export_scope = export_scope_for_card(card_id, scoped=scoped)
    query_hash = compute_export_query_hash(
        tenant_id=tenant_id,
        card_id=card_id,
        scoped=scoped,
    )
    _dual_control.authorize_bulk_person_export(
        conn,
        tenant_id=tenant_id,
        request_id=dual_control_request_id,
        export_scope=export_scope,
        subject_count=subject_count,
        query_hash=query_hash,
        executed_by_ref=executed_by_ref,
        now=dual_control_now,
        consume=True,
    )


def _select_scoped_anchor(
    *,
    card: str,
    events: list[dict],
    checkpoints: list[dict],
) -> tuple[list[dict], list[bytes], list[int], dict, int]:
    """Validate card-scoped preconditions (no `card.merged`, tenant checkpoint
    covering newest card event) and return `(own_events, hashes, seqs, chosen_cp, size)`."""
    from packages.spine.store.anchor import tenant_root

    # ponytail: a merge is detected as a `card.merged` event whose card_id
    # is this card, or whose payload, read as JSON text, carries the card's
    # id. Nothing in production stages that literal at present (0002 lists
    # it and the statespec models it), so any mention refuses. Its ceiling:
    # a merge recorded under another literal is not seen. Follow the merge
    # edge when a writer lands.
    if any(e["literal"] == "card.merged" and (
            e["card_id"] == card or card in json.dumps(e["payload"]))
           for e in events):
        raise ValueError(
            f"card {card} is linked by a card.merged event — a merged card's "
            "export must carry its predecessor's leaves, which the "
            "card-scoped export does not follow; use the full-chain export")
    hashes = [_dec(e["row_hash"]) for e in events]
    seqs = [e["seq"] for e in events]
    newest = max(e["seq"] for e in events if e["card_id"] == card)
    chosen = None
    size = 0
    for cp in sorted(checkpoints, key=lambda c: -c["seq_to"]):
        if cp["seq_from"] != seqs[0] or cp["seq_to"] < newest:
            continue
        n = sum(1 for q in seqs if q <= cp["seq_to"])
        if tenant_root(hashes[:n]) == _dec(cp["root_hash"]):
            chosen, size = cp, n
            break
    if chosen is None:
        raise ValueError(
            f"no tenant checkpoint covers card {card}'s newest event (seq "
            f"{newest}) yet — the card-scoped export would place its events "
            "under no signed root; seal the chain first")
    own = [e for e in events if e["card_id"] == card]
    return own, hashes, seqs, chosen, size


def plan_bulk_export(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    scoped: bool = False,
) -> dict[str, Any]:
    """Read-only inspection returning the exact `(export_scope, subject_count,
    query_hash, threshold, requires_dual_control)` binding needed to initiate
    a `bulk_person_export` dual-control ceremony. Returns zero PII."""
    canon_tenant = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    (
        canon_card,
        _dc_args,
        events,
        _card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=card_id,
        scoped=scoped,
    )
    if scoped:
        own, _hashes, _seqs, _chosen, _size = _select_scoped_anchor(
            card=canon_card,
            events=events,
            checkpoints=checkpoints,
        )
        exported_events = own
    else:
        exported_events = events
    subject_count = estimate_exported_subjects(
        exported_events,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    export_scope = export_scope_for_card(canon_card, scoped=scoped)
    query_hash = compute_export_query_hash(
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=scoped,
    )
    return {
        "tenant_id": canon_tenant,
        "card_id": canon_card,
        "scoped": scoped,
        "export_scope": export_scope,
        "query_hash": query_hash,
        "query_hash_hex": query_hash.hex(),
        "subject_count": subject_count,
        "threshold": threshold,
        "requires_dual_control": subject_count > threshold,
    }


def export_card(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    dual_control_request_id: str | None = None,
    dual_control_now: datetime | None = None,
    dual_control_zone: str | None = None,
    executed_by_ref: str = "proof-export",
) -> dict:
    """Read the sealed proof for `card_id`'s tenant and return a
    JSON-serializable export (the FULL genesis-rooted chain + every card's
    Merkle leaves + every checkpoint). Raises ValueError if the card has no
    events, or the tenant has no checkpoint at all — we refuse to mint a proof
    that must fail rather than hand a skeptic a doomed bundle.

    When the exported subject count exceeds the ratified `blast_radius_cap`
    policy threshold, requires and atomically consumes a countersigned
    campus-wide `bulk_person_export` dual-control authorization bound to
    `(tenant_id, f'card:{card_id}', subject_count, query_hash)`."""
    canon_tenant = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    (
        canon_card,
        dc_args,
        events,
        card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=card_id,
        scoped=False,
        validate_dc_args=lambda: _validate_dual_control_args(
            dual_control_request_id=dual_control_request_id,
            dual_control_now=dual_control_now,
            dual_control_zone=dual_control_zone,
            executed_by_ref=executed_by_ref,
        ),
        refuse_unread=True,
    )
    assert dc_args is not None
    req_id, dc_now, executor = dc_args
    raw_subject_count = estimate_exported_subjects(
        events,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    if req_id is not None and raw_subject_count > threshold:
        adjusted_count = estimate_exported_subjects(
            events,
            snapshot_subject_sum=snapshot_sum,
            exclude_dual_control_request_id=req_id,
            exclude_dual_control_target_ref=export_scope_for_card(
                canon_card, scoped=False
            ),
            snapshot_notice_links=snapshot_notice_links,
        )
        subject_count = (
            adjusted_count if adjusted_count > threshold else raw_subject_count
        )
    else:
        subject_count = raw_subject_count
    _enforce_bulk_export_dual_control(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=False,
        subject_count=subject_count,
        threshold=threshold,
        dual_control_request_id=req_id,
        dual_control_now=dc_now,
        executed_by_ref=executor,
    )
    return {"format_version": FORMAT_VERSION, "events": events,
            "card_merkle": card_merkle, "checkpoints": checkpoints}


def _tenant_path(row_hashes: list[bytes], m: int) -> list[list[str]]:
    """The RFC 6962 audit path of leaf `m` in the tenant tree over
    `row_hashes` (`anchor.tenant_root`'s shape), from the leaf up: each
    step `[side, hex]`, `side` naming where the sibling sits. A subtree's
    root is `tenant_root` over its slice, because RFC 6962's split makes
    each subtree the tree over its own slice. ponytail: recomputes each
    sibling subtree per event (O(n) per path); share the levels when a
    card's event count makes that matter."""
    from packages.spine.store.anchor import tenant_root
    if len(row_hashes) == 1:
        return []
    k = 1
    while k * 2 < len(row_hashes):
        k *= 2
    if m < k:
        return _tenant_path(row_hashes[:k], m) + [
            ["R", tenant_root(row_hashes[k:]).hex()]]
    return _tenant_path(row_hashes[k:], m - k) + [
        ["L", tenant_root(row_hashes[:k]).hex()]]


def export_card_scoped(
    conn,
    *,
    tenant_id: str,
    card_id: str,
    dual_control_request_id: str | None = None,
    dual_control_now: datetime | None = None,
    dual_control_zone: str | None = None,
    executed_by_ref: str = "proof-export",
) -> dict:
    """The CARD-SCOPED export (format version 2, the lead's D12): the
    card's events only, never another card's nor a card-free one; the
    card's `card_merkle` leaves and its own checkpoint rows; ONE tenant
    checkpoint whose signed range covers the card's newest event, chosen by
    recomputing its root from the store (never by a declared kind); and on
    each carried event its `tenant_path`, the audit path into that
    checkpoint's root. The verifiers place each gap by that path (their
    scoped route) and say SCOPED in the verdict's first line.

    Wired to no route (the lead's D8): `export_card` stays what the worker
    terminal and the console route serve; a scoped export at the console
    is E10.6's door, root's to decide.

    Refuses with a ValueError, and returns nothing partial, when the card
    has no events, when no tenant checkpoint covers its newest event yet,
    and when a `card.merged` event links the card (ARCHITECTURE.md's
    forever-compatibility paragraph: a merged card's export carries its
    predecessor's leaves, which this export does not follow).

    When the card's own exported subject count exceeds the ratified
    `blast_radius_cap` threshold, requires and atomically consumes a
    countersigned campus-wide `bulk_person_export` dual-control authorization
    bound to `(tenant_id, f'card_scoped:{card_id}', subject_count, query_hash)`."""
    from packages.spine.store.merkle import leaf_hash, merkle_root

    canon_tenant = canonicalize_exact_uuid(tenant_id, field="tenant_id")
    (
        canon_card,
        dc_args,
        events,
        card_merkle,
        checkpoints,
        threshold,
        snapshot_sum,
        snapshot_notice_links,
    ) = _read_export_snapshot(
        conn,
        tenant_id=canon_tenant,
        card_id=card_id,
        scoped=True,
        validate_dc_args=lambda: _validate_dual_control_args(
            dual_control_request_id=dual_control_request_id,
            dual_control_now=dual_control_now,
            dual_control_zone=dual_control_zone,
            executed_by_ref=executed_by_ref,
        ),
    )
    assert dc_args is not None
    req_id, dc_now, executor = dc_args
    own, hashes, seqs, chosen, size = _select_scoped_anchor(
        card=canon_card,
        events=events,
        checkpoints=checkpoints,
    )
    subject_count = estimate_exported_subjects(
        own,
        snapshot_subject_sum=snapshot_sum,
        snapshot_notice_links=snapshot_notice_links,
    )
    _enforce_bulk_export_dual_control(
        conn,
        tenant_id=canon_tenant,
        card_id=canon_card,
        scoped=True,
        subject_count=subject_count,
        threshold=threshold,
        dual_control_request_id=req_id,
        dual_control_now=dc_now,
        executed_by_ref=executor,
    )
    # the card's own rows: from its first seq, over its root at their head
    mine = []
    for cp in checkpoints:
        leaves = [leaf_hash(_dec(e["row_hash"])) for e in own
                  if e["seq"] <= cp["seq_to"]]
        if (cp["seq_from"] == own[0]["seq"] and leaves
                and merkle_root(leaves) == _dec(cp["root_hash"])):
            mine.append(cp)
    for e in own:
        e["tenant_path"] = _tenant_path(hashes[:size], seqs.index(e["seq"]))
    return {"format_version": FORMAT_VERSION, "events": own,
            "card_merkle": [m for m in card_merkle if m["card_id"] == canon_card],
            "checkpoints": mine + [chosen]}


def serialize_export_bytes(export: dict) -> bytes:
    """Serialize an export dict to canonical UTF-8 JSON bytes — sorted keys +
    indent, newline-terminated, byte-for-byte identical to `write_export` with
    zero disk I/O."""
    return (
        json.dumps(export, sort_keys=True, indent=2, ensure_ascii=True) + "\n"
    ).encode("utf-8")


def _write_pages(export: dict) -> tuple[list[str], str]:
    """`export`'s file in pages, and the sha256 of the file whole, as
    `serialize_export_bytes` gives it. EMPTIES the lists in `export`: a row
    goes once its page is written.

    A page is itself an export file, of one key and at most `_PAGE_ROWS` of
    its rows, so `json.dumps` writes a row at the same depth and indent as in
    the whole file. Without the braces and brackets where one page meets the
    next, and with a comma there, the pages ARE the whole file."""
    pages: list[str] = []
    sha = hashlib.sha256()
    before = "{"
    for key in sorted(export):
        value = export[key]
        start = len("{")
        while type(value) is list and len(value) > _PAGE_ROWS:
            pages.append(json.dumps({key: value[:_PAGE_ROWS]}, sort_keys=True,
                                    indent=2, ensure_ascii=True))
            del value[:_PAGE_ROWS]
            sha.update((before + pages[-1][start:-len("\n  ]\n}")]).encode())
            before, start = ",", len(f'{{\n  "{key}": [')
        pages.append(json.dumps({key: value}, sort_keys=True,
                                indent=2, ensure_ascii=True))
        if type(value) is list:
            value.clear()
        sha.update((before + pages[-1][start:-len("\n}")]).encode())
        before = ","
    sha.update(b"\n}\n")
    return pages, sha.hexdigest()


def _parse_pages(pages: list[str]) -> dict:
    """What `json.loads` gives for the whole file `_write_pages` cut into
    `pages`. EMPTIES `pages`: each goes once it is parsed."""
    export: dict = {}
    while pages:
        for key, value in json.loads(pages.pop(0)).items():
            if key in export:
                export[key] += value
            else:
                export[key] = value
    return export


def parse_export_bytes(data: bytes | str | list[str]) -> dict:
    """Parse serialized export JSON bytes or text, or the pages of
    `_write_pages`, into the bytes-bearing form `verify_export` consumes,
    matching `read_export` with zero disk I/O."""
    try:
        export = _parse_pages(data) if type(data) is list else json.loads(data)
    except RecursionError:
        nested: list[Any] = []
        for _ in range(MAX_DEPTH):
            nested = [nested]
        return {"nested past the parser's own limit": nested}
    defect = _find_string_defect(export)
    if defect is not None:
        raise ValueError(f"export string {defect}")
    for e in export["events"]:
        for k in _EVENT_B64:
            e[k] = _dec(e[k])
    for m in export["card_merkle"]:
        for k in _MERKLE_B64:
            m[k] = _dec(m[k])
    for c in export["checkpoints"]:
        for k in _CHECKPOINT_B64:
            try:
                c[k] = _dec(c[k])
            except (KeyError, TypeError, ValueError):
                pass  # a malformed row: verify_export names it (P-1b)
    return export


def write_export(path, export: dict) -> None:
    """Serialize an export to a FILE — sorted keys + indent so a human and a
    diff can both read it, newline-terminated."""
    with open(path, "wb") as f:
        f.write(serialize_export_bytes(export))


def read_export(path) -> dict:
    """Read an export FILE back into the bytes-bearing form `verify_export`
    consumes. Raises (KeyError/ValueError) on a malformed file — a missing key
    or corrupt base64 — so a skeptic learns the bundle is broken, never a
    silent pass. (`verify_export` is what renders a VALID export's verdict;
    this only reconstitutes the bytes.) A CHECKPOINT ROW is the exception
    (P-1b, door 4483 A1, 2026-09-24): one whose `root_hash` does not decode
    — or that is no object at all — is left as it came, for `verify_export`
    to NAME while it reads the rest; this used to refuse the whole file.
    And a file nested past what `json` itself can parse (Python 3.12: about
    10,000 deep) is handed on as a value nested past `verify.MAX_DEPTH`,
    which `verify_export` refuses `unusable`, the CLI's exit 2, in the CLI's
    words: it raised `RecursionError` here (door 4624's A1)."""
    with open(path, "r", encoding="utf-8") as f:
        return parse_export_bytes(f.read())
