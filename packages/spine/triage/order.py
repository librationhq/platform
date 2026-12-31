"""§5.1a(iv)'s LEP triage floor — the queue an operator works, ordered.

THE LAW: "under an open breaker … triage orders tripwire-hits first —
and floors LEP-tier and low-confidence-language intake to
tripwire-adjacent triage priority (cures W3-6): **a subtly-worded report
in an under-resourced language, model down, must not sort to the back of
the queue at exactly the hour the model that would catch it is gone**."

WHY THE HARM EXISTS, which is what says where the cure goes: with the
model down there are no U-step signals to sort a triage queue by — no
urgency, no classification. The sort falls back to arrival time, and the
2:14 AM report sorts behind everything earlier. The tripwire and the LEP
heuristic are the only two signals that are MODEL-FREE by design
(§5.1a's floor sits *beneath* the model), which is exactly why they are
the ones that can still order a queue when the model is gone.

**DEGRADED IS READ FROM THE RECORD, NEVER FROM `health.is_open`.**
Breaker state is transient. A floor computed from live health evaporates
the moment the provider recovers — which is precisely the moment the
queue still holds every card the outage produced, unsorted. So the
question asked here is "was THIS card's understanding degraded by an
open breaker", and the answer is the `understand.pipeline_degraded`
event the pipeline already seals with its real cause list. (Live
emergency holds and LEP cards nobody has read: migration 0177's header.)

**AND THAT READ IS OPERATIONAL, NOT A PROOF CLAIM.** It queries
`spine.event_staging`, not the hash-chained `spine.events`, and the
distinction is deliberate: `fold_staging` marks rows `folded = true`
rather than deleting them, so staging carries every event forever and
the answer is available the instant the pipeline seals it. Nothing in
the pipeline path calls the fold, so reading the chain instead would
leave the queue mis-ordered until some batch ran — reintroducing the
exact harm this module exists to prevent. The folded chain remains the
record; ordering a work queue is not a claim about what happened.

**THE FLOOR IS CONDITIONED ON DEGRADATION — EXCEPT THE TRIPWIRE LANE,
AND THAT IS A REVERSAL, RECORDED.** This paragraph used to decline
unconditional tier-sorting by name: "inventing extra safety is still
inventing". Then a door measured what conditioning cost — a gas-leak
card, tripwire hit, understood CLEANLY with nothing degraded, reaching
triage on a hedged U2, was pinned to rank `normal` behind six cards that
had merely lost a connection. The decision is reversed for rank 1 ONLY:
a TRIPWIRE tier sorts first whatever else is true, behind only the cards
whose emergency hold is live. The rest of the old
reasoning still holds and still applies — a non-degraded LEP card is NOT
hoisted, because putting an ordinary LEP report ahead of a genuinely
urgent English one is exactly the invention that paragraph refused.
(The commit that made this change quoted the concession clause above as
its warrant, which read the paragraph backwards: the sentence after it
declined the move. Saying so here is the point of an append-only
record.)

**TWO CLAUSES, TWO TRIGGER SETS.** §5.1a(iii) floors a model's own
REFUSAL — "safety refusals correlate with exactly the most alarming
content" — to tripwire-first priority, with no breaker required.
§5.1a(iv) floors LEP-tier intake during an OUTAGE, and an outage is any
cause meaning the model did not answer. Collapsing them cost the
leading edge of every outage: with only `breaker_open` triggering, the
first four LEP cards of a dead-provider run sealed `transport_error`
before the breaker's sample floor was reached, and a door measured them
sorting BEHIND the later ones — 4 of 8 unfloored.

A CARD, NOT A REPORT: the tier is the strongest tier among the card's
reports (`min` over the law-order position). That is not de-duplication
— it is the rule. A merged card carrying one LEP report keeps the floor.
"""
from __future__ import annotations

from contextlib import contextmanager
import uuid

try:
    from psycopg.pq import TransactionStatus as _PgTransactionStatus
    _PG_TX_IDLE = _PgTransactionStatus.IDLE
    _PG_TX_INTRANS = _PgTransactionStatus.INTRANS
except ImportError:  # pragma: no cover — stdlib-only zero-DB test runs
    _PgTransactionStatus = None
    _PG_TX_IDLE = None
    _PG_TX_INTRANS = None

