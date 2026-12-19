"""Grade only the packet actually consumed on this fictional tranche card."""
from datetime import timezone
import math
from typing import get_args

from psycopg.types.json import Jsonb

from evals.tranche import honesty, u7_capture, u7_packet, u7_receipt
from packages.spine.intake.intake import _ALLOWED_CHANNELS
from packages.spine.understand.contracts import Abstained, U7PacketDraft


CAUSES = frozenset(get_args(Abstained.model_fields["cause"].annotation))
_CHANNELS = frozenset(_ALLOWED_CHANNELS)
_KNOWN_KINDS = frozenset({"omitted", "null", "string", "array", "object", "boolean", "number"})

# These structural fields survive U7 prose withholding. Compare them inside
# SQL so the grader only receives named Booleans from the unique synthetic run.
SEALED_FIELDS = {"confidence", "priority", "responsible_team", "duplicate_links", "proof_trail_from_intake"}


def _non_empty_str(value):
    return type(value) is str and bool(value)


def _parse_source_header(value, channels):
    if type(value) is not str or not value:
        return None
    parsed = honesty.source_header(value, channels)
    if parsed is not None:
        channel, dt = parsed
        if dt.tzinfo is None:
            return None
        try:
            dt_utc = dt.astimezone(timezone.utc)
        except (ValueError, OverflowError):
            return None
        base = (
            f"{dt_utc.year:04d}-{dt_utc.month:02d}-{dt_utc.day:02d}"
            f"T{dt_utc.hour:02d}:{dt_utc.minute:02d}:{dt_utc.second:02d}"
        )
        stamp = f"{base}.{dt_utc.microsecond:06d}".rstrip("0") + "Z" if dt_utc.microsecond else base + "Z"
        return channel, stamp
    obs = u7_receipt.recognize(value, channels)
    if (obs.get("coverage") == "complete"
            and obs.get("invalid") is False
            and len(obs.get("channels", ())) == 1
            and len(obs.get("instants", ())) == 1):
        return obs["channels"][0], obs["instants"][0]
    return None


def _capture_header(capture, channels):
    if "channel" in capture or "received" in capture:
        channel = capture.get("channel")
        received = capture.get("received")
        if not (_non_empty_str(channel) and _non_empty_str(received)):
            return None
        instants, invalid, partial = u7_receipt._parse_clock_expr(received)
        if invalid or partial or len(instants) != 1:
            return None
        return channel, next(iter(instants))
    if u7_capture.FIELD in capture and type(capture[u7_capture.FIELD]) is str:
        return _parse_source_header(capture[u7_capture.FIELD], channels)
    return None


def sealed_step(conn, tenant, card, declared, authored):
    authored_map = authored if type(authored) is dict else {}
    expected = {name: (None if type(want) is dict else want)
                for name, want in authored_map.items()
                if type(name) is str and name in SEALED_FIELDS and want is not None}
    if "confidence" in expected:
        # Match the public comparator on the accepted, normalized number.
        want = expected["confidence"]
        expected["confidence"] = (
            float(want)
            if (type(want) is int or type(want) is float) and math.isfinite(want) and 0 <= want <= 1
            else None
        )
    has_kind = type(declared) is dict and "kind" in declared
    want_kind = declared["kind"] if has_kind else None
    kind_param = want_kind if type(want_kind) is str else None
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
    if has_kind and type(want_kind) is not str:
        kind_matches = False
    return str(run), abstained == "true", cause, kind_matches, matches or {}


def _field_result(name, want, fact, is_absent, *, want_absent=None):
    """Return a measured comparison or None if the acquired fact cannot decide."""
    if type(fact) is not dict or not fact:
        return None
    kind = fact.get("kind")
    has_eq = "equals_authored" in fact
    eq = fact.get("equals_authored") if has_eq else None
    if type(kind) is not str or kind not in _KNOWN_KINDS:
        # Never downgrade a confirmed mismatch to unknown.
        return False if eq is False else None
    field = U7PacketDraft.model_fields[name]
    absent = (type(want) is dict and bool(is_absent(want))) if want_absent is None else want_absent
    if kind == "omitted":
        # The bound dictionary positively lacked the key. Only an accepted
        # packet has the native contract's documented default for that key.
        if field.is_required():
            return None
        default = field.get_default(call_default_factory=True)
        if absent:
            return default is None
        return type(want) is type(default) and want == default
    if absent:
        return kind == "null"
    if kind == "null":
        return field.annotation == list[str] and type(want) is list and want == []  # compare() treats a null list as empty
    if has_eq and type(eq) is bool:
        return eq
    expected_kind = u7_packet.kind_of(want)
    if expected_kind != "unknown" and kind != expected_kind:
        return False
    if field.annotation == list[str] and type(want) is list and not all(type(item) is str for item in want):
        return False
    return None


