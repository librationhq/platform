"""Phase 3 [P1] Automatic Harm-Risk Paging Triggers (`3_Engineering.md` §8).

Monitors BOTH required harm-risk signal classes and automatically raises
deduplicated, storm-bounded, zero-PII on-call pages through `spine.pages`:

  * Class A — Model / Understanding Harm-Risk (`subject_kind = 'harm_risk_model'`):
      - `breaker_open`: understanding provider circuit breaker opened in
        `spine.provider_health`.
      - `model_confidence_collapse`: sustained low-confidence / abstention rate
        in `spine.ai_runs` exceeding threshold over a bounded window (excluding
        U5 structural skips `no_recall_producer`).
  * Class B — Notify / Delivery Harm-Risk (`subject_kind = 'harm_risk_notify'`):
      - `notify_send_freeze`: active global or campus send freeze (fail-closed
        if `global_send_freeze` policy row is missing or malformed).
      - `notify_cap_anomaly`: blast-radius cap or aggregate living-audience hold
        blocking urgent/critical/safety-adjacent notices (fail-closed if
        `blast_radius_cap` policy row is missing or malformed).
      - `notify_dead_letter_surge`: dead-lettered outbox rows, expired-lease
        stranded claims, high-retry pending outbox items, or failed / ambiguous
        / stranded-sending rows in `spine.delivery_projections` reaching
        threshold over a bounded window.

Invariants enforced by construction:
  1. Explicit UTC clock (`now: datetime`) required on every public entry point —
     zero hidden wall-clock calls.
  2. Strict tenant isolation: `_canonical(tenant_id)` + literal
     `assert_session_tenant(cur, tenant_id)` on every cursor + explicit
     `tenant_id` predicates on every tenant-scoped query.
  3. Idempotent / deduplicated per episode (`spine.harm_risk_episodes` partial
     unique open episode), immediate re-paging on new distinct conditions or
     resolved-then-reopened episodes, and per-signal-kind storm bounding.
  4. Strict zero-PII guarantee on stored metrics, staged `page.sent` payloads,
     and log lines.
  5. Per-detector isolation: a malformed or failing detector is reported aloud
     and never suppresses sibling detectors or falsely resolves open episodes.
  6. Unconfigured on-call contact or roster is recorded durably and reported
     explicitly rather than silently dropped.
"""
from __future__ import annotations

import json
import logging
import math
import re
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import psycopg

from packages.spine.notify.living_audience import PARK_KIND
from packages.spine.notify.send import SEND_UNKNOWN_SECONDS
from packages.spine.pii import addresses_a_person
from packages.spine.reasons import require_canonical_uuid
from packages.spine.tenancy import assert_session_tenant
from packages.spine.understand.pipeline import BREAKER, BUDGETS, NO_INPUT_KIND
from packages.spine.waiting_alarm import WAITING

log = logging.getLogger(__name__)


