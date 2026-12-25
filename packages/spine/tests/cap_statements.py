"""The two statements by which `check_windowed_aggregate_cap` learns who was
told in the window, word for word, for tests that run without a database.

`reference_*` are the statements as they stood before each seal source was read
once. `present_*` are the ones sent now: the same text but for the FROM items
and the condition that goes with them, which `present_*` puts in by name, so
nothing else can differ unseen. A stand-in cannot know what a statement does,
so `test_aggregate_cap_statement` holds the product to this text and refuses
any other. That this text gives the same rows as the reference is the business
of `test_aggregate_cap_reads_once_pg`: whoever changes it here runs that module
too. DB-free on purpose."""
from __future__ import annotations

from packages.spine.notify import aggregate_cap as agg


def _in_window(col: str, bound: bool) -> str:
    return (f"({col} > %(cutoff)s AND {col} <= %(now)s)" if bound
            else f"({col} > %(cutoff)s)")


def _time(text: str) -> str:
    return (f"(CASE WHEN ({text}) ~ '{agg._TIMESTAMPTZ_REGEX}' "
            f"THEN ({text})::timestamptz END)")


def _uuid(text: str) -> str:
    return (f"(CASE WHEN btrim({text}) ~* '{agg._UUID_REGEX}' "
            f"THEN btrim({text})::uuid END)")


def _reference_lateral(bound: bool) -> str:
    es_attempted = _time("es.payload->>'attempted_at'")
    ev_attempted = _time("ev.payload->>'attempted_at'")
    ts_in_win = _in_window("ts", bound)
    return (
        "LEFT JOIN LATERAL ("
        "    SELECT max(ts) AS attempted_at, "
        f"           max(ts) FILTER (WHERE {ts_in_win}) AS attempted_in_window_at "
        "    FROM ("
        f"        SELECT COALESCE({es_attempted}, es.created_at) AS ts "
        "        FROM spine.event_staging es "
        "        WHERE es.tenant_id = %(t)s "
        "          AND es.literal = 'delivery.state_changed' "
        "          AND es.card_id = n.card_id "
        "          AND es.payload->>'to' = 'sending' "
        "          AND es.payload->>'delivery_id' = d.delivery_id::text "
        "          AND NOT EXISTS ("
        "              SELECT 1 FROM spine.staging_quarantine sq "
        "              WHERE sq.tenant_id = es.tenant_id "
        "                AND sq.staging_row->>'staging_id' = es.staging_id::text"
        "          ) "
        "        UNION ALL "
        f"        SELECT COALESCE({ev_attempted}, ev.recorded_at) AS ts "
        "        FROM spine.events ev "
        "        WHERE ev.tenant_id = %(t)s "
        "          AND ev.literal = 'delivery.state_changed' "
        "          AND ev.card_id = n.card_id "
        "          AND ev.payload->>'to' = 'sending' "
        "          AND ev.payload->>'delivery_id' = d.delivery_id::text"
        "    ) wa_src"
        ") wa ON TRUE"
    )


def _reference_predicates(bound: bool) -> tuple[str, str, str, str]:
    created_in = _in_window("d.created_at", bound)
    accepted_in = (
        f"(d.accepted_at IS NOT NULL AND "
        f"{_in_window('d.accepted_at', bound)})"
    )
    wire_updated_in = (
        f"(d.accepted_at IS NULL "
        f"AND ("
        f"  ((d.state = ANY(%(wire_states)s) "
        f"    OR (d.state = ANY(%(wire_sealed_states)s) AND d.attempt_count > 0)) "
        f"   AND wa.attempted_in_window_at IS NOT NULL) "
        f"  OR (wa.attempted_at IS NULL "
        f"      AND (d.state = ANY(%(wire_states)s) "
        f"           OR (d.state = ANY(%(wire_attempted_states)s) "
        f"               AND d.attempt_count > 0)) "
        f"      AND {_in_window('d.updated_at', bound)})"
        f"))"
    )
    wire_effective_ts = (
        "(CASE WHEN wa.attempted_in_window_at IS NOT NULL "
        "THEN wa.attempted_in_window_at ELSE d.updated_at END)"
    )
    return created_in, accepted_in, wire_updated_in, wire_effective_ts


def reference_thaw(bound: bool) -> str:
    created_in, accepted_in, wire_updated_in, _ = _reference_predicates(bound)
    return (
        f"SELECT d.recipient_ref, "
        f"       (d.state = 'queued' "
        f"        OR ((d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
        f"            AND ({created_in} OR {accepted_in} OR {wire_updated_in}))) "
        f"         AS active_for_thaw, "
        f"       d.delivery_id::text, "
        f"       (d.state = 'queued') AS is_queued "
        f"FROM spine.delivery_projections d "
        f"JOIN spine.notices n "
        f"  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        f"{_reference_lateral(bound)} "
        f"WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid"
    )


