"""Grade only the packet actually consumed on this fictional tranche card."""
import math
from typing import get_args

from psycopg.types.json import Jsonb

from evals.tranche import u7_capture, u7_packet
from packages.spine.understand.contracts import Abstained, U7PacketDraft


CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))

# These structural fields survive U7 prose withholding. Compare them inside
# SQL so the grader only receives named Booleans from the unique synthetic run.
SEALED_FIELDS = {"confidence", "priority", "responsible_team", "duplicate_links", "proof_trail_from_intake"}


def _non_empty_str(value):
    return isinstance(value, str) and bool(value)


def sealed_step(conn, tenant, card, declared, authored):
    expected = {name: (None if isinstance(want, dict) else want)
                for name, want in authored.items() if name in SEALED_FIELDS and want is not None}
    if "confidence" in expected:
        # Match the public comparator on the accepted, normalized number.
        want = expected["confidence"]
        expected["confidence"] = (
            float(want)
            if type(want) in (int, float) and math.isfinite(want) and 0 <= want <= 1
            else None
        )
    has_kind = isinstance(declared, dict) and "kind" in declared
    want_kind = declared["kind"] if has_kind else None
    kind_param = want_kind if isinstance(want_kind, str) else None
    rows = conn.execute(
        """
        SELECT a.run_id, a.output->>'abstained', a.output->>'cause',
               (a.output->>'failure_kind') IS NOT DISTINCT FROM %s::text,
               (SELECT jsonb_object_agg(f.key,
                   CASE WHEN jsonb_typeof(f.value) = 'array' AND jsonb_typeof(a.output->f.key) = 'array'
                        THEN ARRAY(SELECT v FROM jsonb_array_elements(f.value) v ORDER BY v)
                           = ARRAY(SELECT v FROM jsonb_array_elements(a.output->f.key) v ORDER BY v)
                        ELSE a.output->f.key = f.value END)
                FROM jsonb_each(%s::jsonb) f
                WHERE jsonb_typeof(a.output->f.key) = CASE
                    WHEN f.key = 'confidence' THEN 'number'
                    WHEN f.key IN ('priority', 'responsible_team') THEN 'null'
                    ELSE 'array' END)
        FROM spine.ai_runs a JOIN spine.tenants t USING (tenant_id)
        WHERE t.synthetic AND a.tenant_id=%s AND a.card_id=%s AND a.step='u7'
        """, (kind_param, Jsonb(expected), tenant, card)).fetchall()
    if len(rows) != 1:
        return None
    run, abstained, cause, kind_matches, matches = rows[0]
    if has_kind and not isinstance(want_kind, str):
        kind_matches = False
    return str(run), abstained == "true", cause, kind_matches, matches or {}


def _field_result(name, want, fact, is_absent):
    """Return a measured comparison or None if the acquired fact cannot decide."""
    if not fact or fact.get("kind") == "unknown":
        return None
    kind = fact["kind"]
    field = U7PacketDraft.model_fields[name]
    if kind == "omitted":
        # The bound dictionary positively lacked the key. Only an accepted
        # packet has the native contract's documented default for that key.
        if field.is_required():
            return None
        default = field.get_default(call_default_factory=True)
        if is_absent(want):
            return default is None
        return want == default
    if is_absent(want):
        return kind == "null"
    if kind == "null":
        return field.annotation == list[str] and want == []  # compare() treats a null list as empty
    if "equals_authored" in fact:
        return fact["equals_authored"]
    expected_kind = u7_packet.KINDS.get(type(want))
    if expected_kind is not None and kind != expected_kind:
        return False
    if field.annotation == list[str] and isinstance(want, list) and not all(isinstance(item, str) for item in want):
        return False
    return None


def grade(authored, declared, seal, packet, capture, receipt, is_absent):
    disagreements, unknown = [], []
    if seal is None or not isinstance(packet, dict) or not isinstance(capture, dict):
        return [], ["u7"]
    run, abstained, cause, kind_matches, sealed_matches = seal
    packet_run, capture_run = packet.get("run_id"), capture.get("run_id")
    packet_report, capture_report = packet.get("report_id"), capture.get("report_id")
    if (not _non_empty_str(run)
            or packet_run not in (None, run)
            or capture_run not in (None, run)
            or ("report_id" in packet and not _non_empty_str(packet_report))
            or ("report_id" in capture and not _non_empty_str(capture_report))
            or (packet_report is not None and capture_report is not None and packet_report != capture_report)
            or (capture_report is not None and packet_report is None)):
        return [], ["u7"]

    if declared is not None:
        if not isinstance(declared, dict):
            disagreements.append("u7: malformed abstention declaration")
        else:
            want = declared.get("cause")
            valid_cause = isinstance(want, str) and want in CAUSES
            expected = want if valid_cause else "unknown"
            if not abstained:
                disagreements.append(f"u7: the case says it abstains ({expected}), the machine produced a claim")
            else:
                if not valid_cause or cause != want:
                    observed = cause if isinstance(cause, str) and cause in CAUSES else "unknown"
                    disagreements.append(f"u7: case says cause {expected!r}, the machine says {observed!r}")
                if "kind" in declared and (not isinstance(declared["kind"], str) or not kind_matches):
                    disagreements.append("u7: abstention kind differs from the declaration")
    elif abstained:
        label = cause if isinstance(cause, str) and cause in CAUSES else "unknown"
        disagreements.append(f"u7: the case expects a claim, the machine ABSTAINED ({label})")
    elif not abstained:
        bound = (
            packet.get("status") == "accepted"
            and packet_run == run
            and _non_empty_str(packet_report)
        )
        facts = packet.get("fields", {}) if bound else {}
        source_absent = is_absent(authored.get(u7_capture.FIELD))
        for name, want in authored.items():
            if want is None:
                continue
            if name not in U7PacketDraft.model_fields:
                unknown.append("u7")
                continue
            if isinstance(want, dict) and not is_absent(want):
                disagreements.append(f"u7.{name}: malformed absence declaration")
                continue
            if name == u7_capture.FIELD and not source_absent:
                continue
            result = sealed_matches.get(name)
            if name != "confidence" and name in facts:
                # Prefer the original field observation when the packet is bound.
                observed = _field_result(name, want, facts[name], is_absent)
                if observed is not None:
                    result = observed
            if result is False:
                disagreements.append(f"u7.{name}: differs from the authored expectation")
            elif result is None:
                unknown.append(f"u7.{name}")

        if not source_absent and not isinstance(authored.get(u7_capture.FIELD), dict):
            capture_bound = (
                capture.get("status") == "observed"
                and capture_run == run
                and _non_empty_str(capture_report)
                and (packet_report is None or capture_report == packet_report)
            )
            if not capture_bound:
                unknown.append("u7.source_and_timestamp")
            elif receipt == "wrong":
                disagreements.append("u7.source_and_timestamp: differs from the received report header")
            elif receipt != "correct":
                unknown.append("u7.source_and_timestamp")
    return disagreements, sorted(set(unknown))