def _is_fatal_world_error(conn, exc: BaseException) -> bool:
    """Return True iff `conn` is closed/broken or `exc` (or any exception in
    its `__cause__`, `__context__`, or `ExceptionGroup.exceptions` graph) is
    a fatal outage (`InterfaceError`, `InternalError`, `OSError`, `MemoryError`)."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        return True
    fatal_types = (
        psycopg.InterfaceError,
        psycopg.InternalError,
        OSError,
        MemoryError,
    )
    stack: list[BaseException] = [exc]
    seen: set[int] = set()
    while stack:
        cur = stack.pop()
        if id(cur) in seen:
            continue
        seen.add(id(cur))
        if isinstance(cur, fatal_types):
            return True
        if isinstance(cur, BaseExceptionGroup):
            stack.extend(cur.exceptions)
        if cur.__cause__ is not None:
            stack.append(cur.__cause__)
        if cur.__context__ is not None:
            stack.append(cur.__context__)
    return False

# ── Closed vocabularies (mirrored in migration 0172) ─────────────────────────
MODEL_SUBJECT_KIND = "harm_risk_model"
NOTIFY_SUBJECT_KIND = "harm_risk_notify"
HARM_RISK_SUBJECT_KINDS = frozenset({MODEL_SUBJECT_KIND, NOTIFY_SUBJECT_KIND})

BREAKER_OPEN = "breaker_open"
MODEL_CONFIDENCE_COLLAPSE = "model_confidence_collapse"
NOTIFY_SEND_FREEZE = "notify_send_freeze"
NOTIFY_CAP_ANOMALY = "notify_cap_anomaly"
NOTIFY_DEAD_LETTER_SURGE = "notify_dead_letter_surge"

SIGNAL_CLASS_FOR_KIND: dict[str, str] = {
    BREAKER_OPEN: "model",
    MODEL_CONFIDENCE_COLLAPSE: "model",
    NOTIFY_SEND_FREEZE: "notify",
    NOTIFY_CAP_ANOMALY: "notify",
    NOTIFY_DEAD_LETTER_SURGE: "notify",
}

SUBJECT_KIND_FOR_CLASS: dict[str, str] = {
    "model": MODEL_SUBJECT_KIND,
    "notify": NOTIFY_SUBJECT_KIND,
}

ALL_SIGNAL_KINDS: tuple[str, ...] = (
    BREAKER_OPEN,
    MODEL_CONFIDENCE_COLLAPSE,
    NOTIFY_SEND_FREEZE,
    NOTIFY_CAP_ANOMALY,
    NOTIFY_DEAD_LETTER_SURGE,
)

# ── Strict PII firewall constants ────────────────────────────────────────────
_BANNED_METRIC_KEYS = frozenset({
    "actor_ref",
    "address",
    "body",
    "contact",
    "contact_ref",
    "content",
    "content_text",
    "detail",
    "email",
    "endpoint",
    "member_ref",
    "message",
    "name",
    "person",
    "phone",
    "rationale",
    "reason",
    "recipient",
    "recipient_ref",
    "report_text",
    "reporter_ref",
    "text",
    "thrown_by",
})

_MAX_METRIC_KEYS = 32
_SAFE_TOKEN_RE = re.compile(r"^[A-Za-z0-9._:+/-]{1,64}$")
_SAFE_DEDUP_KEY_RE = re.compile(r"^[A-Za-z0-9._:+/-]{1,128}$")
_SAFE_KEY_RE = re.compile(r"^[a-z][a-z0-9_]{0,47}$")
_PHONE_RUN_RE = re.compile(r"(?:\d[\s()._:/-]*){7,}")
_DIALLING_SCHEME_RE = re.compile(r"(?:^|[^A-Za-z0-9])(?:tel|sms|mailto|callto):", re.I)
_DATED_TOKEN_RE = re.compile(r"^([A-Za-z][A-Za-z0-9._:/-]*)[-_](20\d{6})$")
_BANNED_DATED_PREFIX_SEGMENTS = frozenset({"tel", "sms", "phone", "callto", "mailto"})
_ISO_STAMP_RE = re.compile(
    r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})$"
)


class _ConcurrentEpisodeState(Exception):
    """Internal rollback signal when an episode row moved concurrently."""


class TelemetryMalformedError(ValueError):
    """Raised by a detector when telemetry violates structural invariants."""


@dataclass(frozen=True)
class HarmRiskPolicy:
    """Bounded, explicit thresholds for harm-risk detection and storm control."""

    confidence_window_seconds: int = 900
    confidence_min_samples: int = 5
    confidence_floor: float = float(BUDGETS["min_confidence"])
    confidence_collapse_rate: float = 0.5
    freeze_grace_seconds: int = 300
    cap_retry_threshold: int = 1
    dead_letter_window_seconds: int = 900
    dead_letter_threshold: int = 3
    outbox_retry_surge_attempts: int = 3
    sending_stranded_seconds: int = int(SEND_UNKNOWN_SECONDS)
    storm_window_seconds: int = 3600
    max_pages_per_signal_window: int = 5

    def __post_init__(self) -> None:
        int_mins = (
            ("confidence_window_seconds", self.confidence_window_seconds, 1),
            ("confidence_min_samples", self.confidence_min_samples, 1),
            ("freeze_grace_seconds", self.freeze_grace_seconds, 0),
            ("cap_retry_threshold", self.cap_retry_threshold, 1),
            ("dead_letter_window_seconds", self.dead_letter_window_seconds, 1),
            ("dead_letter_threshold", self.dead_letter_threshold, 1),
            ("outbox_retry_surge_attempts", self.outbox_retry_surge_attempts, 1),
            ("sending_stranded_seconds", self.sending_stranded_seconds, 1),
            ("storm_window_seconds", self.storm_window_seconds, 1),
            ("max_pages_per_signal_window", self.max_pages_per_signal_window, 1),
        )
        for name, value, minimum in int_mins:
            if isinstance(value, bool) or not isinstance(value, int):
                raise ValueError(f"{name} must be an int")
            if value < minimum:
                raise ValueError(f"{name} must be >= {minimum}")
        for name, value in (
            ("confidence_floor", self.confidence_floor),
            ("confidence_collapse_rate", self.confidence_collapse_rate),
        ):
            if (isinstance(value, bool)
                    or not isinstance(value, (int, float))
                    or not math.isfinite(value)):
                raise ValueError(f"{name} must be a finite float in (0, 1]")
            if not (0.0 < float(value) <= 1.0):
                raise ValueError(f"{name} must be in (0, 1]")


@dataclass(frozen=True)
class HarmRiskSignal:
    """One active, deduplicated, PII-free harm-risk condition."""

    signal_class: str
    signal_kind: str
    dedup_key: str
    metrics: dict[str, Any]

    def __post_init__(self) -> None:
        expected_class = SIGNAL_CLASS_FOR_KIND.get(self.signal_kind)
        if expected_class is None:
            raise ValueError(f"unknown harm-risk signal_kind: {self.signal_kind!r}")
        if self.signal_class != expected_class:
            raise ValueError(
                f"signal_class {self.signal_class!r} disagrees with "
                f"signal_kind {self.signal_kind!r}"
            )
        _validate_safe_token(
            self.dedup_key,
            regex=_SAFE_DEDUP_KEY_RE,
            label="harm-risk dedup_key",
        )
        sanitize_harm_risk_metrics(self.metrics)

    @property
    def subject_kind(self) -> str:
        return SUBJECT_KIND_FOR_CLASS[self.signal_class]


def _require_utc(value: datetime, *, label: str = "now") -> datetime:
    if not isinstance(value, datetime) or value.tzinfo is None or value.utcoffset() is None:
        raise ValueError(
            f"{label} must be a timezone-aware datetime (UTC required; "
            "naive clocks are refused)"
        )
    return value.astimezone(timezone.utc)


def _assert_connection_contract(conn) -> None:
    """Require an open, idle connection (`autocommit=True` or `autocommit=False`,
    #3291): each episode write commits independently inside `conn.transaction()`,
    reads outside write transactions use `_read_snapshot(conn)`, and any open
    caller transaction (`INTRANS`/`INERROR`/`ACTIVE`/`UNKNOWN`) or invalid
    transaction status fails closed so a failing detector never poisons a
    caller's transaction or leaves `INTRANS` leaked."""
    if (getattr(conn, "closed", False) is True
            or getattr(conn, "broken", False) is True):
        raise RuntimeError(
            "harm_risk_paging needs an open idle connection"
        )
    info = getattr(conn, "info", None)
    if info is not None:
        status = getattr(info, "transaction_status", None)
        if (type(status) is not psycopg.pq.TransactionStatus
                or status is not psycopg.pq.TransactionStatus.IDLE):
            raise RuntimeError(
                "harm_risk_paging needs an idle connection "
                "(an open or invalid transaction state is active on this connection)"
            )


def _is_valid_dated_token(val: str) -> bool:
    """True when `val` is a safe named token suffixed with a real 2000..2099
    `YYYYMMDD` calendar date (e.g. `fireworks-20261207`) whose prefix carries
    no dialling/phone segment, no digit adjacent to the date separator, and
    at most 2 digits total."""
    m = _DATED_TOKEN_RE.fullmatch(val)
    if m is None:
        return False
    prefix, date_part = m.group(1), m.group(2)
    try:
        datetime.strptime(date_part, "%Y%m%d")
    except ValueError:
        return False
    stripped_prefix = prefix.rstrip("._:/-")
    if not stripped_prefix or not stripped_prefix[-1].isalpha():
        return False
    segments = set(re.split(r"[^a-z0-9]+", prefix.lower()))
    if segments & _BANNED_DATED_PREFIX_SEGMENTS:
        return False
    return not _PHONE_RUN_RE.search(prefix) and sum(ch.isdigit() for ch in prefix) <= 2


def _validate_safe_token(
    val: Any,
    *,
    regex: re.Pattern[str],
    label: str,
) -> None:
    """Fail-closed validation for bounded PII-free tokens (dedup keys & metric
    string tokens): enforces regex, refuses `@`, dialling URIs (`tel:`, `sms:`,
    `mailto:`, `callto:` even after `_`), `addresses_a_person`, and phone-like
    digit runs (exempting only strictly validated 2000..2099 dated tokens)."""
    if not isinstance(val, str) or not regex.fullmatch(val):
        raise ValueError(f"unsafe {label}: {val!r}")
    if "@" in val or _DIALLING_SCHEME_RE.search(val) or addresses_a_person(val):
        raise ValueError(f"person-identifying value refused for {label}")
    if not _is_valid_dated_token(val) and (
        _PHONE_RUN_RE.search(val) or sum(ch.isdigit() for ch in val) >= 7
    ):
        raise ValueError(f"phone-like digit sequence refused for {label}")


def sanitize_harm_risk_metrics(metrics: dict[str, Any]) -> dict[str, Any]:
    """Validate and return a strictly PII-free structured metrics dictionary.

    Refuses banned keys, email/phone/person patterns, non-finite floats, and
    arbitrary prose strings fail-closed so no person data can ever reach
    `spine.harm_risk_episodes.metrics`, `page.sent`, or beat logs.
    """
    if not isinstance(metrics, dict):
        raise ValueError("harm-risk metrics must be a dict")
    if len(metrics) > _MAX_METRIC_KEYS:
        raise ValueError(
            f"harm-risk metrics must carry at most {_MAX_METRIC_KEYS} keys"
        )
    clean: dict[str, Any] = {}
    for key, val in metrics.items():
        if not isinstance(key, str) or not _SAFE_KEY_RE.fullmatch(key):
            raise ValueError(f"invalid harm-risk metric key: {key!r}")
        if key in _BANNED_METRIC_KEYS or (set(key.split("_")) & _BANNED_METRIC_KEYS):
            raise ValueError(f"banned PII-bearing metric key: {key!r}")
        if (addresses_a_person(key)
                or _PHONE_RUN_RE.search(key)
                or sum(ch.isdigit() for ch in key) >= 7):
            raise ValueError(
                f"phone-like digit sequence refused for metric key: {key!r}"
            )
        if val is None or isinstance(val, bool) or isinstance(val, int):
            clean[key] = val
        elif isinstance(val, float):
            if not math.isfinite(val):
                raise ValueError(f"non-finite float for metric {key!r}")
            clean[key] = round(val, 6)
        elif isinstance(val, str):
            if "@" in val or _DIALLING_SCHEME_RE.search(val) or addresses_a_person(val):
                raise ValueError(f"person-identifying value refused for metric {key!r}")
            is_valid_iso = False
            if _ISO_STAMP_RE.fullmatch(val):
                try:
                    parsed = datetime.fromisoformat(val)
                    is_valid_iso = parsed.tzinfo is not None and parsed.utcoffset() is not None
                except ValueError:
                    is_valid_iso = False
            if not is_valid_iso:
                _validate_safe_token(val, regex=_SAFE_TOKEN_RE, label=f"metric {key!r}")
            clean[key] = val
        else:
            raise ValueError(
                f"unsupported metric value type for {key!r}: {type(val).__name__}"
            )
    return clean


# ── Pure deterministic signal evaluators ─────────────────────────────────────
def evaluate_breaker_open(
    *,
    provider: str | None,
    opened_at: datetime | None,
    outcomes: list | None,
    now: datetime,
    policy: HarmRiskPolicy,
) -> HarmRiskSignal | None:
    """Class A: evaluate whether a model provider's circuit breaker is open."""
    now_utc = _require_utc(now, label="now")
    if opened_at is None:
        return None
    if not isinstance(provider, str) or not _SAFE_TOKEN_RE.fullmatch(provider):
        raise TelemetryMalformedError("provider_health carries a malformed provider token")
    opened_utc = _require_utc(opened_at, label="opened_at")
    open_seconds = max(0, int((now_utc - opened_utc).total_seconds()))
    slow_ms = float(BREAKER["latency_to_open_ms"])
    sample_count = 0
    failed_or_slow = 0
    if isinstance(outcomes, list):
        for item in outcomes:
            if isinstance(item, (list, tuple)) and len(item) == 2:
                ok_val, lat_val = item
                if isinstance(ok_val, bool):
                    sample_count += 1
                    is_slow = (
                        isinstance(lat_val, (int, float))
                        and not isinstance(lat_val, bool)
                        and float(lat_val) >= slow_ms
                    )
                    if (not ok_val) or is_slow:
                        failed_or_slow += 1
    metrics = sanitize_harm_risk_metrics({
        "provider": provider,
        "opened_at": opened_utc.isoformat(),
        "open_seconds": open_seconds,
        "sample_count": sample_count,
        "failed_or_slow_count": failed_or_slow,
        "evaluated_at": now_utc.isoformat(),
    })
    return HarmRiskSignal(
        signal_class="model",
        signal_kind=BREAKER_OPEN,
        dedup_key=f"provider:{provider}",
        metrics=metrics,
    )


def evaluate_model_confidence_collapse(
    *,
    total_runs: int,
    low_confidence_runs: int,
    abstained_runs: int,
    collapsed_runs: int,
    min_confidence_observed: float | None,
    window_start: datetime,
    now: datetime,
    policy: HarmRiskPolicy,
) -> HarmRiskSignal | None:
    """Class A: evaluate sustained low-confidence / abstention collapse."""
    now_utc = _require_utc(now, label="now")
    start_utc = _require_utc(window_start, label="window_start")
    if start_utc > now_utc:
        raise TelemetryMalformedError("confidence window_start is after now")
    for label, count in (
        ("total_runs", total_runs),
        ("low_confidence_runs", low_confidence_runs),
        ("abstained_runs", abstained_runs),
        ("collapsed_runs", collapsed_runs),
    ):
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise TelemetryMalformedError(f"{label} must be a non-negative int")
    if (low_confidence_runs > total_runs
            or abstained_runs > total_runs
            or collapsed_runs > total_runs):
        raise TelemetryMalformedError("collapsed/low/abstained runs exceed total_runs")
    if total_runs < policy.confidence_min_samples:
        return None
    collapse_rate = collapsed_runs / total_runs
    if collapse_rate < policy.confidence_collapse_rate:
        return None
    min_conf_clean: float | None = None
    if min_confidence_observed is not None:
        if isinstance(min_confidence_observed, bool) or not isinstance(
            min_confidence_observed, (int, float)
        ):
            raise TelemetryMalformedError("min_confidence_observed must be numeric")
        min_conf_clean = round(float(min_confidence_observed), 6)
    metrics = sanitize_harm_risk_metrics({
        "total_runs": total_runs,
        "low_confidence_runs": low_confidence_runs,
        "abstained_runs": abstained_runs,
        "collapsed_runs": collapsed_runs,
        "collapse_rate": round(collapse_rate, 6),
        "confidence_floor": policy.confidence_floor,
        "min_confidence_observed": min_conf_clean,
        "window_start": start_utc.isoformat(),
        "window_end": now_utc.isoformat(),
    })
    return HarmRiskSignal(
        signal_class="model",
        signal_kind=MODEL_CONFIDENCE_COLLAPSE,
        dedup_key="confidence_window",
        metrics=metrics,
    )


def evaluate_notify_send_freeze(
    *,
    global_frozen: bool,
    campus_frozen: bool,
    global_policy_missing: bool,
    global_since: datetime | None,
    campus_since: datetime | None,
    now: datetime,
    policy: HarmRiskPolicy,
) -> list[HarmRiskSignal]:
    """Class B: evaluate active global and/or campus send freeze (fail-closed)."""
    now_utc = _require_utc(now, label="now")
    signals: list[HarmRiskSignal] = []

    if global_policy_missing or global_frozen:
        elapsed = 0
        since_iso: str | None = None
        if global_since is not None:
            since_utc = _require_utc(global_since, label="global_since")
            elapsed = max(0, int((now_utc - since_utc).total_seconds()))
            since_iso = since_utc.isoformat()
        if (global_policy_missing
                or global_since is None
                or elapsed >= policy.freeze_grace_seconds):
            signals.append(
                HarmRiskSignal(
                    signal_class="notify",
                    signal_kind=NOTIFY_SEND_FREEZE,
                    dedup_key="freeze:global",
                    metrics=sanitize_harm_risk_metrics({
                        "freeze_scope": "global",
                        "missing_policy": bool(global_policy_missing),
                        "elapsed_seconds": elapsed,
                        "freeze_since": since_iso,
                        "evaluated_at": now_utc.isoformat(),
                    }),
                )
            )

    if campus_frozen:
        elapsed = 0
        since_iso = None
        if campus_since is not None:
            since_utc = _require_utc(campus_since, label="campus_since")
            elapsed = max(0, int((now_utc - since_utc).total_seconds()))
            since_iso = since_utc.isoformat()
        if campus_since is None or elapsed >= policy.freeze_grace_seconds:
            signals.append(
                HarmRiskSignal(
                    signal_class="notify",
                    signal_kind=NOTIFY_SEND_FREEZE,
                    dedup_key="freeze:campus",
                    metrics=sanitize_harm_risk_metrics({
                        "freeze_scope": "campus",
                        "missing_policy": False,
                        "elapsed_seconds": elapsed,
                        "freeze_since": since_iso,
                        "evaluated_at": now_utc.isoformat(),
                    }),
                )
            )

    return signals


def evaluate_notify_cap_anomaly(
    *,
    blast_radius_cap: int | None,
    cap_malformed: bool,
    over_cap_urgent_notices: int,
    aggregate_hold_urgent_notices: int,
    max_blocked_audience: int,
    now: datetime,
    policy: HarmRiskPolicy,
) -> HarmRiskSignal | None:
    """Class B: evaluate blast-radius cap / aggregate hold blocking urgent/safety outreach."""
    now_utc = _require_utc(now, label="now")
    if cap_malformed or blast_radius_cap is None or isinstance(blast_radius_cap, bool) or blast_radius_cap < 0:
        return HarmRiskSignal(
            signal_class="notify",
            signal_kind=NOTIFY_CAP_ANOMALY,
            dedup_key="cap:policy_invalid",
            metrics=sanitize_harm_risk_metrics({
                "policy_invalid": True,
                "evaluated_at": now_utc.isoformat(),
            }),
        )
    for label, count in (
        ("over_cap_urgent_notices", over_cap_urgent_notices),
        ("aggregate_hold_urgent_notices", aggregate_hold_urgent_notices),
        ("max_blocked_audience", max_blocked_audience),
    ):
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise TelemetryMalformedError(f"{label} must be a non-negative int")
    total_blocked = over_cap_urgent_notices + aggregate_hold_urgent_notices
    if total_blocked < policy.cap_retry_threshold:
        return None
    return HarmRiskSignal(
        signal_class="notify",
        signal_kind=NOTIFY_CAP_ANOMALY,
        dedup_key="cap:urgent_blocked",
        metrics=sanitize_harm_risk_metrics({
            "policy_invalid": False,
            "blast_radius_cap": blast_radius_cap,
            "over_cap_urgent_notices": over_cap_urgent_notices,
            "aggregate_hold_urgent_notices": aggregate_hold_urgent_notices,
            "total_blocked_urgent_notices": total_blocked,
            "max_blocked_audience": max_blocked_audience,
            "evaluated_at": now_utc.isoformat(),
        }),
    )


def evaluate_notify_dead_letter_surge(
    *,
    dead_letter_outbox: int,
    stranded_claims: int,
    retry_surge_outbox: int,
    failed_deliveries: int,
    ambiguous_deliveries: int,
    stranded_sending: int,
    window_start: datetime,
    now: datetime,
    policy: HarmRiskPolicy,
) -> HarmRiskSignal | None:
    """Class B: evaluate outbox / delivery dead-letter & stranded-delivery surge."""
    now_utc = _require_utc(now, label="now")
    start_utc = _require_utc(window_start, label="window_start")
    if start_utc > now_utc:
        raise TelemetryMalformedError("dead-letter window_start is after now")
    counts = {
        "dead_letter_outbox": dead_letter_outbox,
        "stranded_claims": stranded_claims,
        "retry_surge_outbox": retry_surge_outbox,
        "failed_deliveries": failed_deliveries,
        "ambiguous_deliveries": ambiguous_deliveries,
        "stranded_sending": stranded_sending,
    }
    for label, count in counts.items():
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            raise TelemetryMalformedError(f"{label} must be a non-negative int")
    total = sum(counts.values())
    if total < policy.dead_letter_threshold:
        return None
    return HarmRiskSignal(
        signal_class="notify",
        signal_kind=NOTIFY_DEAD_LETTER_SURGE,
        dedup_key="dead_letter_surge",
        metrics=sanitize_harm_risk_metrics({
            **counts,
            "total_anomalies": total,
            "threshold": policy.dead_letter_threshold,
            "window_start": start_utc.isoformat(),
            "window_end": now_utc.isoformat(),
        }),
    )


# ── Database collectors (strictly tenant-scoped, fail-closed) ────────────────
def _collect_breaker_open(
    conn,
    *,
    tenant_id: str,
    now: datetime,
    policy: HarmRiskPolicy,
    row_errors: list[str] | None = None,
) -> list[HarmRiskSignal]:
    # spine.provider_health is a GLOBAL upstream dependency table (0066);
    # assert_session_tenant still verifies the session before reading.
    # Guard pg_catalog.isfinite(opened_at) + Python-representable bounds in
    # SQL so a single non-finite/BC row never raises psycopg.DataError and
    # silences healthy sibling providers across every campus.
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT provider, "
            "  opened_at IS NOT NULL AS is_open, "
            "  CASE WHEN opened_at IS NOT NULL "
            "        AND pg_catalog.isfinite(opened_at) "
            "        AND opened_at >= '2000-01-01Z' "
            "        AND opened_at < '2100-01-01Z' "
            "       THEN opened_at ELSE NULL END AS safe_opened_at, "
            "  outcomes "
            "FROM spine.provider_health ORDER BY provider"
        )
        rows = cur.fetchall()
    signals: list[HarmRiskSignal] = []
    for provider, is_open, safe_opened_at, outcomes in rows:
        if not is_open:
            continue
        try:
            if safe_opened_at is None:
                raise TelemetryMalformedError(
                    "provider_health carries a non-finite or out-of-range opened_at"
                )
            sig = evaluate_breaker_open(
                provider=provider,
                opened_at=safe_opened_at,
                outcomes=outcomes,
                now=now,
                policy=policy,
            )
        except Exception as exc:  # noqa: BLE001 — per-row isolation
            if _is_fatal_world_error(conn, exc):
                raise
            err_name = type(exc).__name__
            err_msg = (
                f"{err_name}: {exc}"
                if isinstance(exc, TelemetryMalformedError)
                else err_name
            )
            if row_errors is None:
                raise
            row_errors.append(err_msg)
            continue
        if sig is not None:
            signals.append(sig)
    return signals