from packages.spine.console.ledger import _canonical_seat_ref_parts
from packages.spine.intake.intake import PRIORITY_ORDER
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant

_INT8_MAX = (1 << 63) - 1

#: Exact PG18 Unicode 16.0 strip regex shared with migration 0171
#: (`spine.canonical_operator_ref`): all 137,994 assigned non-Cn stripped code
#: points, all official Unicode 16.0 Default_Ignorable_Code_Point Cn ranges
#: (U+2065, U+FFF0..U+FFF8, U+E0000..U+E0FFF), and all 66 Unicode noncharacters
#: (U+FDD0..U+FDEF and U+nFFFE..U+nFFFF across Planes 0..16, leaving visible
#: U+FFFC and U+FFFD untouched).
_SQL_STRIP_SEAT_RE = (
    r"E'[\u0001-\u0020\u007F-\u00A0\u00AD\u0600-\u0605\u061C\u06DD\u070F"
    r"\u0890-\u0891\u08E2\u1680\u180E\u2000-\u200F\u2028-\u202F\u205F-\u206F"
    r"\u3000\uE000-\uF8FF\uFEFF\uFFF9-\uFFFB\U000110BD\U000110CD"
    r"\U00013430-\U0001343F\U0001BCA0-\U0001BCA3\U0001D173-\U0001D17A"
    r"\U000E0001\U000E0020-\U000E007F\U000F0000-\U000FFFFF"
    r"\U00100000-\U0010FFFF\u034F\u115F\u1160\u17B4\u17B5\u180B-\u180D"
    r"\u180F\u3164\uFE00-\uFE0F\uFFA0\U000E0100-\U000E01EF\u2800"
    r"\U00013441\U00013442\U00016FE4\U0001BC9D\U0001D159\uFDD0-\uFDEF"
    r"\uFFF0-\uFFF8\uFFFE-\uFFFF\U0001FFFE-\U0001FFFF\U0002FFFE-\U0002FFFF"
    r"\U0003FFFE-\U0003FFFF\U0004FFFE-\U0004FFFF\U0005FFFE-\U0005FFFF"
    r"\U0006FFFE-\U0006FFFF\U0007FFFE-\U0007FFFF\U0008FFFE-\U0008FFFF"
    r"\U0009FFFE-\U0009FFFF\U000AFFFE-\U000AFFFF\U000BFFFE-\U000BFFFF"
    r"\U000CFFFE-\U000CFFFF\U000DFFFE-\U000DFFFF\U000E0000-\U000E0FFF"
    r"\U000EFFFE-\U000EFFFF]+'"
)


def _safe_uuid_str(value: uuid.UUID, *, field: str) -> str:
    """Validate an exact `uuid.UUID` instance without crashing on synthetic
    uninitialized `uuid.UUID.__new__(uuid.UUID)` objects (#3496, #3641)."""
    try:
        v_int = uuid.UUID.int.__get__(value, uuid.UUID)
    except AttributeError:
        raise ValueError(
            f"{field} must be a valid UUID, got malformed UUID"
        ) from None
    if type(v_int) is not int or not (0 <= v_int < (1 << 128)):
        raise ValueError(
            f"{field} must be a valid UUID, got malformed UUID"
        )
    return str(uuid.UUID(int=v_int))


def canonical_operator_ref(raw: object) -> str | None:
    """Canonicalize an operator handle, seat ref, or UUID for W6-3 comparison
    with 100% Unicode 16.0 parity to `spine.canonical_operator_ref` (0171,
    issue #2252) and `console.ledger._canonical_seat_ref_parts`.

    Strips all C*, Z*, `str.isspace()`, and non-Cf `Default_Ignorable` /
    blank-filler code points before and after NFKC, applies Unicode casefold,
    peels outer `{}` / `urn:uuid:` / `uuid:` / `urn:` wrappers without
    collapsing interior braces, and canonicalizes dashed or compact 32-hex
    UUIDs to lowercase `8-4-4-4-12` while leaving non-UUID handles intact.
    """
    if type(raw) is uuid.UUID:
        try:
            return _safe_uuid_str(raw, field="raw")
        except ValueError:
            return None
    parts = _canonical_seat_ref_parts(raw)
    return parts[0] if parts is not None else None