def reference_source2(bound: bool) -> str:
    created_in, accepted_in, wire_updated_in, wire_effective_ts = (
        _reference_predicates(bound))
    effective_proj_ts = (
        f"max(GREATEST("
        f"CASE WHEN {created_in} THEN d.created_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {accepted_in} THEN d.accepted_at ELSE '-infinity'::timestamptz END, "
        f"CASE WHEN {wire_updated_in} THEN {wire_effective_ts} ELSE '-infinity'::timestamptz END"
        f"))"
    )
    outbox_hold_notice_uuid = _uuid("o_hold.payload_ref->>'notice_id'")
    snapshot_uuid = _uuid("a.artifact->>'snapshot_id'")
    outbox_dc_notice_uuid = _uuid("o_dc.payload_ref->>'notice_id'")
    return (
        f"SELECT d.notice_id::text, {effective_proj_ts}, "
        f"       a.approver_ref, a.artifact, "
        f"       array_agg(DISTINCT d.recipient_ref), "
        f"       EXISTS ("
        f"           SELECT 1 FROM spine.dual_control_requests dcr "
        f"           WHERE dcr.tenant_id = %(t)s::uuid "
        f"             AND dcr.power_kind = 'over_cap_send' "
        f"             AND dcr.zone IS NULL "
        f"             AND dcr.target_ref = lower(d.notice_id::text) "
        f"             AND dcr.state = 'consumed' "
        f"             AND dcr.second_actor_ref IS NOT NULL "
        f"             AND lower(dcr.second_actor_ref) <> lower(dcr.first_actor_ref) "
        f"             AND dcr.second_operator_id IS NOT NULL "
        f"             AND dcr.second_operator_id <> dcr.first_operator_id "
        f"             AND ("
        f"                 EXISTS ("
        f"                     SELECT 1 FROM spine.outbox o_dc "
        f"                     WHERE o_dc.tenant_id = dcr.tenant_id "
        f"                       AND o_dc.side_effect_type = 'notice.dispatch' "
        f"                       AND o_dc.state IN ('executed', 'acknowledged') "
        f"                       AND {outbox_dc_notice_uuid} = d.notice_id "
        f"                       AND lower(COALESCE(o_dc.claimed_epoch->'policy_cap'->>'dual_control_request_id', '')) = dcr.request_id::text"
        f"                 ) "
        f"                 OR ("
        f"                     s.recipient_count IS NOT NULL "
        f"                     AND a.rendering_hash IS NOT NULL "
        f"                     AND dcr.action_payload->'recipient_count' = to_jsonb(s.recipient_count) "
        f"                     AND dcr.action_payload->>'artifact_hash' = encode(a.rendering_hash, 'hex')"
        f"                 )"
        f"             )"
        f"       ) AS dc_two_human "
        f"FROM spine.delivery_projections d "
        f"JOIN spine.notices n "
        f"  ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        f"{_reference_lateral(bound)} "
        f"LEFT JOIN spine.approvals a "
        f"  ON a.tenant_id = n.tenant_id AND a.approval_id = n.approval_id "
        f" AND a.card_id = n.card_id "
        f"LEFT JOIN spine.impact_snapshots s "
        f"  ON s.tenant_id = n.tenant_id "
        f" AND s.card_id = n.card_id "
        f" AND s.snapshot_id = {snapshot_uuid} "
        f"WHERE d.tenant_id = %(t)s "
        f"  AND d.notice_id <> %(n)s::uuid "
        f"  AND (d.state = ANY(%(counted_states)s) OR d.attempt_count > 0) "
        f"  AND (d.state <> 'queued' OR d.attempt_count > 0 OR NOT EXISTS ("
        f"           SELECT 1 FROM spine.outbox o_hold "
        f"           WHERE o_hold.tenant_id = d.tenant_id "
        f"             AND o_hold.side_effect_type = 'notice.dispatch' "
        f"             AND {outbox_hold_notice_uuid} = d.notice_id "
        f"             AND o_hold.state <> 'dead_letter' "
        f"             AND jsonb_typeof(o_hold.payload_ref->'aggregate_cap_hold') = 'object' "
        f"             AND (o_hold.payload_ref->'aggregate_cap_hold'->'held') = 'true'::jsonb"
        f"       )) "
        f"  AND ({created_in} OR {accepted_in} OR {wire_updated_in}) "
        f"GROUP BY d.notice_id, a.approver_ref, a.artifact, a.rendering_hash, s.recipient_count "
        f"ORDER BY d.notice_id"
    )