def _collect_model_confidence_collapse(
    conn, *, tenant_id: str, now: datetime, policy: HarmRiskPolicy
) -> list[HarmRiskSignal]:
    window_start = now - timedelta(seconds=policy.confidence_window_seconds)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT "
            "  count(*) AS total_runs, "
            "  count(*) FILTER ("
            "    WHERE confidence IS NULL OR confidence = 'NaN'::real "
            "       OR confidence < %(floor)s"
            "  ) AS low_conf_runs, "
            "  count(*) FILTER ("
            "    WHERE output->'abstained' = 'true'::jsonb"
            "  ) AS abstained_runs, "
            "  count(*) FILTER ("
            "    WHERE confidence IS NULL OR confidence = 'NaN'::real "
            "       OR confidence < %(floor)s "
            "       OR output->'abstained' = 'true'::jsonb"
            "  ) AS collapsed_runs, "
            "  min(confidence) FILTER ("
            "    WHERE confidence IS NOT NULL "
            "      AND confidence <> 'NaN'::real "
            "      AND confidence <> 'Infinity'::real "
            "      AND confidence <> '-Infinity'::real"
            "  ) AS min_conf "
            "FROM spine.ai_runs "
            "WHERE tenant_id = %(t)s "
            "  AND created_at >= %(since)s "
            "  AND created_at <= %(now)s "
            "  AND COALESCE(output->>'failure_kind', '') <> %(skip_kind)s",
            {
                "t": tenant_id,
                "since": window_start,
                "now": now,
                "floor": policy.confidence_floor,
                "skip_kind": NO_INPUT_KIND,
            },
        )
        row = cur.fetchone()
    if row is None:
        return []
    total, low_conf, abstained, collapsed, min_conf = row
    sig = evaluate_model_confidence_collapse(
        total_runs=int(total),
        low_confidence_runs=int(low_conf),
        abstained_runs=int(abstained),
        collapsed_runs=int(collapsed),
        min_confidence_observed=float(min_conf) if min_conf is not None else None,
        window_start=window_start,
        now=now,
        policy=policy,
    )
    return [sig] if sig is not None else []