def _validate_explicit_ref(
    value: object,
    *,
    field: str,
    allow_uuid: bool = False,
) -> tuple[str | None, bool]:
    """Validate an optional explicit caller identity argument (`reader_seat`,
    `operator_ref`, `operator_id`) using exact type checks (rejecting
    adversarial `str` / `uuid.UUID` subclasses and uninitialized `UUID`s).

    Returns ``(sql_raw_val, is_unparseable)``:
      - ``value is None`` -> ``(None, False)`` (omitted / World-0 unset).
      - Valid ``uuid.UUID`` -> ``(canonical_uuid_str, False)``.
      - Valid non-empty NUL-free ``str`` that canonicalizes -> ``(value, False)``
        (raw string preserved so SQL checks exact raw handle on active-shield
        exemption and exact-case cleaned handle on `#3724` per-operator matching).
      - Any non-``None`` ``str`` containing NUL or canonicalizing to ``None``
        (e.g. ``''``, ``'   '``, ``'\\u2800'``, ``'\\u200b'``) -> ``(None, True)``
        so elevated cards fail CLOSED without passing NUL to PostgreSQL.
    """
    if value is None:
        return (None, False)
    if allow_uuid and type(value) is uuid.UUID:
        return (_safe_uuid_str(value, field=f"triage_order {field}"), False)
    if type(value) is not str:
        expected = (
            "an exact str, uuid.UUID, or None"
            if allow_uuid
            else "an exact str or None"
        )
        raise ValueError(f"triage_order {field} must be {expected}")
    if "\x00" in value or _canonical_seat_ref_parts(value) is None:
        return (None, True)
    return (value, False)


@contextmanager
def _read_snapshot(conn, *, action: str):
    """Run read queries cleanly without leaking `IDLE -> INTRANS` (#3319).

    - Closed or `INERROR`/`ACTIVE`/`UNKNOWN`: fails closed with `RuntimeError`.
    - `autocommit=False` + `IDLE`: wraps in a `REPEATABLE READ, READ ONLY`
      `conn.transaction()` returning `conn` cleanly to `IDLE` on both return
      and exception.
    - `INTRANS` (caller-owned tx), `autocommit=True`, or offline test doubles /
      `MagicMock`: runs directly on `conn`.
    """
    if getattr(conn, "closed", False) is True:
        raise RuntimeError(f"{action} refused: database connection is closed")
    if getattr(conn, "broken", False) is True:
        raise RuntimeError(f"{action} refused: database connection is broken")
    info = getattr(conn, "info", None)
    tx_status = getattr(info, "transaction_status", None) if info is not None else None
    if _PgTransactionStatus is not None and isinstance(tx_status, _PgTransactionStatus):
        if tx_status == _PG_TX_IDLE:
            if getattr(conn, "autocommit", None) is False:
                with conn.transaction():
                    with conn.cursor() as cur:
                        cur.execute(
                            "SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY"
                        )
                    yield
                return
            yield
            return
        if tx_status == _PG_TX_INTRANS:
            yield
            return
        raise RuntimeError(
            f"{action} refused: connection transaction_status is "
            f"{tx_status!r} (expected IDLE or INTRANS)"
        )
    yield

