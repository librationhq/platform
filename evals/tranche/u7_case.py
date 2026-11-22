"""Grade only the packet actually consumed on this fictional tranche card."""
from typing import get_args

from evals.tranche import u7_capture
from packages.spine.understand.contracts import Abstained, U7PacketDraft


CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))


def sealed_step(conn, tenant, card, declared, authored):
    # A step may have sealed an abstention without ever returning a packet.
    # A kind comparison only needs one Boolean, never the provider's detail.
    want = authored.get("confidence")
    number = float(want) if isinstance(want, (int, float)) and 0 <= want <= 1 else None
    rows = conn.execute(
        "SELECT a.run_id, a.output->>'abstained', a.output->>'cause', "
        "(a.output->>'failure_kind') IS NOT DISTINCT FROM %s, "
        "CASE WHEN jsonb_typeof(a.output->'confidence') = 'number' THEN "
        "COALESCE(a.output->'confidence' = to_jsonb(%s::double precision), false) END "
        "FROM spine.ai_runs a JOIN spine.tenants t USING (tenant_id) "
        "WHERE t.synthetic AND a.tenant_id=%s AND a.card_id=%s AND a.step='u7'",
        ((declared or {}).get("kind"), number, tenant, card)).fetchall()
    if len(rows) != 1:
        return None
    run, abstained, cause, kind_matches, confidence_matches = rows[0]
    return str(run), abstained == "true", cause, kind_matches, confidence_matches


def _field_result(name, want, fact, is_absent, confidence_matches):
    """Return a measured comparison or None if the acquired fact cannot decide."""
    if not fact or fact.get("kind") == "unknown":
        return None
    kind = fact["kind"]
    if kind == "omitted":
        # The bound dictionary positively lacked the key. Only an accepted
        # packet has the native contract's documented default for that key.
        field = U7PacketDraft.model_fields[name]
        if field.is_required():
            return None
        default = field.get_default(call_default_factory=True)
        if is_absent(want):
            return default is None
        return want == default
    if is_absent(want):
        return kind == "null"
    if name == "confidence":
        # The accepted contract normalizes numeric strings and booleans. Only
        # the equality judgment on this exact seal is needed outside SQL.
        return confidence_matches
    if kind == "null":
        return want == []  # compare() treats a null list as empty
    return fact.get("equals_authored")


def grade(authored, declared, seal, packet, capture, receipt, is_absent):
    disagreements, unknown = [], []
    if seal is None:
        return [], ["u7"]
    run, abstained, cause, kind_matches, confidence_matches = seal
    if (packet.get("run_id") not in (None, run) or capture.get("run_id") not in (None, run)
            or (capture.get("report_id") and packet.get("report_id") != capture["report_id"])):
        return [], ["u7"]

    if declared is not None:
        want = declared.get("cause")
        expected = want if isinstance(want, str) and want in CAUSES else "unknown"
        if not abstained:
            disagreements.append(f"u7: the case says it abstains ({expected}), the machine produced a claim")
        else:
            if cause != want:
                observed = cause if cause in CAUSES else "unknown"
                disagreements.append(f"u7: case says cause {expected!r}, the machine says {observed!r}")
            if "kind" in declared and not kind_matches:
                disagreements.append("u7: abstention kind differs from the declaration")
    elif abstained and authored:
        label = cause if cause in CAUSES else "unknown"
        disagreements.append(f"u7: the case expects a claim, the machine ABSTAINED ({label})")
    elif not abstained:
        bound = packet.get("status") == "accepted" and packet.get("run_id") == run and packet.get("report_id")
        facts = packet.get("fields", {}) if bound else {}
        for name, want in authored.items():
            if name == u7_capture.FIELD or want is None:
                continue
            if name not in U7PacketDraft.model_fields:
                unknown.append("u7")
                continue
            if isinstance(want, dict) and not is_absent(want):
                disagreements.append(f"u7.{name}: malformed absence declaration")
                continue
            result = _field_result(name, want, facts.get(name), is_absent, confidence_matches)
            if result is False:
                disagreements.append(f"u7.{name}: differs from the authored expectation")
            elif result is None:
                unknown.append(f"u7.{name}")

    if receipt == "wrong":
        disagreements.append("u7.source_and_timestamp: differs from the received report header")
    elif receipt != "correct":
        unknown.append("u7.source_and_timestamp")
    return disagreements, sorted(set(unknown))