def _collect_notify_send_freeze(
    conn, *, tenant_id: str, now: datetime, policy: HarmRiskPolicy
) -> list[HarmRiskSignal]:
    # Guard pg_catalog.isfinite(updated_at) + Python-representable bounds in
    # SQL so a non-finite/BC stamp on send_policy or tenant_send_freeze never
    # raises psycopg.DataError; it normalizes to NULL (since=None) and fails
    # CLOSED per evaluate_notify_send_freeze.
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT value, "
            "  CASE WHEN updated_at IS NOT NULL "
            "        AND pg_catalog.isfinite(updated_at) "
            "        AND updated_at >= '2000-01-01Z' "
            "        AND updated_at < '2100-01-01Z' "
            "       THEN updated_at ELSE NULL END AS safe_updated_at "
            "FROM spine.send_policy "
            "WHERE policy_key = 'global_send_freeze'"
        )
        g_row = cur.fetchone()
        cur.execute(
            "SELECT frozen, "
            "  CASE WHEN updated_at IS NOT NULL "
            "        AND pg_catalog.isfinite(updated_at) "
            "        AND updated_at >= '2000-01-01Z' "
            "        AND updated_at < '2100-01-01Z' "
            "       THEN updated_at ELSE NULL END AS safe_updated_at "
            "FROM spine.tenant_send_freeze "
            "WHERE tenant_id = %s",
            (tenant_id,),
        )
        t_row = cur.fetchone()

    global_policy_missing = False
    global_frozen = False
    global_since = None
    if g_row is None:
        global_policy_missing = True
    else:
        g_val, global_since = g_row
        if not isinstance(g_val, dict) or not isinstance(g_val.get("frozen"), bool):
            global_policy_missing = True
        else:
            global_frozen = g_val["frozen"]

    campus_frozen = False
    campus_since = None
    if t_row is not None:
        if not isinstance(t_row[0], bool):
            raise TelemetryMalformedError("tenant_send_freeze.frozen is not boolean")
        campus_frozen = t_row[0]
        campus_since = t_row[1]

    return evaluate_notify_send_freeze(
        global_frozen=global_frozen,
        campus_frozen=campus_frozen,
        global_policy_missing=global_policy_missing,
        global_since=global_since,
        campus_since=campus_since,
        now=now,
        policy=policy,
    )