#: THE RULE NOW LIVES IN ONE PLACE — `spine.card_triage_signals` and
#: `spine.triage_rank` (migration 0018). It used to live only here, and
#: `console.queue` grew a SECOND ranking that contradicted it: it hoisted
#: every LEP card unconditionally, which the paragraph above refuses in
#: so many words, and it had no notion of a refusal at all, so a refused
#: card sorted `normal` — into the quiet inbox §5.1a(iii) exists to
#: prevent, on the one surface the law is about.
#:
#: Copying the rule into the view would have made a third truth. So the
#: rule moved out and both became consumers. THE WITNESSES IN
#: `test_triage.py` ARE THE PROOF THE MOVE WAS FAITHFUL: they were
#: written against the behaviour, they are not touched by this change,
#: and they must stay green.
_ORDER_SQL = f"""
WITH
params(
    tenant_id,
    row_limit,
    explicit_seat,
    explicit_ref,
    explicit_op_id,
    explicit_unparseable,
    strip_re
) AS (
    VALUES (
        %s::pg_catalog.uuid,
        %s::pg_catalog.int8,
        %s::pg_catalog.text,
        %s::pg_catalog.text,
        %s::pg_catalog.text,
        %s::pg_catalog.bool,
        {_SQL_STRIP_SEAT_RE}::pg_catalog.text
    )
),
raw_claims(raw_val, is_guc) AS (
    SELECT v.raw_val, v.is_guc
    FROM params p
    CROSS JOIN LATERAL (
        VALUES
            (pg_catalog.current_setting('app.reader_seat'::pg_catalog.text, true), true),
            (pg_catalog.current_setting('app.operator_ref'::pg_catalog.text, true), true),
            (pg_catalog.current_setting('app.reader_operator_id'::pg_catalog.text, true), true),
            (pg_catalog.current_setting('app.operator_id'::pg_catalog.text, true), true),
            (p.explicit_seat, false),
            (p.explicit_ref, false),
            (p.explicit_op_id, false)
    ) AS v(raw_val, is_guc)
),
parsed_claims(raw_val, is_guc, exact_clean, canon_val, is_uuid) AS MATERIALIZED (
    SELECT
        rc.raw_val,
        rc.is_guc,
        CASE
            WHEN rc.raw_val IS NULL THEN NULL::pg_catalog.text
            ELSE NULLIF(
                pg_catalog.regexp_replace(
                    pg_catalog.normalize(
                        pg_catalog.regexp_replace(
                            rc.raw_val,
                            p.strip_re,
                            ''::pg_catalog.text,
                            'g'::pg_catalog.text
                        ),
                        'NFKC'::pg_catalog.text
                    ),
                    p.strip_re,
                    ''::pg_catalog.text,
                    'g'::pg_catalog.text
                ),
                ''::pg_catalog.text
            )
        END AS exact_clean,
        cn.canon_val,
        (
            cn.canon_val IS NOT NULL
            AND cn.canon_val OPERATOR(pg_catalog.~)
                '^[0-9a-f]{{8}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{12}}$'::pg_catalog.text
        ) AS is_uuid
    FROM raw_claims rc
    CROSS JOIN params p
    CROSS JOIN LATERAL (
        SELECT spine.canonical_operator_ref(rc.raw_val) AS canon_val
    ) AS cn
),
valid_claims(raw_val, exact_clean, canon_val, is_uuid) AS MATERIALIZED (
    SELECT pc.raw_val, pc.exact_clean, pc.canon_val, pc.is_uuid
    FROM parsed_claims pc
    WHERE pc.canon_val IS NOT NULL
),
caller_state(has_claim, has_unparseable) AS MATERIALIZED (
    SELECT
        EXISTS (SELECT 1 FROM valid_claims),
        (
            (SELECT p.explicit_unparseable FROM params p)
            OR EXISTS (
                SELECT 1
                FROM parsed_claims pc
                WHERE pc.is_guc
                  AND pc.raw_val IS NOT NULL
                  AND pc.raw_val OPERATOR(pg_catalog.<>) ''::pg_catalog.text
                  AND pc.canon_val IS NULL
            )
        )
),
exact_ops(
    op_id_text,
    handle,
    handle_exact,
    handle_canon,
    handle_is_uuid,
    active,
    is_shield
) AS MATERIALIZED (
    SELECT
        pg_catalog.lower(o.operator_id::pg_catalog.text),
        o.handle,
        NULLIF(
            pg_catalog.regexp_replace(
                pg_catalog.normalize(
                    pg_catalog.regexp_replace(
                        o.handle,
                        p.strip_re,
                        ''::pg_catalog.text,
                        'g'::pg_catalog.text
                    ),
                    'NFKC'::pg_catalog.text
                ),
                p.strip_re,
                ''::pg_catalog.text,
                'g'::pg_catalog.text
            ),
            ''::pg_catalog.text
        ),
        hc.handle_canon,
        (
            hc.handle_canon IS NOT NULL
            AND hc.handle_canon OPERATOR(pg_catalog.~)
                '^[0-9a-f]{{8}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{12}}$'::pg_catalog.text
        ),
        o.active,
        EXISTS (
            SELECT 1
            FROM spine.operator_roles r
            WHERE r.tenant_id OPERATOR(pg_catalog.=) o.tenant_id
              AND r.handle OPERATOR(pg_catalog.=) o.handle
              AND r.role OPERATOR(pg_catalog.=) ANY (
                  ARRAY['shield_officer'::pg_catalog.text,
                        'shield_backup'::pg_catalog.text]
              )
        )
    FROM spine.operators o
    JOIN params p
      ON o.tenant_id OPERATOR(pg_catalog.=) p.tenant_id
    CROSS JOIN LATERAL (
        SELECT spine.canonical_operator_ref(o.handle) AS handle_canon
    ) AS hc
)
SELECT g.card_id, g.tier_rank, g.degraded, g.refused
FROM spine.card_triage_signals g
CROSS JOIN caller_state cs
CROSS JOIN params p
WHERE g.tenant_id OPERATOR(pg_catalog.=) %s
  AND g.base OPERATOR(pg_catalog.=) 'triage_review'::pg_catalog.text
  AND NOT EXISTS (
      SELECT 1
      FROM spine.cards c
      WHERE c.tenant_id OPERATOR(pg_catalog.=) g.tenant_id
        AND c.card_id OPERATOR(pg_catalog.=) g.card_id
        AND (cs.has_unparseable OR cs.has_claim)
        AND EXISTS (
            SELECT 1
            FROM spine.reports e
            WHERE e.tenant_id OPERATOR(pg_catalog.=) c.tenant_id
              AND e.card_id OPERATOR(pg_catalog.=) c.card_id
              AND e.shield_level OPERATOR(pg_catalog.=) 'elevated'::pg_catalog.text
        )
        AND (
            -- Arm A: any unparseable caller claim fails CLOSED on ALL elevated cards.
            cs.has_unparseable
            -- Arm B: pre-routing elevated cards (implicated_refs IS NULL or '{{}}')
            -- are visible ONLY when EVERY valid caller claim resolves to an active
            -- shield operator via exact raw handle or exact operator_id UUID (#3724).
            OR (
                (
                    c.implicated_refs IS NULL
                    OR pg_catalog.cardinality(c.implicated_refs) OPERATOR(pg_catalog.=) 0
                )
                AND EXISTS (
                    SELECT 1
                    FROM valid_claims vc
                    WHERE NOT EXISTS (
                        SELECT 1
                        FROM exact_ops eo
                        WHERE eo.active
                          AND eo.is_shield
                          AND (
                              eo.handle OPERATOR(pg_catalog.=) vc.raw_val
                              OR (vc.is_uuid AND eo.op_id_text OPERATOR(pg_catalog.=) vc.canon_val)
                          )
                    )
                )
            )
            -- Arm C: post-routing populated implicated_refs — fail closed on corrupted
            -- NULL/blank elements, direct match, or per-operator-row match (#3724 /
            -- console/ledger.py:606-644, zero cross-row handle fusion).
            OR (
                c.implicated_refs IS NOT NULL
                AND pg_catalog.cardinality(c.implicated_refs) OPERATOR(pg_catalog.<>) 0
                AND EXISTS (
                    SELECT 1
                    FROM pg_catalog.unnest(c.implicated_refs) AS raw_imp(ref)
                    CROSS JOIN LATERAL (
                        SELECT
                            raw_imp.ref,
                            CASE
                                WHEN raw_imp.ref IS NULL THEN NULL::pg_catalog.text
                                ELSE NULLIF(
                                    pg_catalog.regexp_replace(
                                        pg_catalog.normalize(
                                            pg_catalog.regexp_replace(
                                                raw_imp.ref,
                                                p.strip_re,
                                                ''::pg_catalog.text,
                                                'g'::pg_catalog.text
                                            ),
                                            'NFKC'::pg_catalog.text
                                        ),
                                        p.strip_re,
                                        ''::pg_catalog.text,
                                        'g'::pg_catalog.text
                                    ),
                                    ''::pg_catalog.text
                                )
                            END AS exact_clean,
                            spine.canonical_operator_ref(raw_imp.ref) AS canon_val
                    ) AS imp
                    CROSS JOIN LATERAL (
                        SELECT (
                            imp.canon_val IS NOT NULL
                            AND imp.canon_val OPERATOR(pg_catalog.~)
                                '^[0-9a-f]{{8}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{4}}-[0-9a-f]{{12}}$'::pg_catalog.text
                        ) AS is_uuid
                    ) AS imp_u
                    WHERE imp.ref IS NULL
                       OR imp.canon_val IS NULL
                       OR EXISTS (
                           SELECT 1
                           FROM valid_claims vc
                           WHERE
                               (vc.is_uuid AND imp_u.is_uuid
                                AND vc.canon_val OPERATOR(pg_catalog.=) imp.canon_val)
                               OR (
                                   NOT vc.is_uuid AND NOT imp_u.is_uuid
                                   AND (
                                       vc.exact_clean OPERATOR(pg_catalog.=) imp.exact_clean
                                       OR (
                                           vc.canon_val OPERATOR(pg_catalog.=) imp.canon_val
                                           AND NOT (
                                               EXISTS (
                                                   SELECT 1 FROM exact_ops e1
                                                   WHERE NOT e1.handle_is_uuid
                                                     AND e1.handle_exact OPERATOR(pg_catalog.=) vc.exact_clean
                                               )
                                               AND EXISTS (
                                                   SELECT 1 FROM exact_ops e2
                                                   WHERE NOT e2.handle_is_uuid
                                                     AND e2.handle_exact OPERATOR(pg_catalog.=) imp.exact_clean
                                               )
                                           )
                                       )
                                   )
                               )
                               OR EXISTS (
                                   SELECT 1
                                   FROM exact_ops eo
                                   WHERE (
                                       (vc.is_uuid AND (
                                           eo.op_id_text OPERATOR(pg_catalog.=) vc.canon_val
                                           OR (eo.handle_is_uuid AND eo.handle_canon OPERATOR(pg_catalog.=) vc.canon_val)
                                       ))
                                       OR (NOT vc.is_uuid AND NOT eo.handle_is_uuid AND (
                                           eo.handle_exact OPERATOR(pg_catalog.=) vc.exact_clean
                                           OR (
                                               eo.handle_canon OPERATOR(pg_catalog.=) vc.canon_val
                                               AND NOT EXISTS (
                                                   SELECT 1 FROM exact_ops e_vc
                                                   WHERE NOT e_vc.handle_is_uuid
                                                     AND e_vc.handle_exact OPERATOR(pg_catalog.=) vc.exact_clean
                                               )
                                           )
                                       ))
                                   )
                                   AND (
                                       (imp_u.is_uuid AND (
                                           eo.op_id_text OPERATOR(pg_catalog.=) imp.canon_val
                                           OR (eo.handle_is_uuid AND eo.handle_canon OPERATOR(pg_catalog.=) imp.canon_val)
                                       ))
                                       OR (NOT imp_u.is_uuid AND NOT eo.handle_is_uuid AND (
                                           eo.handle_exact OPERATOR(pg_catalog.=) imp.exact_clean
                                           OR (
                                               eo.handle_canon OPERATOR(pg_catalog.=) imp.canon_val
                                               AND NOT EXISTS (
                                                   SELECT 1 FROM exact_ops e_imp
                                                   WHERE NOT e_imp.handle_is_uuid
                                                     AND e_imp.handle_exact OPERATOR(pg_catalog.=) imp.exact_clean
                                               )
                                           )
                                       ))
                                   )
                               )
                       )
                )
            )
        )
  )
ORDER BY EXISTS (
             -- A running emergency stands before every other card.
             SELECT 1
             FROM spine.cards live
             WHERE live.tenant_id OPERATOR(pg_catalog.=) g.tenant_id
               AND live.card_id OPERATOR(pg_catalog.=) g.card_id
               AND live.overlay OPERATOR(pg_catalog.=) ANY (
                   ARRAY['engaged'::pg_catalog.text,
                         'contact_attempted'::pg_catalog.text])
         ) DESC,
         spine.triage_rank(g.tier_rank, g.degraded, g.refused),
         created_at, card_id
LIMIT (SELECT p.row_limit FROM params p)
"""