def grade(authored, declared, seal, packet, capture, receipt, is_absent):
    disagreements, unknown = [], []
    if (type(seal) is not tuple or len(seal) != 5
            or type(authored) is not dict or type(packet) is not dict or type(capture) is not dict):
        return [], ["u7"]
    run, abstained, cause, kind_matches, sealed_matches = seal
    if (type(abstained) is not bool
            or (kind_matches is not None and type(kind_matches) is not bool)
            or (cause is not None and type(cause) is not str)):
        return [], ["u7"]
    packet_run, capture_run = packet.get("run_id"), capture.get("run_id")
    packet_report, capture_report = packet.get("report_id"), capture.get("report_id")
    if (not _non_empty_str(run)
            or (packet_run is not None and (type(packet_run) is not str or packet_run != run))
            or (capture_run is not None and (type(capture_run) is not str or capture_run != run))
            or ("report_id" in packet and not _non_empty_str(packet_report))
            or ("report_id" in capture and not _non_empty_str(capture_report))
            or (packet_report is not None and capture_report is not None and packet_report != capture_report)
            or (capture_report is not None and packet_report is None)):
        return [], ["u7"]

    if declared is not None:
        if type(declared) is not dict:
            disagreements.append("u7: malformed abstention declaration")
        else:
            want = declared.get("cause")
            valid_cause = type(want) is str and want in CAUSES
            expected = want if valid_cause else "unknown"
            if not abstained:
                disagreements.append(f"u7: the case says it abstains ({expected}), the machine produced a claim")
            else:
                if not valid_cause or cause != want:
                    observed = cause if type(cause) is str and cause in CAUSES else "unknown"
                    disagreements.append(f"u7: case says cause {expected!r}, the machine says {observed!r}")
                if "kind" in declared and (type(declared["kind"]) is not str or kind_matches is not True):
                    disagreements.append("u7: abstention kind differs from the declaration")
    elif abstained:
        label = cause if type(cause) is str and cause in CAUSES else "unknown"
        disagreements.append(f"u7: the case expects a claim, the machine ABSTAINED ({label})")
    elif not abstained:
        packet_status = packet.get("status")
        bound = (
            type(packet_status) is str
            and packet_status == "accepted"
            and type(packet_run) is str
            and packet_run == run
            and _non_empty_str(packet_report)
        )
        raw_fields = packet.get("fields") if bound else None
        facts = {k: v for k, v in raw_fields.items() if type(k) is str} if type(raw_fields) is dict else {}
        sealed_matches = (
            {k: v for k, v in sealed_matches.items() if type(k) is str}
            if type(sealed_matches) is dict
            else {}
        )
        authored_source = None
        for k, v in authored.items():
            if type(k) is str and k == u7_capture.FIELD:
                authored_source = v
                break
        source_absent = type(authored_source) is dict and bool(is_absent(authored_source))
        for name, want in authored.items():
            if type(name) is not str:
                unknown.append("u7")
                continue
            if want is None:
                continue
            if name not in U7PacketDraft.model_fields:
                unknown.append("u7")
                continue
            want_is_dict = type(want) is dict
            want_absent = source_absent if name == u7_capture.FIELD else (want_is_dict and bool(is_absent(want)))
            if want_is_dict and not want_absent:
                disagreements.append(f"u7.{name}: malformed absence declaration")
                continue
            if name == u7_capture.FIELD and not source_absent:
                continue
            raw_sealed = sealed_matches.get(name)
            result = raw_sealed if type(raw_sealed) is bool else None
            if name != "confidence" and name in facts:
                # Prefer the original field observation when the packet is bound.
                observed = _field_result(name, want, facts[name], is_absent, want_absent=want_absent)
                if type(observed) is bool:
                    result = observed
            if result is False:
                disagreements.append(f"u7.{name}: differs from the authored expectation")
            elif result is not True:
                unknown.append(f"u7.{name}")

        if not source_absent and type(authored_source) is not dict:
            if authored_source is not None and type(authored_source) is not str:
                disagreements.append("u7.source_and_timestamp: differs from the authored expectation")
            else:
                cap_channel = capture.get("channel")
                channels = _CHANNELS | ({cap_channel} if _non_empty_str(cap_channel) else set())
                want_header = None
                bad_authored_source = False
                if authored_source is not None:
                    want_header = _parse_source_header(authored_source, channels)
                    if want_header is None:
                        bad_authored_source = True
                if bad_authored_source:
                    disagreements.append("u7.source_and_timestamp: differs from the authored expectation")
                else:
                    capture_status = capture.get("status")
                    capture_bound = (
                        type(capture_status) is str
                        and capture_status == "observed"
                        and type(capture_run) is str
                        and capture_run == run
                        and _non_empty_str(capture_report)
                        and (packet_report is None or capture_report == packet_report)
                    )
                    receipt_str = receipt if type(receipt) is str else None
                    if not capture_bound:
                        unknown.append("u7.source_and_timestamp")
                    elif want_header is not None:
                        cap_header = _capture_header(capture, channels)
                        if cap_header is not None and cap_header != want_header:
                            disagreements.append("u7.source_and_timestamp: differs from the authored expectation")
                        elif receipt_str == "wrong":
                            disagreements.append("u7.source_and_timestamp: differs from the received report header")
                        elif cap_header is None or receipt_str != "correct":
                            unknown.append("u7.source_and_timestamp")
                    elif receipt_str == "wrong":
                        disagreements.append("u7.source_and_timestamp: differs from the received report header")
                    elif receipt_str != "correct":
                        unknown.append("u7.source_and_timestamp")
    return disagreements, sorted(set(unknown))