def _collect_notify_cap_anomaly(
    conn, *, tenant_id: str, now: datetime, policy: HarmRiskPolicy
) -> list[HarmRiskSignal]:
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT value FROM spine.send_policy "
            "WHERE policy_key = 'blast_radius_cap'"
        )
        cap_row = cur.fetchone()
        cap_val: int | None = None
        cap_malformed = False
        if cap_row is None:
            cap_malformed = True
        else:
            raw = cap_row[0]
            if (not isinstance(raw, dict)
                    or not isinstance(raw.get("cap"), int)
                    or isinstance(raw.get("cap"), bool)
                    or raw["cap"] < 0):
                cap_malformed = True
            else:
                cap_val = raw["cap"]

        if cap_malformed:
            sig = evaluate_notify_cap_anomaly(
                blast_radius_cap=None,
                cap_malformed=True,
                over_cap_urgent_notices=0,
                aggregate_hold_urgent_notices=0,
                max_blocked_audience=0,
                now=now,
                policy=policy,
            )
            return [sig] if sig is not None else []

        cur.execute(
            "SELECT "
            "  count(DISTINCT n.notice_id) FILTER ("
            "    WHERE COALESCE(s.recipient_count, ls.recipient_count) > %(cap)s "
            "      AND ("
            "        n.state IN ('pending_approval', 'approved', 'dispatching') "
            "        OR ("
            "          n.state = 'notice_active' "
            "          AND EXISTS ("
            "            SELECT 1 FROM spine.delivery_projections dp "
            "            WHERE dp.tenant_id = n.tenant_id "
            "              AND dp.notice_id = n.notice_id "
            "              AND dp.state = 'queued'"
            "          )"
            "        )"
            "      )"
            "  ) AS over_cap_urgent, "
            "  count(DISTINCT n.notice_id) FILTER ("
            "    WHERE n.state = 'notice_active' "
            "      AND COALESCE(n.living_delta_parked, false) "
            "      AND EXISTS ("
            "        SELECT 1 FROM spine.escalation_tasks t "
            "        WHERE t.tenant_id = n.tenant_id "
            "          AND t.card_id = n.card_id "
            "          AND t.kind = %(park_kind)s "
            "          AND t.resolved_at IS NULL"
            "      )"
            "  ) AS aggregate_hold_urgent, "
            "  COALESCE(max(COALESCE(s.recipient_count, ls.recipient_count)) FILTER ("
            "    WHERE COALESCE(s.recipient_count, ls.recipient_count) > %(cap)s "
            "      AND ("
            "        n.state IN ('pending_approval', 'approved', 'dispatching') "
            "        OR ("
            "          n.state = 'notice_active' "
            "          AND EXISTS ("
            "            SELECT 1 FROM spine.delivery_projections dp "
            "            WHERE dp.tenant_id = n.tenant_id "
            "              AND dp.notice_id = n.notice_id "
            "              AND dp.state = 'queued'"
            "          )"
            "        )"
            "      )"
            "  ), 0) AS max_blocked_audience "
            "FROM spine.notices n "
            "LEFT JOIN spine.approvals a ON a.tenant_id = n.tenant_id "
            "  AND a.approval_id = n.approval_id "
            "LEFT JOIN spine.impact_snapshots s ON s.tenant_id = n.tenant_id "
            "  AND s.snapshot_id::text = a.artifact->>'snapshot_id' "
            "LEFT JOIN LATERAL ("
            "  SELECT snap.recipient_count "
            "  FROM spine.impact_snapshots snap "
            "  WHERE n.approval_id IS NULL "
            "    AND snap.tenant_id = n.tenant_id "
            "    AND snap.card_id = n.card_id "
            "    AND snap.harm_correction = n.harm_correction "
            "  ORDER BY snap.created_at DESC, snap.snapshot_id DESC "
            "  LIMIT 1"
            ") ls ON TRUE "
            "WHERE n.tenant_id = %(t)s "
            "  AND n.state IN ('pending_approval', 'approved', 'dispatching', 'notice_active') "
            "  AND (n.urgency IN ('urgent', 'critical') OR n.safety_adjacent)",
            {"t": tenant_id, "cap": cap_val, "park_kind": PARK_KIND},
        )
        row = cur.fetchone()

    over_cap, agg_hold, max_aud = row if row is not None else (0, 0, 0)
    sig = evaluate_notify_cap_anomaly(
        blast_radius_cap=cap_val,
        cap_malformed=False,
        over_cap_urgent_notices=int(over_cap),
        aggregate_hold_urgent_notices=int(agg_hold),
        max_blocked_audience=int(max_aud),
        now=now,
        policy=policy,
    )
    return [sig] if sig is not None else []