def triage_order(
    conn,
    *,
    tenant_id: str,
    limit: int = 100,
    reader_seat: str | None = None,
    operator_ref: str | None = None,
    operator_id: str | uuid.UUID | None = None,
) -> list[dict]:
    """Cards in `triage_review`, in §5.1a(iv)'s order, enforcing Floor-2 W6-3
    existence-scoping across both the view layer (`spine.card_triage_signals`)
    and tenant-scoped `spine.operators` `handle` <-> `operator_id` alias
    expansion (#2252).

    Returns dicts carrying the tier (`tripwire_lexicon` for a live emergency
    hold too) and whether the floor applied, so a
    caller (and an operator) can see WHY a card sits where it does. A
    queue that reorders itself without saying why is not something a
    person can trust at 2 AM.
    """
    # **THE EXTRACTION MADE THE SESSION GUC LOAD-BEARING, AND SAID
    # NOTHING.** Before 0018 this read `FROM spine.cards WHERE tenant_id
    # = %s` as the application role — superuser, RLS bypassed — so the
    # PARAMETER alone chose the set. It now reads a DEFINER view owned by
    # a NOBYPASSRLS role, so the rows are also filtered by
    # `spine.current_tenant()`, a session GUC. A door measured what that
    # costs when the two disagree:
    #
    #     GUC=T2, triage_order(tenant_id=T1) -> 0 cards   (was 3)
    #     GUC unset, triage_order(tenant_id=T1) -> 0 cards
    #
    # 0018's header called the double filter "fail-closed". On the §5.1a
    # TRIAGE QUEUE, failing closed means an EMPTY SAFETY QUEUE — a
    # caller that forgot to set the context is shown no work at all, at
    # exactly the hour §5.1a(iv) exists for. That is worse than a
    # mis-sorted queue, and it would look like a quiet morning.
    #
    # `order.py`'s nineteen witnesses cannot see this: they set the GUC
    # once in `setUpClass` to the same tenant they pass as the parameter,
    # so they are structurally incapable of telling parameter-filtering
    # from GUC-filtering. `1b0dce6` called them "the proof the extraction
    # is faithful"; they are proof on every axis except the one it
    # changed. So the divergence is refused HERE, loudly, rather than
    # answered with silence.
    # **THIS CARRIED ITS OWN COPY OF THE LAW AND A DOOR FOUND IT.** With
    # the GUC UNSET this said "the session context is None" — verbatim
    # the message `packages/spine/tenancy.py` was built to replace,
    # because a message about a tenant called None does not tell an
    # operator which SETTING to fix. The reasoning above is unchanged
    # and still right; only the refusal is shared now, so there is ONE
    # of it. An empty triage queue still reads as a quiet morning.
    if type(tenant_id) is uuid.UUID:
        tenant_id = _safe_uuid_str(tenant_id, field="tenant_id")
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    with _read_snapshot(conn, action="triage.order.triage_order"):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if type(limit) is not int or limit < 1 or limit > _INT8_MAX:
                raise ValueError(
                    "triage_order limit must be an integer between 1 and "
                    "2**63 - 1"
                )
            explicit_seat, seat_unp = _validate_explicit_ref(
                reader_seat, field="reader_seat"
            )
            explicit_ref, ref_unp = _validate_explicit_ref(
                operator_ref, field="operator_ref"
            )
            explicit_op_id, op_id_unp = _validate_explicit_ref(
                operator_id, field="operator_id", allow_uuid=True
            )
            explicit_unparseable = bool(seat_unp or ref_unp or op_id_unp)
            cur.execute(
                _ORDER_SQL,
                (
                    tenant_id,
                    limit,
                    explicit_seat,
                    explicit_ref,
                    explicit_op_id,
                    explicit_unparseable,
                    tenant_id,
                ),
            )
            return [{"card_id": str(card_id),
                     "tier": PRIORITY_ORDER[rank - 1],   # array_position is 1-based
                     # BOTH clauses, and reported so the operator can see
                     # WHY: a door found `refused` computed and never
                     # selected, so a card hoisted by §5.1a(iii) came back
                     # `floored=False`.
                     "floored": bool(degraded or refused)}
                    for card_id, rank, degraded, refused in cur.fetchall()]