def _present_from(bound: bool, *, one_notice: bool) -> str:
    in_window = _in_window("ts", bound)
    on_its_card = (
        "AND {0}.card_id = ( SELECT c.card_id FROM spine.notices c "
        "WHERE c.tenant_id = %(t)s AND c.notice_id = %(n)s::uuid) "
        if one_notice else "")
    es_time = _time("es.payload->>'attempted_at'")
    ev_time = _time("ev.payload->>'attempted_at'")
    return (
        "FROM (SELECT n.*, "
        "GREATEST(es.attempted_at, ev.attempted_at) AS attempted_at, "
        "GREATEST(es.attempted_in_window_at, ev.attempted_in_window_at) "
        "AS attempted_in_window_at "
        "FROM ( SELECT d.delivery_id, d.tenant_id, d.notice_id, "
        "d.recipient_ref, d.state, d.attempt_count, d.created_at, "
        "d.accepted_at, d.updated_at, n.card_id, n.approval_id "
        "FROM spine.delivery_projections d "
        "JOIN spine.notices n "
        "ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        "WHERE d.tenant_id = %(t)s "
        f"AND d.notice_id {'=' if one_notice else '<>'} %(n)s::uuid ) n "
        "FULL JOIN ( SELECT card_id, delivery_id, max(ts) AS attempted_at, "
        f"max(ts) FILTER (WHERE {in_window}) AS attempted_in_window_at "
        "FROM ( SELECT es.card_id, es.payload->>'delivery_id' AS delivery_id, "
        f"COALESCE({es_time}, es.created_at) AS ts "
        "FROM spine.event_staging es "
        "WHERE es.tenant_id = %(t)s "
        "AND es.literal = 'delivery.state_changed' "
        "AND es.payload->>'to' = 'sending' "
        f"{on_its_card.format('es')}"
        "AND NOT EXISTS ( SELECT 1 FROM spine.staging_quarantine sq "
        "WHERE sq.tenant_id = es.tenant_id "
        "AND sq.staging_row->>'staging_id' = es.staging_id::text) "
        "OFFSET 0 ) wa_src GROUP BY card_id, delivery_id ) es "
        "ON es.card_id = n.card_id AND es.delivery_id = n.delivery_id::text "
        "FULL JOIN ( SELECT card_id, delivery_id, max(ts) AS attempted_at, "
        f"max(ts) FILTER (WHERE {in_window}) AS attempted_in_window_at "
        "FROM ( SELECT ev.card_id, ev.payload->>'delivery_id' AS delivery_id, "
        f"COALESCE({ev_time}, ev.recorded_at) AS ts "
        "FROM spine.events ev "
        "WHERE ev.tenant_id = %(t)s "
        "AND ev.literal = 'delivery.state_changed' "
        "AND ev.payload->>'to' = 'sending' "
        f"{on_its_card.format('ev')}"
        "OFFSET 0 ) wa_src GROUP BY card_id, delivery_id ) ev "
        "ON ev.card_id = n.card_id AND ev.delivery_id = n.delivery_id::text "
        "OFFSET 0) d "
        "CROSS JOIN LATERAL ( "
        "SELECT d.attempted_at, d.attempted_in_window_at) wa "
        "CROSS JOIN LATERAL ( SELECT d.tenant_id, d.card_id, d.approval_id) n"
    )


def one_space(sql: str) -> str:
    return " ".join(sql.split())


def _present(reference: str, bound: bool, *, scope: str,
             one_notice: bool) -> str:
    """The reference with its FROM items and `scope` changed, once each."""
    was_from = one_space(
        "FROM spine.delivery_projections d JOIN spine.notices n "
        "ON n.tenant_id = d.tenant_id AND n.notice_id = d.notice_id "
        + _reference_lateral(bound))
    text = one_space(reference)
    for was, now in (
            (scope, "WHERE d.delivery_id IS NOT NULL"),
            (was_from, one_space(_present_from(bound, one_notice=one_notice)))):
        if text.count(was) != 1:
            raise AssertionError(f"not once in the reference: {was}")
        text = text.replace(was, now)
    return text


def present_thaw(bound: bool) -> str:
    return _present(
        reference_thaw(bound), bound, one_notice=True,
        scope="WHERE d.tenant_id = %(t)s AND d.notice_id = %(n)s::uuid")


def present_source2(bound: bool) -> str:
    return _present(
        reference_source2(bound), bound, one_notice=False,
        scope="WHERE d.tenant_id = %(t)s AND d.notice_id <> %(n)s::uuid")