def _collect_notify_dead_letter_surge(
    conn, *, tenant_id: str, now: datetime, policy: HarmRiskPolicy
) -> list[HarmRiskSignal]:
    window_start = now - timedelta(seconds=policy.dead_letter_window_seconds)
    sending_cutoff = now - timedelta(seconds=policy.sending_stranded_seconds)
    with conn.cursor() as cur:
        assert_session_tenant(cur, tenant_id)
        cur.execute(
            "SELECT "
            "  count(*) FILTER ("
            "    WHERE o.state = 'dead_letter' "
            "      AND COALESCE(o.dead_lettered_at, o.created_at) >= %(since)s "
            "      AND COALESCE(o.dead_lettered_at, o.created_at) <= %(now)s "
            "      AND NOT ("
            "        o.side_effect_type = 'notice.dispatch' "
            "        AND EXISTS ("
            "          SELECT 1 FROM spine.notices n "
            "          WHERE n.tenant_id = o.tenant_id "
            "            AND n.notice_id::text = o.payload_ref->>'notice_id' "
            "            AND n.state IN ('withdrawn', 'rejected')"
            "        )"
            "      )"
            "  ) AS dead_letter_outbox, "
            "  count(*) FILTER ("
            "    WHERE o.state = 'claimed' AND o.lease_expires_at < %(now)s"
            "  ) AS stranded_claims, "
            "  count(*) FILTER ("
            "    WHERE o.state = 'pending' AND o.attempt_count >= %(retry_attempts)s"
            "  ) AS retry_surge_outbox "
            "FROM spine.outbox o "
            "WHERE o.tenant_id = %(t)s",
            {
                "t": tenant_id,
                "since": window_start,
                "now": now,
                "retry_attempts": policy.outbox_retry_surge_attempts,
            },
        )
        outbox_row = cur.fetchone()
        cur.execute(
            "SELECT "
            "  count(*) FILTER ("
            "    WHERE state = 'failed' "
            "      AND updated_at >= %(since)s AND updated_at <= %(now)s"
            "  ) AS failed_deliveries, "
            "  count(*) FILTER ("
            "    WHERE state = 'outcome_ambiguous' "
            "      AND updated_at >= %(since)s AND updated_at <= %(now)s"
            "  ) AS ambiguous_deliveries, "
            "  count(*) FILTER ("
            "    WHERE state = 'sending' AND updated_at <= %(sending_cutoff)s"
            "  ) AS stranded_sending "
            "FROM spine.delivery_projections "
            "WHERE tenant_id = %(t)s",
            {
                "t": tenant_id,
                "since": window_start,
                "now": now,
                "sending_cutoff": sending_cutoff,
            },
        )
        deliv_row = cur.fetchone()

    dl_outbox, stranded_claims, retry_outbox = (
        outbox_row if outbox_row is not None else (0, 0, 0)
    )
    failed_del, ambig_del, stranded_sending = (
        deliv_row if deliv_row is not None else (0, 0, 0)
    )
    sig = evaluate_notify_dead_letter_surge(
        dead_letter_outbox=int(dl_outbox),
        stranded_claims=int(stranded_claims),
        retry_surge_outbox=int(retry_outbox),
        failed_deliveries=int(failed_del),
        ambiguous_deliveries=int(ambig_del),
        stranded_sending=int(stranded_sending),
        window_start=window_start,
        now=now,
        policy=policy,
    )
    return [sig] if sig is not None else []


_DETECTORS = (
    (BREAKER_OPEN, _collect_breaker_open),
    (MODEL_CONFIDENCE_COLLAPSE, _collect_model_confidence_collapse),
    (NOTIFY_SEND_FREEZE, _collect_notify_send_freeze),
    (NOTIFY_CAP_ANOMALY, _collect_notify_cap_anomaly),
    (NOTIFY_DEAD_LETTER_SURGE, _collect_notify_dead_letter_surge),
)


# ── Durable episode lifecycle & paging seam ──────────────────────────────────
def _ack_minutes(cur) -> int:
    cur.execute(
        "SELECT value FROM spine.send_policy WHERE policy_key = "
        "'oncall_page_ack' ORDER BY version DESC LIMIT 1"
    )
    row = cur.fetchone()
    if row is None:
        raise LookupError(
            "send_policy carries no 'oncall_page_ack' row — the page "
            "clock is unconfigured and this sweep refuses to guess"
        )
    return int(row[0]["minutes"])


def _has_primary_roster(cur, tenant_id: str) -> bool:
    cur.execute(
        "SELECT r.revision FROM spine.oncall_roster r "
        "WHERE r.tenant_id = %s AND r.slot = 'primary' "
        "ORDER BY r.revision DESC LIMIT 1",
        (tenant_id,),
    )
    return cur.fetchone() is not None


def _storm_count(cur, *, tenant_id: str, signal_kind: str, since: datetime, now: datetime) -> int:
    # Lower-bound only (`paged_at >= since`) so a small NTP clock step-back
    # never drops just-sent pages out of the storm window.
    del now
    cur.execute(
        "SELECT count(*) FROM spine.harm_risk_episodes "
        "WHERE tenant_id = %(t)s AND signal_kind = %(kind)s "
        "  AND paged_at IS NOT NULL "
        "  AND paged_at >= %(since)s "
        "  AND NOT starts_with(dedup_key, %(other)s)",
        {"t": tenant_id, "kind": signal_kind, "since": since,
         "other": WAITING},
    )
    row = cur.fetchone()
    return int(row[0]) if row is not None else 0


def _raise_episode_page(
    conn,
    cur,
    *,
    tenant_id: str,
    episode_id: str,
    signal: HarmRiskSignal,
    contact_ref: str,
    channel: str,
    ack_minutes: int,
    roster_configured: bool,
    now: datetime,
) -> str | None:
    """Write the `spine.pages` row + `page.sent` seal (`scope='system'`, zero PII)
    inside a nested savepoint and attach `page_id` + `paged_at` to the open
    episode. Rolls back the savepoint cleanly if the episode was resolved or
    paged concurrently so no orphan page row is left behind."""
    try:
        with conn.transaction():
            cur.execute(
                "INSERT INTO spine.pages (tenant_id, subject_kind, subject_id, "
                "card_id, contact_ref, channel, ack_deadline) "
                "VALUES (%s, %s, %s, %s, %s, %s, now() + make_interval(mins => %s)) "
                "ON CONFLICT ON CONSTRAINT page_one_per_subject DO NOTHING "
                "RETURNING page_id, ack_deadline",
                (
                    tenant_id,
                    signal.subject_kind,
                    episode_id,
                    None,
                    contact_ref,
                    channel,
                    ack_minutes,
                ),
            )
            row = cur.fetchone()
            if row is None:
                return None
            page_id, deadline = row
            page_id_str = str(page_id)
            payload = {
                "page_id": page_id_str,
                "subject_kind": signal.subject_kind,
                "subject_id": episode_id,
                "episode_id": episode_id,
                "signal_class": signal.signal_class,
                "signal_kind": signal.signal_kind,
                "dedup_key": signal.dedup_key,
                "metrics": sanitize_harm_risk_metrics(signal.metrics),
                "roster_configured": bool(roster_configured),
                "contact": contact_ref,
                "channel": channel,
                "ack_deadline": deadline.isoformat(),
                "scope": "system",
                "_actor": {"type": "system_job", "ref": "paging.sweep"},
            }
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
                "VALUES (%s, %s, %s, %s)",
                (tenant_id, None, "page.sent", json.dumps(payload)),
            )
            suppression = None if roster_configured else "unconfigured:oncall_roster"
            cur.execute(
                "UPDATE spine.harm_risk_episodes "
                "SET page_id = %(page_id)s, "
                "    paged_at = GREATEST(opened_at, %(now)s), "
                "    suppression_reason = %(suppression_reason)s "
                "WHERE tenant_id = %(t)s AND episode_id = %(episode_id)s "
                "  AND page_id IS NULL AND resolved_at IS NULL "
                "RETURNING episode_id",
                {
                    "t": tenant_id,
                    "episode_id": episode_id,
                    "page_id": page_id_str,
                    "now": now,
                    "suppression_reason": suppression,
                },
            )
            if cur.fetchone() is None:
                raise _ConcurrentEpisodeState()
            return page_id_str
    except _ConcurrentEpisodeState:
        return None


def sweep_harm_risk_pages(
    conn,
    *,
    tenant_id: str,
    now: datetime,
    policy: HarmRiskPolicy | None = None,
    contact: tuple[str, str] | None = None,
    ack_minutes: int | None = None,
) -> dict[str, Any]:
    """Evaluate all Class A (model) & Class B (notify) harm-risk triggers for
    `tenant_id` at explicit UTC clock `now`, reconcile durable episodes, and
    raise deduplicated, storm-bounded, zero-PII pages through `spine.pages`.

    Returns counts and structured status keys only — never person data.
    """
    from packages.spine.paging import _read_snapshot

    now_utc = _require_utc(now, label="now")
    _assert_connection_contract(conn)
    tenant_id = require_canonical_uuid(tenant_id, field="tenant_id")
    pol = policy if policy is not None else HarmRiskPolicy()

    out: dict[str, Any] = {
        "harm_risk_pages": 0,
        "harm_risk_resolved": 0,
        "harm_risk_unpaged": 0,
        "harm_risk_suppressed": 0,
        "harm_risk_roster_unconfigured": False,
        "detector_errors": {},
    }

    # Verify session tenancy & read on-call config up front
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            if ack_minutes is None:
                ack_minutes = _ack_minutes(cur)
            if contact is None:
                cur.execute(
                    "SELECT contact_ref, channel FROM spine.oncall_contacts "
                    "WHERE tenant_id = %s",
                    (tenant_id,),
                )
                contact = cur.fetchone()
            roster_configured = _has_primary_roster(cur, tenant_id)

    if contact is None:
        out["unconfigured"] = "oncall_contact"

    # 1. Run each detector in isolation inside its own transaction boundary
    #    (one failure never poisons or suppresses sibling detectors)
    active_by_key: dict[tuple[str, str], HarmRiskSignal] = {}
    clean_kinds: list[str] = []
    for signal_kind, collector in _DETECTORS:
        row_errors: list[str] = []
        try:
            with conn.transaction():
                if signal_kind == BREAKER_OPEN:
                    detected = collector(
                        conn,
                        tenant_id=tenant_id,
                        now=now_utc,
                        policy=pol,
                        row_errors=row_errors,
                    )
                else:
                    detected = collector(
                        conn, tenant_id=tenant_id, now=now_utc, policy=pol
                    )
        except Exception as exc:  # noqa: BLE001 — per-detector isolation
            if _is_fatal_world_error(conn, exc):
                raise
            err_name = type(exc).__name__
            log.warning(
                "harm_risk_paging detector failed: signal_kind=%s error_type=%s",
                signal_kind,
                err_name,
            )
            out["detector_errors"][signal_kind] = (
                f"{err_name}: {exc}"
                if isinstance(exc, TelemetryMalformedError)
                else err_name
            )
            continue
        for sig in detected:
            active_by_key[(sig.signal_kind, sig.dedup_key)] = sig
        if row_errors:
            log.warning(
                "harm_risk_paging detector had row errors: signal_kind=%s count=%d",
                signal_kind,
                len(row_errors),
            )
            out["detector_errors"][signal_kind] = "; ".join(
                dict.fromkeys(row_errors)
            )
        else:
            clean_kinds.append(signal_kind)

    load_kinds = sorted(
        set(clean_kinds) | {sig.signal_kind for sig in active_by_key.values()}
    )
    if not load_kinds:
        return out

    # 2. Load currently open episodes for detectors that succeeded or yielded signals
    with _read_snapshot(conn):
        with conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "SELECT episode_id, signal_class, signal_kind, dedup_key, "
                "opened_at, page_id, suppression_reason, observation_count "
                "FROM spine.harm_risk_episodes "
                "WHERE tenant_id = %(t)s AND resolved_at IS NULL "
                "  AND signal_kind = ANY(%(kinds)s::text[]) "
                # `waiting_alarm` keeps its own rows in this table: resolving
                # them here would silence or repeat its pages.
                "  AND NOT starts_with(dedup_key, %(other)s) "
                "ORDER BY opened_at, episode_id",
                {"t": tenant_id, "kinds": load_kinds, "other": WAITING},
            )
            open_rows = cur.fetchall()

    open_by_key: dict[tuple[str, str], dict[str, Any]] = {}
    for (ep_id, s_class, s_kind, d_key, opened_at, page_id, supp, obs_cnt) in open_rows:
        open_by_key[(s_kind, d_key)] = {
            "episode_id": str(ep_id),
            "signal_class": s_class,
            "signal_kind": s_kind,
            "dedup_key": d_key,
            "opened_at": opened_at,
            "page_id": str(page_id) if page_id is not None else None,
            "suppression_reason": supp,
            "observation_count": int(obs_cnt),
        }

    # 3. Resolve episodes whose signal cleared (ONLY for cleanly-succeeded detectors!)
    clean_kinds_set = frozenset(clean_kinds)
    for key, ep in open_by_key.items():
        if key in active_by_key or ep["signal_kind"] not in clean_kinds_set:
            continue
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            cur.execute(
                "UPDATE spine.harm_risk_episodes "
                "SET resolved_at = GREATEST(opened_at, last_observed_at, %(now)s) "
                "WHERE tenant_id = %(t)s AND episode_id = %(episode_id)s "
                "  AND resolved_at IS NULL "
                "RETURNING episode_id",
                {"t": tenant_id, "episode_id": ep["episode_id"], "now": now_utc},
            )
            if cur.fetchone() is not None:
                out["harm_risk_resolved"] += 1

    # 4. Reconcile active signals (deduplicate ongoing; open & page new/reopened)
    storm_since = now_utc - timedelta(seconds=pol.storm_window_seconds)
    for key in sorted(active_by_key):
        sig = active_by_key[key]
        metrics_json = json.dumps(sanitize_harm_risk_metrics(sig.metrics), sort_keys=True)
        existing = open_by_key.get(key)

        if existing is not None:
            with conn.transaction(), conn.cursor() as cur:
                assert_session_tenant(cur, tenant_id)
                cur.execute(
                    "UPDATE spine.harm_risk_episodes "
                    "SET last_observed_at = GREATEST(last_observed_at, %(now)s), "
                    "    observation_count = observation_count + 1, "
                    "    metrics = %(metrics)s::jsonb "
                    "WHERE tenant_id = %(t)s AND episode_id = %(episode_id)s "
                    "  AND resolved_at IS NULL "
                    "RETURNING page_id",
                    {
                        "t": tenant_id,
                        "episode_id": existing["episode_id"],
                        "now": now_utc,
                        "metrics": metrics_json,
                    },
                )
                updated = cur.fetchone()
                if updated is None:
                    # Resolved concurrently; next beat opens a fresh episode if active.
                    continue
                if updated[0] is not None:
                    # Ongoing episode already paged -> deduplicated!
                    continue
                if contact is None:
                    out["harm_risk_unpaged"] += 1
                    continue
                # Catch-up paging when on-call contact was previously unconfigured
                if _storm_count(
                    cur,
                    tenant_id=tenant_id,
                    signal_kind=sig.signal_kind,
                    since=storm_since,
                    now=now_utc,
                ) >= pol.max_pages_per_signal_window:
                    cur.execute(
                        "UPDATE spine.harm_risk_episodes "
                        "SET last_observed_at = GREATEST(last_observed_at, %(now)s), "
                        "    metrics = %(metrics)s::jsonb, "
                        "    suppression_reason = %(suppression_reason)s "
                        "WHERE tenant_id = %(t)s AND episode_id = %(episode_id)s "
                        "  AND resolved_at IS NULL "
                        "RETURNING episode_id",
                        {
                            "t": tenant_id,
                            "episode_id": existing["episode_id"],
                            "now": now_utc,
                            "metrics": metrics_json,
                            "suppression_reason": "storm_bound",
                        },
                    )
                    out["harm_risk_suppressed"] += 1
                    continue
                paged = _raise_episode_page(
                    conn,
                    cur,
                    tenant_id=tenant_id,
                    episode_id=existing["episode_id"],
                    signal=sig,
                    contact_ref=contact[0],
                    channel=contact[1],
                    ack_minutes=ack_minutes,
                    roster_configured=roster_configured,
                    now=now_utc,
                )
                if paged is not None:
                    out["harm_risk_pages"] += 1
                    if not roster_configured:
                        out["harm_risk_roster_unconfigured"] = True
            continue

        # Brand-new or resolved-then-reopened episode
        with conn.transaction(), conn.cursor() as cur:
            assert_session_tenant(cur, tenant_id)
            initial_suppression: str | None = None
            should_page = False
            if contact is None:
                initial_suppression = "unconfigured:oncall_contact"
            elif _storm_count(
                cur,
                tenant_id=tenant_id,
                signal_kind=sig.signal_kind,
                since=storm_since,
                now=now_utc,
            ) >= pol.max_pages_per_signal_window:
                initial_suppression = "storm_bound"
            else:
                should_page = True
                if not roster_configured:
                    initial_suppression = "unconfigured:oncall_roster"

            cur.execute(
                "INSERT INTO spine.harm_risk_episodes ("
                "  tenant_id, signal_class, signal_kind, dedup_key, "
                "  opened_at, last_observed_at, observation_count, "
                "  suppression_reason, metrics"
                ") VALUES ("
                "  %(t)s, %(signal_class)s, %(signal_kind)s, %(dedup_key)s, "
                "  %(now)s, %(now)s, 1, %(suppression_reason)s, %(metrics)s::jsonb"
                ") ON CONFLICT DO NOTHING "
                "RETURNING episode_id",
                {
                    "t": tenant_id,
                    "signal_class": sig.signal_class,
                    "signal_kind": sig.signal_kind,
                    "dedup_key": sig.dedup_key,
                    "now": now_utc,
                    "suppression_reason": initial_suppression,
                    "metrics": metrics_json,
                },
            )
            inserted = cur.fetchone()
            if inserted is None:
                continue
            episode_id = str(inserted[0])
            if should_page and contact is not None:
                paged = _raise_episode_page(
                    conn,
                    cur,
                    tenant_id=tenant_id,
                    episode_id=episode_id,
                    signal=sig,
                    contact_ref=contact[0],
                    channel=contact[1],
                    ack_minutes=ack_minutes,
                    roster_configured=roster_configured,
                    now=now_utc,
                )
                if paged is not None:
                    out["harm_risk_pages"] += 1
                    if not roster_configured:
                        out["harm_risk_roster_unconfigured"] = True
            elif initial_suppression == "unconfigured:oncall_contact":
                out["harm_risk_unpaged"] += 1
            elif initial_suppression == "storm_bound":
                out["harm_risk_suppressed"] += 1

    return out
