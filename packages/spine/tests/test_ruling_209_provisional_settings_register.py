"""Ruling 209 contract & drift-guard witness for `exchange/PROVISIONAL_SETTINGS.md`.

Ruling 209 (`PRODUCT_RULINGS.md`, `exchange/RULINGS_2026-09-30.md:490`) replaces
ruling 72's weekly ratification batch: every provisional number is registered in
`exchange/PROVISIONAL_SETTINGS.md` with its reason and binds the fictional campus
only; a real campus's values are set with its staff and ratified by the founder
at its seating, and the founder may strike any provisional number at any time.

Failure modes witnessed by this zero-DB contract suite:
  F1  A `PS-<N>` row is silently deleted from `exchange/PROVISIONAL_SETTINGS.md`,
      or a row carries blank required cells (value, location/scope, or reason).
  F2  A `PS-<N>` identifier is duplicated, or a new numbering gap is introduced
      beyond the documented historical unallocated range (`PS-109..PS-116`).
  F3  Ruling 209's governing scope statement (fictional campus only; real campus
      values set and ratified at seating; founder may strike any number) is
      removed from the register.
  F4  Production code (`packages/spine/` excluding `tests/`, `db/migrations/`,
      or `web/src/` excluding test files) cites a `PS-<N>` identifier that does
      not exist in `exchange/PROVISIONAL_SETTINGS.md`.
  F5  A live Python runtime constant in `packages/spine/` (or a mapped SQL seed
      / frontend constant referenced by the register) drifts from the value
      recorded in `exchange/PROVISIONAL_SETTINGS.md`, or the register text
      drifts away from the live symbol/value (two-way parity).
  F6  An amended provisional setting loses alignment with its governing amendment
      (e.g., `PS-12` ratifying Registry row 15's 2 min / 3 attempts over `PS-3`'s
      60 s fake fixture, `PS-15` keeping `FRESHNESS_THRESHOLD` at 48 h, or
      `PS-104` implementing `PS-5`'s 60 s unknown-send clock).
  F7  A live provisional constant becomes non-positive (`<= 0`), non-finite
      (`NaN` / `inf`), boolean-typed instead of numeric, or empty.
  F8  A cross-constant operational safety or ordering invariant breaks (e.g.,
      `STALE_SENDING_SECONDS < UNSENT_ASK_SECONDS`,
      `BEAT_SECONDS < SEND_UNKNOWN_SECONDS`,
      `SEND_BUDGET_SECONDS + SMS_TOTAL_SECONDS < SEND_UNKNOWN_SECONDS`,
      `card_landing_seconds < first_progress_seconds < hard_timeout_seconds`,
      `min_candidate_gap < min_confidence < 1.0`,
      `MAX_FRAME_BYTES < MAX_STREAM_BYTES`,
      `_UNGOVERNED_ACK < _UNGOVERNED_SLA`).

Declared scope limits (NOT whole-ruling closure for Ruling 209):
  - This module witnesses the structural integrity of
    `exchange/PROVISIONAL_SETTINGS.md`, production-code `PS-<N>` citation
    closure, two-way live code-to-register value parity for mapped constants on
    `main`, and positive finite bounds plus cross-constant ordering invariants.
  - It does NOT close Ruling 209's activation-refusal leg (`unit ACT-1`
    refusing real-campus activation while any campus setting is unset or
    unratified; `tenants.activated_at` has no activation-gate reader on `main`).
  - It does NOT test founder strike or ratification workflows.
  - It does NOT exercise offline audit/rehearsal instrument specs
    (`PS-28..PS-70`, `PS-71..PS-80`, `PS-83..PS-89`, `PS-91..PS-103`), unbuilt
    plan rows (`PS-5`/`PS-13` refusal dead-letter constants, `PS-6`/`PS-14` TSA
    daily cap, `PS-11`, `PS-16..PS-19`, `PS-25`), retired row `PS-8` (superseded
    by rulings 130-131 and `PS-5`), already-ratified Registry row 13 (`PS-10`,
    cascade and quiet windows in `db/migrations/0075`, `0076`, `0082`), or
    `PS-27` (six topic send classes seeded in
    `db/migrations/0085_the_six_send_classes_are_named.sql:33-51` with no
    product reader on `main`).
  - `PS-26` is a mixed summary row: its live RA-1 record lock timeout
    (`RA-1's 250 ms`) is bound to
    `packages/spine/notify/living_audience.py::RECORD_LOCK_TIMEOUT = "250ms"`,
    while its remaining items (`IMPACT_WINDOW` live at
    `packages/spine/notify/draft.py:60` without a numeric value written in
    `PS-26`, AU-2's one doubt hop, the `$200-a-month` breaker seed, and
    unvalued plan pointers for adapters, any-person answer clock, margin park
    clock, and RET-1 retention clocks) are not individually bound here.
  - `PS-20` (`member code: six digits, ten minutes, five attempts per fifteen
    minutes`) has partial live parity and a known live divergence on `main` in
    `packages/spine/member_sign_in.py` (whose docstring states its provisional
    numbers "are not yet checked against the founder's register of provisional
    settings"): `CODE_MINUTES = 10` is bound two-way to `PS-20` (`ten minutes`),
    while `CODE_DIGITS = 8` (vs `PS-20`'s `six digits`) and `CAP_SHORT = (3, 15)`
    (vs `PS-20`'s `five attempts per fifteen minutes`) are explicitly pinned as
    a known divergence awaiting a separate register-reconciliation follow-up.
  - It does NOT retroactively force registration of provisional slice constants
    outside the register: `packages/spine/notify/budget.py`
    (`SEND_BUDGET_SECONDS`) and `packages/spine/notify/send.py::NOT_ATTEMPTED_BOUND`
    (whose comments state "not yet registered: the register of provisional
    settings is the founder's"), additional `member_sign_in.py` lane knobs
    (`STALE_MINUTES`, `CAP_LONG`, `SENDS_PER_BEAT`, `MEMBER_CODE_BUDGET_SECONDS`),
    and `packages/spine/record_requests.py` (whose comments mark
    `record_request_answer_escalation` = 240 min, `RETENTION_DAYS = 30`, and
    `MAX_AGE_DAYS = 90` as "PROVISIONAL (ruling 209), the hand's, unmeasured"
    without citing a `PS-*` row).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import timedelta
import io
import math
import pathlib
import re
import sys
import unittest
from unittest import mock

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from packages.spine import escalation, member_sign_in, page_delivery, reply_thread, ride_back, worker  # noqa: E402
from packages.spine.api import session as api_session  # noqa: E402
from packages.spine.console import holds as console_holds  # noqa: E402
from packages.spine.intake import damper as intake_damper  # noqa: E402
from packages.spine.intake import worker as intake_worker  # noqa: E402
from packages.spine.notify import budget as notify_budget  # noqa: E402
from packages.spine.notify import draft as notify_draft  # noqa: E402
from packages.spine.notify import living_audience as notify_living_audience  # noqa: E402
from packages.spine.notify import send as notify_send  # noqa: E402
from packages.spine.notify import twilio_shape  # noqa: E402
from packages.spine.route import resolve as route_resolve  # noqa: E402
from packages.spine.triage import handoff as triage_handoff  # noqa: E402
from packages.spine.triage import release as triage_release  # noqa: E402
from packages.spine.understand import client as understand_client  # noqa: E402
from packages.spine.understand import pipeline as understand_pipeline  # noqa: E402

REGISTER_PATH = REPO_ROOT / "exchange" / "PROVISIONAL_SETTINGS.md"

#: Historical ordinals never assigned in `exchange/PROVISIONAL_SETTINGS.md`
#: when parallel branches renumbered (`PS-104..PS-108` landed out of order and
#: `PS-117..PS-120` resumed at 117). Pinned explicitly so no new silent gap can
#: open anywhere in `1..max_id`.
HISTORICAL_UNALLOCATED_IDS: frozenset[int] = frozenset(range(109, 117))

#: Exact set of registered `PS-<N>` ordinals on `main` (112 unique rows:
#: contiguous `PS-1..PS-108` and `PS-117..PS-120`).
BASELINE_REGISTERED_IDS: frozenset[int] = (
    frozenset(range(1, 109)) | frozenset(range(117, 121))
)

_ROW_ID_RE = re.compile(r"^PS-(\d+)(?:\b|\s|$)")
_SEPARATOR_CELL_RE = re.compile(r"^:?-+:?$")
_PS_CITE_RE = re.compile(r"\bPS-(\d+)\b")

#: Phrases that must remain in `exchange/PROVISIONAL_SETTINGS.md` to preserve
#: Ruling 209's governing scope statement.
RULING_209_REQUIRED_PHRASES: tuple[str, ...] = (
    "Ruling 209",
    "binds the fictional campus only",
    "ratified by him at its seating",
    "strikes any number at any time",
)


@dataclass(frozen=True)
class RegisterRow:
    line_no: int
    ps_num: int
    raw_id: str
    cells: tuple[str, ...]


@dataclass(frozen=True)
class LiveParitySpec:
    """Two-way binding between one `PS-<N>` register row and one live value."""

    ps_num: int
    key: str
    expected_value: object
    expected_type: type
    register_pattern: str


def read_register_text(path: pathlib.Path = REGISTER_PATH) -> str:
    return path.read_text(encoding="utf-8")


def parse_register(text: str) -> list[RegisterRow]:
    """Extract every `PS-<N>` markdown table row across all sections."""
    rows: list[RegisterRow] = []
    for line_no, raw_line in enumerate(text.splitlines(), 1):
        stripped = raw_line.strip()
        if not (stripped.startswith("|") and stripped.endswith("|")):
            continue
        cells = tuple(cell.strip() for cell in stripped.strip("|").split("|"))
        if not cells:
            continue
        if all(_SEPARATOR_CELL_RE.match(c) for c in cells if c):
            continue
        match = _ROW_ID_RE.match(cells[0])
        if match is None:
            continue
        rows.append(
            RegisterRow(
                line_no=line_no,
                ps_num=int(match.group(1)),
                raw_id=cells[0],
                cells=cells,
            )
        )
    return rows


def rows_by_id(rows: list[RegisterRow]) -> dict[int, RegisterRow]:
    return {row.ps_num: row for row in rows}


def check_register_integrity(
    text: str,
    *,
    required_ids: frozenset[int] = BASELINE_REGISTERED_IDS,
    allowed_unallocated: frozenset[int] = HISTORICAL_UNALLOCATED_IDS,
) -> list[str]:
    """Validate structural integrity of `exchange/PROVISIONAL_SETTINGS.md`."""
    violations: list[str] = []

    for phrase in RULING_209_REQUIRED_PHRASES:
        if phrase not in text:
            violations.append(f"missing Ruling 209 scope statement phrase: {phrase!r}")

    rows = parse_register(text)
    if not rows:
        violations.append("register parsed zero PS-<N> rows")
        return violations

    seen: dict[int, list[int]] = {}
    for row in rows:
        seen.setdefault(row.ps_num, []).append(row.line_no)
        if len(row.cells) < 4:
            violations.append(
                f"PS-{row.ps_num} (line {row.line_no}): fewer than 4 cells ({len(row.cells)})"
            )
        empty_indices = [idx for idx, cell in enumerate(row.cells) if not cell]
        if empty_indices:
            violations.append(
                f"PS-{row.ps_num} (line {row.line_no}): blank cell(s) at index {empty_indices}"
            )

    for ps_num, lines in sorted(seen.items()):
        if len(lines) > 1:
            violations.append(f"duplicate PS-{ps_num} at lines {lines}")

    non_positive = sorted(ps_num for ps_num in seen if ps_num < 1)
    if non_positive:
        violations.append(f"non-positive PS ID(s) not allowed: {non_positive}")

    present = frozenset(seen.keys())
    missing_required = sorted(required_ids - present)
    if missing_required:
        violations.append(f"missing required baseline PS ID(s): {missing_required}")

    max_id = max(present)
    unexpected_gaps = sorted(set(range(1, max_id + 1)) - present - set(allowed_unallocated))
    if unexpected_gaps:
        violations.append(
            f"unexpected PS numbering gap(s) in 1..{max_id}: {unexpected_gaps}"
        )

    return violations


def scan_production_citations(
    root: pathlib.Path = REPO_ROOT,
    *,
    include_migrations: bool = True,
    include_web: bool = True,
) -> dict[int, list[str]]:
    """Collect every `PS-<N>` citation in production sources -> sorted relpaths."""
    targets: list[tuple[pathlib.Path, set[str]]] = [
        (root / "packages" / "spine", {".py"}),
    ]
    if include_migrations:
        targets.append((root / "db" / "migrations", {".sql"}))
    if include_web:
        targets.append((root / "web" / "src", {".ts", ".tsx"}))

    citations: dict[int, set[str]] = {}
    for base, suffixes in targets:
        if not base.exists():
            continue
        for path in sorted(base.rglob("*")):
            if not path.is_file() or path.suffix not in suffixes:
                continue
            rel = path.relative_to(root)
            if "tests" in rel.parts:
                continue
            if path.name.endswith((".test.ts", ".test.tsx")):
                continue
            source = path.read_text(encoding="utf-8", errors="replace")
            for match in _PS_CITE_RE.finditer(source):
                ps_num = int(match.group(1))
                citations.setdefault(ps_num, set()).add(rel.as_posix())

    return {ps_num: sorted(paths) for ps_num, paths in sorted(citations.items())}


def check_citation_closure(
    citations: dict[int, list[str]],
    registered_ids: frozenset[int],
) -> list[str]:
    """Every `PS-<N>` cited in production code must exist in the register."""
    violations: list[str] = []
    for ps_num, paths in sorted(citations.items()):
        if ps_num not in registered_ids:
            violations.append(
                f"unregistered citation PS-{ps_num} referenced in {paths}"
            )
    return violations


def collect_live_python_values() -> dict[str, object]:
    """Read every mapped live Python constant from `packages/spine/`."""
    return {
        # PS-1
        "worker.BEAT_SECONDS": worker.BEAT_SECONDS,
        # PS-2 / PS-81
        "pipeline.BUDGETS.first_progress_seconds": understand_pipeline.BUDGETS[
            "first_progress_seconds"
        ],
        "pipeline.BUDGETS.card_landing_seconds": understand_pipeline.BUDGETS[
            "card_landing_seconds"
        ],
        "pipeline.BUDGETS.hard_timeout_seconds": understand_pipeline.BUDGETS[
            "hard_timeout_seconds"
        ],
        # PS-3 (handoff supported-version fixture shape; operative DB clocks governed by PS-12)
        "handoff.SETTINGS.len": len(triage_handoff.SETTINGS),
        "handoff.SETTINGS.first_deadline_seconds": triage_handoff.SETTINGS[
            "first_deadline_seconds"
        ],
        "handoff.SETTINGS.next_contact_seconds": triage_handoff.SETTINGS[
            "next_contact_seconds"
        ],
        "handoff.SETTINGS.artifact_validity_seconds": triage_handoff.SETTINGS[
            "artifact_validity_seconds"
        ],
        "handoff.SETTINGS.queue_age_seconds": triage_handoff.SETTINGS[
            "queue_age_seconds"
        ],
        "handoff.SETTINGS.max_starts": triage_handoff.SETTINGS["max_starts"],
        "handoff.SETTINGS.lease_seconds": triage_handoff.SETTINGS["lease_seconds"],
        # PS-12 (amends PS-3: ratified Registry row 15)
        "escalation.HANDOFF_MINUTES_PER_CONTACT": escalation.HANDOFF_MINUTES_PER_CONTACT,
        "escalation.HANDOFF_ATTEMPTS_PER_RUNG": escalation.HANDOFF_ATTEMPTS_PER_RUNG,
        # PS-4
        "ride_back.UNSENT_ASK_SECONDS": ride_back.UNSENT_ASK_SECONDS,
        "ride_back.STALE_SENDING_SECONDS": ride_back.STALE_SENDING_SECONDS,
        "ride_back.RIDE_BACK_NEGATIVES_BEFORE_ESCALATION": (
            ride_back.RIDE_BACK_NEGATIVES_BEFORE_ESCALATION
        ),
        # PS-7 / PS-15
        "notify.draft.FRESHNESS_THRESHOLD": notify_draft.FRESHNESS_THRESHOLD,
        # PS-9 (adapter timeouts cited by twilio_shape.py; RA-1 lock_timeout also in PS-26)
        "notify.twilio_shape.SMS_CONNECT_SECONDS": twilio_shape.SMS_CONNECT_SECONDS,
        "notify.twilio_shape.SMS_TOTAL_SECONDS": twilio_shape.SMS_TOTAL_SECONDS,
        "notify.living_audience.RECORD_LOCK_TIMEOUT": (
            notify_living_audience.RECORD_LOCK_TIMEOUT
        ),
        # PS-20 (aligned code lifetime; CODE_DIGITS & CAP_SHORT divergence pinned separately)
        "member_sign_in.CODE_MINUTES": member_sign_in.CODE_MINUTES,
        # PS-21
        "worker.CARDS_PER_BEAT": worker.CARDS_PER_BEAT,
        "worker.RATIFIED_PER_BEAT": worker.RATIFIED_PER_BEAT,
        "intake.worker.TICK_SECONDS": intake_worker.TICK_SECONDS,
        "intake.worker.BACKOFF_SECONDS": intake_worker.BACKOFF_SECONDS,
        "intake.worker.MAX_ROWS_PER_CHANNEL": intake_worker.MAX_ROWS_PER_CHANNEL,
        "intake.damper._DRAIN_BATCH": intake_damper._DRAIN_BATCH,
        "api.session.SESSION_TTL_SECONDS": api_session.SESSION_TTL_SECONDS,
        # PS-22
        "pipeline.BUDGETS.min_confidence": understand_pipeline.BUDGETS["min_confidence"],
        "pipeline.BUDGETS.min_candidate_gap": understand_pipeline.BUDGETS[
            "min_candidate_gap"
        ],
        "pipeline.BREAKER.window": understand_pipeline.BREAKER["window"],
        "pipeline.BREAKER.error_rate_to_open": understand_pipeline.BREAKER[
            "error_rate_to_open"
        ],
        "pipeline.BREAKER.min_samples": understand_pipeline.BREAKER["min_samples"],
        "pipeline.BREAKER.open_seconds": understand_pipeline.BREAKER["open_seconds"],
        # PS-82
        "understand.client.MAX_FRAME_BYTES": understand_client.MAX_FRAME_BYTES,
        "understand.client.MAX_STREAM_BYTES": understand_client.MAX_STREAM_BYTES,
        # PS-90
        "intake.damper.ADMISSION.unverified_per_window": intake_damper.ADMISSION[
            "unverified_per_window"
        ],
        "intake.damper.ADMISSION.window_seconds": intake_damper.ADMISSION[
            "window_seconds"
        ],
        # PS-104 (implements PS-5's 60 s send-unknown bound)
        "notify.send.SEND_UNKNOWN_SECONDS": notify_send.SEND_UNKNOWN_SECONDS,
        # PS-105
        "notify.send.RESENDS_ON_AMBIGUITY": notify_send.RESENDS_ON_AMBIGUITY,
        # PS-106
        "reply_thread.WINDOW": reply_thread.WINDOW,
        # PS-108
        "triage.release.UNRENDERED_MINUTES": triage_release.UNRENDERED_MINUTES,
        "triage.handoff.UNRENDERED_MINUTES": triage_handoff.UNRENDERED_MINUTES,
        "console.holds.CardHolds.unrendered_minutes": (
            console_holds.CardHolds.model_fields["unrendered_minutes"].default
        ),
        # PS-117
        "page_delivery.LEASE": page_delivery.LEASE,
        "page_delivery.TRIES": page_delivery.TRIES,
        # PS-118
        "page_delivery.BACKUP_ACK": page_delivery.BACKUP_ACK,
        # PS-119
        "escalation.APPEAL_CLOCK_KEY": escalation.APPEAL_CLOCK_KEY,
        "escalation.APPEAL_CLOCK_BOUNDS": escalation.APPEAL_CLOCK_BOUNDS,
        # PS-120
        "route.resolve._UNGOVERNED_ACK": route_resolve._UNGOVERNED_ACK,
        "route.resolve._UNGOVERNED_SLA": route_resolve._UNGOVERNED_SLA,
    }


def _num_lit(literal: str) -> str:
    """Anchor a numeric regex literal against prefix/suffix digits and decimal/group extensions.

    Uses digit/punctuation lookarounds instead of `\\b` so prose tokens that abut
    digits (e.g., `first-progress6.0` in PS-81 or `admission cap20` in PS-90)
    still match while `30` never matches `300`, `130`, `30.5`, or `1,300`.
    """
    return rf"(?<!\d)(?<!\d[.,]){literal}(?!\d)(?![.,]\d)"


#: Exact two-way parity table linking `exchange/PROVISIONAL_SETTINGS.md` rows
#: to live Python symbols on `main`.
LIVE_PARITY_SPECS: tuple[LiveParitySpec, ...] = (
    # PS-1
    LiveParitySpec(
        1, "worker.BEAT_SECONDS", 30, int, rf"BEAT_SECONDS\s*=\s*{_num_lit('30')}"
    ),
    # PS-2 & PS-81
    LiveParitySpec(
        2,
        "pipeline.BUDGETS.first_progress_seconds",
        6.0,
        float,
        rf"{_num_lit(r'6\.0')}\s*s\b",
    ),
    LiveParitySpec(
        2,
        "pipeline.BUDGETS.card_landing_seconds",
        4.5,
        float,
        rf"{_num_lit(r'4\.5')}\s*s\b",
    ),
    LiveParitySpec(
        81,
        "pipeline.BUDGETS.first_progress_seconds",
        6.0,
        float,
        rf"first-progress\s*{_num_lit(r'6\.0')}\s*seconds\b",
    ),
    LiveParitySpec(
        81,
        "pipeline.BUDGETS.hard_timeout_seconds",
        30.0,
        float,
        rf"hard timeout\s*{_num_lit(r'30\.0')}\s*seconds\b",
    ),
    LiveParitySpec(
        81,
        "pipeline.BUDGETS.card_landing_seconds",
        4.5,
        float,
        rf"card landing\s*{_num_lit(r'4\.5')}\s*seconds\b",
    ),
    # PS-3 (14-clock supported-version dict in triage/handoff.py)
    LiveParitySpec(3, "handoff.SETTINGS.len", 14, int, r"\bfourteen clocks\b"),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.first_deadline_seconds",
        60,
        int,
        rf"`first_deadline`\s*{_num_lit('60')}\s*s\b",
    ),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.next_contact_seconds",
        60,
        int,
        rf"`next_contact`\s*{_num_lit('60')}\s*s\b",
    ),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.artifact_validity_seconds",
        604800,
        int,
        rf"`artifact_validity`\s*{_num_lit('604,800')}\s*s\b",
    ),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.queue_age_seconds",
        60,
        int,
        rf"`queue_age`\s*{_num_lit('60')}\s*s\b",
    ),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.max_starts",
        10,
        int,
        rf"`max_starts`\s*{_num_lit('10')}\s*per\s*{_num_lit('60')}\s*s\b",
    ),
    LiveParitySpec(
        3,
        "handoff.SETTINGS.lease_seconds",
        10,
        int,
        rf"`lease`\s*{_num_lit('10')}\s*s\b",
    ),
    # PS-12 (amends PS-3: ratified Registry row 15 governs live escalation)
    LiveParitySpec(
        12,
        "escalation.HANDOFF_MINUTES_PER_CONTACT",
        2,
        int,
        rf"{_num_lit('2')} min per contact\b",
    ),
    LiveParitySpec(
        12,
        "escalation.HANDOFF_ATTEMPTS_PER_RUNG",
        3,
        int,
        rf"{_num_lit('3')} attempts before next rung\b",
    ),
    # PS-4
    LiveParitySpec(
        4,
        "ride_back.UNSENT_ASK_SECONDS",
        900,
        int,
        rf"UNSENT_ASK_SECONDS\s*=\s*{_num_lit('900')}",
    ),
    LiveParitySpec(
        4,
        "ride_back.STALE_SENDING_SECONDS",
        300,
        int,
        rf"STALE_SENDING_SECONDS\s*=\s*{_num_lit('300')}",
    ),
    LiveParitySpec(
        4,
        "ride_back.RIDE_BACK_NEGATIVES_BEFORE_ESCALATION",
        2,
        int,
        rf"RIDE_BACK_NEGATIVES_BEFORE_ESCALATION\s*=\s*{_num_lit('2')}",
    ),
    # PS-7 & PS-15 (PS-15 amends PS-7 to decide inclusion while retaining 48 h / 2 days)
    LiveParitySpec(
        7,
        "notify.draft.FRESHNESS_THRESHOLD",
        timedelta(days=2),
        timedelta,
        rf"FRESHNESS_THRESHOLD\s*=\s*timedelta\(days={_num_lit('2')}\)",
    ),
    LiveParitySpec(
        15,
        "notify.draft.FRESHNESS_THRESHOLD",
        timedelta(hours=48),
        timedelta,
        rf"`FRESHNESS_THRESHOLD`\s*=\s*{_num_lit('48')}\s*h\b",
    ),
    # PS-9 & PS-26 (planned adapter timeouts wired in twilio_shape.py; RA-1 lock_timeout wired in living_audience.py)
    LiveParitySpec(
        9,
        "notify.twilio_shape.SMS_CONNECT_SECONDS",
        5.0,
        float,
        rf"adapter timeouts\s*{_num_lit(r'5\.0')}\s*/\s*{_num_lit(r'20\.0')}\s*/\s*"
        rf"{_num_lit(r'5\.0')}\s*/\s*{_num_lit(r'10\.0')}\s*/\s*{_num_lit('300')}\s*s\b",
    ),
    LiveParitySpec(
        9,
        "notify.twilio_shape.SMS_TOTAL_SECONDS",
        20.0,
        float,
        rf"adapter timeouts\s*{_num_lit(r'5\.0')}\s*/\s*{_num_lit(r'20\.0')}\s*/\s*"
        rf"{_num_lit(r'5\.0')}\s*/\s*{_num_lit(r'10\.0')}\s*/\s*{_num_lit('300')}\s*s\b",
    ),
    LiveParitySpec(
        9,
        "notify.living_audience.RECORD_LOCK_TIMEOUT",
        "250ms",
        str,
        rf"`lock_timeout`\s*{_num_lit('250')}\s*ms\b",
    ),
    LiveParitySpec(
        26,
        "notify.living_audience.RECORD_LOCK_TIMEOUT",
        "250ms",
        str,
        rf"RA-1's\s*{_num_lit('250')}\s*ms\b",
    ),
    # PS-20 (aligned code lifetime; CODE_DIGITS & CAP_SHORT divergence pinned separately)
    LiveParitySpec(
        20,
        "member_sign_in.CODE_MINUTES",
        10,
        int,
        r"\bten minutes\b",
    ),
    # PS-21
    LiveParitySpec(
        21, "worker.CARDS_PER_BEAT", 10, int, rf"CARDS_PER_BEAT\s*=\s*{_num_lit('10')}"
    ),
    LiveParitySpec(
        21,
        "worker.RATIFIED_PER_BEAT",
        10,
        int,
        rf"RATIFIED_PER_BEAT\s*=\s*{_num_lit('10')}",
    ),
    LiveParitySpec(
        21, "intake.worker.TICK_SECONDS", 5, int, rf"`TICK\s*{_num_lit('5')}\s*s`"
    ),
    LiveParitySpec(
        21,
        "intake.worker.BACKOFF_SECONDS",
        30,
        int,
        rf"`BACKOFF\s*{_num_lit('30')}\s*s`",
    ),
    LiveParitySpec(
        21,
        "intake.worker.MAX_ROWS_PER_CHANNEL",
        50,
        int,
        rf"`MAX_ROWS\s*{_num_lit('50')}`",
    ),
    LiveParitySpec(
        21, "intake.damper._DRAIN_BATCH", 3, int, rf"`_DRAIN_BATCH\s*{_num_lit('3')}`"
    ),
    LiveParitySpec(
        21,
        "api.session.SESSION_TTL_SECONDS",
        12 * 3600,
        int,
        rf"`SESSION_TTL\s*{_num_lit('12')}\s*h`",
    ),
    # PS-22
    LiveParitySpec(
        22,
        "pipeline.BUDGETS.min_confidence",
        0.4,
        float,
        rf"`min_confidence\s*{_num_lit(r'0\.4')}`",
    ),
    LiveParitySpec(
        22,
        "pipeline.BUDGETS.min_candidate_gap",
        0.15,
        float,
        rf"`min_candidate_gap\s*{_num_lit(r'0\.15')}`",
    ),
    LiveParitySpec(
        22, "pipeline.BREAKER.window", 10, int, rf"breaker window\s*{_num_lit('10')}"
    ),
    LiveParitySpec(
        22,
        "pipeline.BREAKER.error_rate_to_open",
        0.5,
        float,
        rf"error rate\s*{_num_lit(r'0\.5')}",
    ),
    LiveParitySpec(
        22, "pipeline.BREAKER.min_samples", 4, int, rf"min samples\s*{_num_lit('4')}"
    ),
    LiveParitySpec(
        22,
        "pipeline.BREAKER.open_seconds",
        30.0,
        float,
        rf"open\s*{_num_lit('30')}\s*s\b",
    ),
    # PS-82
    LiveParitySpec(
        82,
        "understand.client.MAX_FRAME_BYTES",
        4 * 1024 * 1024,
        int,
        rf"MAX_FRAME_BYTES={_num_lit('4')}\*{_num_lit('1024')}\*{_num_lit('1024')}",
    ),
    LiveParitySpec(
        82,
        "understand.client.MAX_STREAM_BYTES",
        8 * 1024 * 1024,
        int,
        rf"MAX_STREAM_BYTES={_num_lit('8')}\*{_num_lit('1024')}\*{_num_lit('1024')}",
    ),
    # PS-90
    LiveParitySpec(
        90,
        "intake.damper.ADMISSION.unverified_per_window",
        20,
        int,
        rf"admission cap\s*{_num_lit('20')}",
    ),
    LiveParitySpec(
        90,
        "intake.damper.ADMISSION.window_seconds",
        60,
        int,
        rf"admission window\s*{_num_lit('60')}\s*seconds\b",
    ),
    # PS-104 (implements PS-5's 60 s unknown-send bound)
    LiveParitySpec(
        104,
        "notify.send.SEND_UNKNOWN_SECONDS",
        60,
        int,
        rf"SEND_UNKNOWN_SECONDS\s*=\s*{_num_lit('60')}",
    ),
    # PS-105
    LiveParitySpec(
        105,
        "notify.send.RESENDS_ON_AMBIGUITY",
        1,
        int,
        rf"RESENDS_ON_AMBIGUITY\s*=\s*{_num_lit('1')}",
    ),
    # PS-106
    LiveParitySpec(
        106,
        "reply_thread.WINDOW",
        timedelta(hours=72),
        timedelta,
        rf"WINDOW\s*=\s*timedelta\(hours={_num_lit('72')}\)",
    ),
    # PS-108 (primary definition + both live Python consumers)
    LiveParitySpec(
        108,
        "triage.release.UNRENDERED_MINUTES",
        2,
        int,
        rf"UNRENDERED_MINUTES\s*=\s*{_num_lit('2')}",
    ),
    LiveParitySpec(
        108,
        "triage.handoff.UNRENDERED_MINUTES",
        2,
        int,
        rf"UNRENDERED_MINUTES\s*=\s*{_num_lit('2')}",
    ),
    LiveParitySpec(
        108,
        "console.holds.CardHolds.unrendered_minutes",
        2,
        int,
        rf"UNRENDERED_MINUTES\s*=\s*{_num_lit('2')}",
    ),
    # PS-117
    LiveParitySpec(
        117,
        "page_delivery.LEASE",
        timedelta(seconds=60),
        timedelta,
        rf"LEASE\s*=\s*timedelta\(seconds={_num_lit('60')}\)",
    ),
    LiveParitySpec(
        117, "page_delivery.TRIES", 2, int, rf"TRIES\s*=\s*{_num_lit('2')}"
    ),
    # PS-118
    LiveParitySpec(
        118, "page_delivery.BACKUP_ACK", "oncall_backup_ack", str, r"`oncall_backup_ack`"
    ),
    # PS-119
    LiveParitySpec(
        119,
        "escalation.APPEAL_CLOCK_KEY",
        "appeal_answer_escalation",
        str,
        r"`appeal_answer_escalation`",
    ),
    LiveParitySpec(
        119,
        "escalation.APPEAL_CLOCK_BOUNDS",
        (1, 1440),
        tuple,
        rf"{_num_lit('1')} to {_num_lit('1440')}",
    ),
    # PS-120
    LiveParitySpec(
        120,
        "route.resolve._UNGOVERNED_ACK",
        timedelta(minutes=5),
        timedelta,
        rf"_UNGOVERNED_ACK\s*=\s*timedelta\(minutes={_num_lit('5')}\)",
    ),
    LiveParitySpec(
        120,
        "route.resolve._UNGOVERNED_SLA",
        timedelta(minutes=30),
        timedelta,
        rf"_UNGOVERNED_SLA\s*=\s*timedelta\(minutes={_num_lit('30')}\)",
    ),
)


def check_live_parity(
    register_map: dict[int, RegisterRow],
    live_values: dict[str, object],
    specs: tuple[LiveParitySpec, ...] = LIVE_PARITY_SPECS,
) -> list[str]:
    """Verify two-way parity between `exchange/PROVISIONAL_SETTINGS.md` and live values."""
    violations: list[str] = []
    for spec in specs:
        row = register_map.get(spec.ps_num)
        if row is None:
            violations.append(f"{spec.key}: register row PS-{spec.ps_num} missing")
            continue
        if not re.search(spec.register_pattern, row.cells[1]):
            violations.append(
                f"{spec.key}: register row PS-{spec.ps_num} value cell no longer matches "
                f"{spec.register_pattern!r}"
            )
        if spec.key not in live_values:
            violations.append(f"{spec.key}: missing from live values snapshot")
            continue
        actual = live_values[spec.key]
        if type(actual) is not spec.expected_type:
            violations.append(
                f"{spec.key} (PS-{spec.ps_num}): expected type {spec.expected_type.__name__}, "
                f"got {type(actual).__name__} ({actual!r})"
            )
            continue
        if actual != spec.expected_value:
            violations.append(
                f"{spec.key} (PS-{spec.ps_num}): live value {actual!r} != "
                f"registered value {spec.expected_value!r}"
            )
    return violations


def _is_positive_finite(value: object) -> bool:
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return math.isfinite(value) and value > 0
    if isinstance(value, timedelta):
        return value > timedelta(0)
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, tuple):
        return bool(value) and all(_is_positive_finite(item) for item in value)
    return False


def check_bounds_and_order(
    live_values: dict[str, object],
    *,
    send_budget_seconds: float | None = None,
) -> list[str]:
    """Verify strictly positive finite bounds and cross-constant ordering invariants."""
    violations: list[str] = []

    for key, value in sorted(live_values.items()):
        if not _is_positive_finite(value):
            violations.append(
                f"{key}: expected strictly positive finite / non-empty value, got {value!r}"
            )

    def _num(key: str) -> float | None:
        val = live_values.get(key)
        if isinstance(val, bool):
            return None
        if isinstance(val, (int, float)) and math.isfinite(val):
            return float(val)
        if isinstance(val, timedelta):
            return val.total_seconds()
        return None

    def _require(cond_name: str, ok: bool) -> None:
        if not ok:
            violations.append(f"ordering/safety invariant violated: {cond_name}")

    beat = _num("worker.BEAT_SECONDS")
    stale_sending = _num("ride_back.STALE_SENDING_SECONDS")
    unsent_ask = _num("ride_back.UNSENT_ASK_SECONDS")
    send_unknown = _num("notify.send.SEND_UNKNOWN_SECONDS")
    sms_connect = _num("notify.twilio_shape.SMS_CONNECT_SECONDS")
    sms_total = _num("notify.twilio_shape.SMS_TOTAL_SECONDS")
    card_landing = _num("pipeline.BUDGETS.card_landing_seconds")
    first_progress = _num("pipeline.BUDGETS.first_progress_seconds")
    hard_timeout = _num("pipeline.BUDGETS.hard_timeout_seconds")
    min_gap = _num("pipeline.BUDGETS.min_candidate_gap")
    min_conf = _num("pipeline.BUDGETS.min_confidence")
    min_samples = _num("pipeline.BREAKER.min_samples")
    window = _num("pipeline.BREAKER.window")
    err_rate = _num("pipeline.BREAKER.error_rate_to_open")
    tick = _num("intake.worker.TICK_SECONDS")
    backoff = _num("intake.worker.BACKOFF_SECONDS")
    drain_batch = _num("intake.damper._DRAIN_BATCH")
    max_rows = _num("intake.worker.MAX_ROWS_PER_CHANNEL")
    session_ttl = _num("api.session.SESSION_TTL_SECONDS")
    max_frame = _num("understand.client.MAX_FRAME_BYTES")
    max_stream = _num("understand.client.MAX_STREAM_BYTES")
    ungov_ack = _num("route.resolve._UNGOVERNED_ACK")
    ungov_sla = _num("route.resolve._UNGOVERNED_SLA")
    handoff_fixture_first = _num("handoff.SETTINGS.first_deadline_seconds")
    handoff_ratified_min = _num("escalation.HANDOFF_MINUTES_PER_CONTACT")
    page_lease = _num("page_delivery.LEASE")
    page_tries = _num("page_delivery.TRIES")

    if all(v is not None for v in (beat, stale_sending, unsent_ask)):
        _require(
            "0 < BEAT_SECONDS < STALE_SENDING_SECONDS < UNSENT_ASK_SECONDS",
            0 < beat < stale_sending < unsent_ask,
        )

    if all(v is not None for v in (beat, send_unknown)):
        _require(
            "0 < BEAT_SECONDS < SEND_UNKNOWN_SECONDS and SEND_UNKNOWN_SECONDS == 2 * BEAT_SECONDS",
            0 < beat < send_unknown and send_unknown == 2 * beat,
        )

    if all(v is not None for v in (sms_connect, sms_total, send_unknown)):
        _require(
            "0 < SMS_CONNECT_SECONDS < SMS_TOTAL_SECONDS < SEND_UNKNOWN_SECONDS",
            0 < sms_connect < sms_total < send_unknown,
        )

    budget = (
        notify_budget.SEND_BUDGET_SECONDS
        if send_budget_seconds is None
        else send_budget_seconds
    )
    if (
        not isinstance(budget, bool)
        and isinstance(budget, (int, float))
        and math.isfinite(budget)
        and sms_total is not None
        and send_unknown is not None
    ):
        _require(
            "0 < SEND_BUDGET_SECONDS + SMS_TOTAL_SECONDS < SEND_UNKNOWN_SECONDS",
            budget > 0 and (budget + sms_total) < send_unknown,
        )
    else:
        violations.append(
            f"SEND_BUDGET_SECONDS must be positive finite, got {budget!r}"
        )

    if all(v is not None for v in (card_landing, first_progress, hard_timeout)):
        _require(
            "0 < card_landing_seconds < first_progress_seconds < hard_timeout_seconds",
            0 < card_landing < first_progress < hard_timeout,
        )

    if all(v is not None for v in (min_gap, min_conf)):
        _require(
            "0 < min_candidate_gap < min_confidence < 1.0",
            0 < min_gap < min_conf < 1.0,
        )

    if all(v is not None for v in (min_samples, window)):
        _require("0 < min_samples <= window", 0 < min_samples <= window)

    if err_rate is not None:
        _require("0 < error_rate_to_open <= 1.0", 0 < err_rate <= 1.0)

    if all(v is not None for v in (tick, backoff)):
        _require("0 < TICK_SECONDS < BACKOFF_SECONDS", 0 < tick < backoff)

    if all(v is not None for v in (drain_batch, max_rows)):
        _require("0 < _DRAIN_BATCH < MAX_ROWS_PER_CHANNEL", 0 < drain_batch < max_rows)

    if all(v is not None for v in (beat, session_ttl)):
        _require("0 < BEAT_SECONDS < SESSION_TTL_SECONDS", 0 < beat < session_ttl)

    if all(v is not None for v in (max_frame, max_stream)):
        _require("0 < MAX_FRAME_BYTES < MAX_STREAM_BYTES", 0 < max_frame < max_stream)

    if all(v is not None for v in (ungov_ack, ungov_sla)):
        _require("0 < _UNGOVERNED_ACK < _UNGOVERNED_SLA", 0 < ungov_ack < ungov_sla)

    if all(v is not None for v in (handoff_fixture_first, handoff_ratified_min)):
        _require(
            "HANDOFF_MINUTES_PER_CONTACT * 60 > handoff.SETTINGS['first_deadline_seconds']",
            handoff_ratified_min * 60 > handoff_fixture_first,
        )

    if all(v is not None for v in (page_lease, send_unknown)):
        _require(
            "0 < page_delivery.LEASE <= SEND_UNKNOWN_SECONDS",
            0 < page_lease <= send_unknown,
        )

    if page_tries is not None:
        _require("page_delivery.TRIES >= 2", page_tries >= 2)

    appeal_bounds = live_values.get("escalation.APPEAL_CLOCK_BOUNDS")
    if (
        isinstance(appeal_bounds, tuple)
        and len(appeal_bounds) == 2
        and all(type(x) is int for x in appeal_bounds)
    ):
        low, high = appeal_bounds
        _require(
            "0 < APPEAL_CLOCK_BOUNDS[0] < 240 < APPEAL_CLOCK_BOUNDS[1]",
            0 < low < 240 < high,
        )
    else:
        violations.append(
            f"escalation.APPEAL_CLOCK_BOUNDS must be a 2-tuple of ints, got {appeal_bounds!r}"
        )

    lock_timeout = live_values.get("notify.living_audience.RECORD_LOCK_TIMEOUT")
    lock_match = (
        re.fullmatch(r"(\d+)ms", lock_timeout)
        if isinstance(lock_timeout, str)
        else None
    )
    if lock_match is not None and beat is not None:
        lock_ms = int(lock_match.group(1))
        _require(
            "0 < notify.living_audience.RECORD_LOCK_TIMEOUT (ms) < BEAT_SECONDS * 1000",
            0 < lock_ms < beat * 1000,
        )
    else:
        violations.append(
            "notify.living_audience.RECORD_LOCK_TIMEOUT must be a positive '<int>ms' "
            f"duration, got {lock_timeout!r}"
        )

    return violations


def check_static_source_parity(
    register_map: dict[int, RegisterRow],
    root: pathlib.Path = REPO_ROOT,
) -> list[str]:
    """Verify register parity for mapped SQL policy seeds and frontend constants."""
    violations: list[str] = []

    checks = (
        (
            23,
            rf"{_num_lit('7')} days\b",
            root / "packages" / "spine" / "notify" / "send.py",
            rf"interval '{_num_lit('7')} days'",
            "PS-23 notice default expiry SQL literal",
        ),
        (
            24,
            rf"`oncall_page_ack`\s*{_num_lit('30')}\s*min\b",
            root / "db" / "migrations" / "0120_the_page_lane.sql",
            rf"\('oncall_page_ack',\s*'\{{\"minutes\":\s*{_num_lit('30')}\}}',\s*{_num_lit('1')},",
            "PS-24 oncall_page_ack migration seed",
        ),
        (
            107,
            rf"SEAL_WAIT_MS\s*=\s*{_num_lit('10000')}",
            root / "web" / "src" / "ReportPage.tsx",
            rf"\bconst\s+SEAL_WAIT_MS\s*=\s*{_num_lit(r'10_?000')}\b",
            "PS-107 web render-seal abort timeout",
        ),
        (
            118,
            rf'`oncall_backup_ack` version {_num_lit("1")},\s*`\{{(?:"minutes"):\s*{_num_lit("30")}\}}`',
            root / "db" / "migrations" / "0136_nobody_answers_the_backup_then_the_manual_path.sql",
            rf"\('oncall_backup_ack',\s*'\{{\"minutes\":\s*{_num_lit('30')}\}}',\s*{_num_lit('1')},",
            "PS-118 oncall_backup_ack migration seed",
        ),
        (
            119,
            rf'`appeal_answer_escalation` version {_num_lit("1")},\s*`\{{(?:"minutes"):\s*{_num_lit("240")}\}}`',
            root / "db" / "migrations" / "0142_an_unanswered_appeal_is_never_silent.sql",
            rf"\('appeal_answer_escalation',\s*'\{{\"minutes\":\s*{_num_lit('240')}\}}',\s*{_num_lit('1')},",
            "PS-119 appeal_answer_escalation migration seed",
        ),
    )

    for ps_num, reg_pat, path, src_pat, label in checks:
        row = register_map.get(ps_num)
        if row is None:
            violations.append(f"{label}: register row PS-{ps_num} missing")
            continue
        if not re.search(reg_pat, row.cells[1]):
            violations.append(
                f"{label}: register row PS-{ps_num} value cell no longer matches {reg_pat!r}"
            )
        if not path.is_file():
            violations.append(f"{label}: source file missing ({path.name})")
            continue
        src = path.read_text(encoding="utf-8")
        if not re.search(src_pat, src):
            violations.append(
                f"{label}: {path.name} no longer matches expected constant {src_pat!r}"
            )

    return violations


class ProvisionalSettingsRegisterIntegrityTest(unittest.TestCase):
    """F1–F3: structural integrity of `exchange/PROVISIONAL_SETTINGS.md`."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.register_text = read_register_text()
        cls.rows = parse_register(cls.register_text)
        cls.by_id = rows_by_id(cls.rows)

    def test_register_structural_integrity_and_ruling_209_rule(self) -> None:
        violations = check_register_integrity(self.register_text)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_register_exact_baseline_cardinality_and_contiguous_ranges(self) -> None:
        ids = [row.ps_num for row in self.rows]
        self.assertEqual(len(ids), len(set(ids)), "duplicate PS-<N> row detected")
        present = frozenset(ids)
        self.assertTrue(
            BASELINE_REGISTERED_IDS.issubset(present),
            f"missing baseline PS IDs: {sorted(BASELINE_REGISTERED_IDS - present)}",
        )
        # Contiguous ranges PS-1..PS-108 and PS-117..PS-120 hold with zero holes.
        self.assertEqual(
            present & frozenset(range(1, 109)),
            frozenset(range(1, 109)),
            "gap inside PS-1..PS-108",
        )
        self.assertEqual(
            present & frozenset(range(117, 121)),
            frozenset(range(117, 121)),
            "gap inside PS-117..PS-120",
        )
        self.assertEqual(len(BASELINE_REGISTERED_IDS), 112)
        self.assertEqual(min(present), 1, f"unexpected PS ID below 1: {min(present)}")
        self.assertGreaterEqual(len(present), len(BASELINE_REGISTERED_IDS))
        self.assertGreaterEqual(max(present), 120)
        self.assertEqual(
            frozenset(range(1, max(present) + 1)) - present,
            HISTORICAL_UNALLOCATED_IDS,
            "unexpected change in unallocated PS ordinals",
        )

    def test_register_has_zero_empty_cells_across_all_tables(self) -> None:
        self.assertGreaterEqual(len(self.rows), 112)
        for row in self.rows:
            with self.subTest(ps_id=f"PS-{row.ps_num}", line=row.line_no):
                self.assertGreaterEqual(len(row.cells), 4)
                for idx, cell in enumerate(row.cells):
                    self.assertTrue(
                        cell.strip(),
                        f"PS-{row.ps_num} line {row.line_no} cell {idx} is blank",
                    )


class ProvisionalSettingsCitationClosureTest(unittest.TestCase):
    """F4: every `PS-<N>` cited in production sources exists in the register."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.registered_ids = frozenset(
            row.ps_num for row in parse_register(read_register_text())
        )

    def test_packages_spine_production_citations_are_registered(self) -> None:
        citations = scan_production_citations(
            include_migrations=False, include_web=False
        )
        self.assertTrue(
            citations,
            "expected non-empty PS-<N> citations in packages/spine/ production code",
        )
        violations = check_citation_closure(citations, self.registered_ids)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_all_production_sources_citations_are_registered(self) -> None:
        citations = scan_production_citations(
            include_migrations=True, include_web=True
        )
        self.assertGreaterEqual(
            len(citations),
            6,
            f"unexpectedly few cited PS IDs across production sources: {sorted(citations)}",
        )
        violations = check_citation_closure(citations, self.registered_ids)
        self.assertEqual(violations, [], "\n".join(violations))


class ProvisionalSettingsLiveParityTest(unittest.TestCase):
    """F5–F8: two-way live code-to-register parity, positive bounds & ordering."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.register_map = rows_by_id(parse_register(read_register_text()))
        cls.live_values = collect_live_python_values()

    def test_live_python_constants_match_register_two_way(self) -> None:
        violations = check_live_parity(self.register_map, self.live_values)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_every_live_parity_spec_targets_a_unique_live_key_or_amendment(self) -> None:
        # Every collected live key is backed by at least one spec in LIVE_PARITY_SPECS.
        spec_keys = {spec.key for spec in LIVE_PARITY_SPECS}
        self.assertEqual(
            set(self.live_values.keys()),
            spec_keys,
            "collect_live_python_values() and LIVE_PARITY_SPECS diverged",
        )

    def test_sql_seeds_and_web_constants_match_register_two_way(self) -> None:
        violations = check_static_source_parity(self.register_map)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_all_live_provisional_constants_are_positive_finite_and_ordered(self) -> None:
        violations = check_bounds_and_order(self.live_values)
        self.assertEqual(violations, [], "\n".join(violations))

    def test_ps_20_member_sign_in_known_live_divergence_is_pinned_and_bounded(
        self,
    ) -> None:
        """Pin the known live divergence between PS-20 and `member_sign_in.py`.

        PS-20 records MB-2's earlier plan seed ("six digits, ten minutes, five
        attempts per fifteen minutes"), while `member_sign_in.py` notes its
        provisional numbers are not yet checked against the founder's register.
        `CODE_MINUTES == 10` is bound in `LIVE_PARITY_SPECS`; the two divergent
        values are pinned openly here so a reconciliation PR promotes them
        visibly rather than hiding drift.
        """
        row = self.register_map[20]
        self.assertRegex(row.cells[1], r"\bsix digits\b")
        self.assertRegex(row.cells[1], r"\bfive attempts per fifteen minutes\b")
        self.assertIs(type(member_sign_in.CODE_DIGITS), int)
        self.assertEqual(
            member_sign_in.CODE_DIGITS,
            8,
            "member_sign_in.CODE_DIGITS changed — reconcile with PS-20 and promote into LIVE_PARITY_SPECS",
        )
        self.assertEqual(
            member_sign_in.CAP_SHORT,
            (3, 15),
            "member_sign_in.CAP_SHORT changed — reconcile with PS-20 and promote into LIVE_PARITY_SPECS",
        )
        self.assertGreater(member_sign_in.CODE_DIGITS, 0)
        self.assertGreater(member_sign_in.CAP_SHORT[0], 0)
        self.assertEqual(member_sign_in.CAP_SHORT[1], 15)


class ProvisionalSettingsGuardDiscriminationTest(unittest.TestCase):
    """In-memory mutation probes proving every guard helper genuinely fails."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.register_text = read_register_text()
        cls.rows = parse_register(cls.register_text)
        cls.register_map = rows_by_id(cls.rows)
        cls.registered_ids = frozenset(cls.register_map.keys())
        cls.live_values = collect_live_python_values()

    def test_mutation_deleting_a_ps_row_fails_integrity(self) -> None:
        mutated = "\n".join(
            line
            for line in self.register_text.splitlines()
            if not line.lstrip().startswith("| PS-4 ")
        )
        violations = check_register_integrity(mutated)
        self.assertTrue(
            any("4" in v for v in violations),
            f"deleting PS-4 should fail integrity, got {violations!r}",
        )

    def test_mutation_duplicating_a_ps_id_fails_integrity(self) -> None:
        ps1_line = next(
            line
            for line in self.register_text.splitlines()
            if line.lstrip().startswith("| PS-1 ")
        )
        mutated = self.register_text + "\n" + ps1_line + "\n"
        violations = check_register_integrity(mutated)
        self.assertTrue(
            any("duplicate PS-1" in v for v in violations),
            f"duplicating PS-1 should fail integrity, got {violations!r}",
        )

    def test_append_only_ps_121_passes_integrity_and_register_invariants(self) -> None:
        ps121_row = (
            "| PS-121 | `SYNTHETIC_APPEND = 5` | `synthetic.py` | the hand | "
            "append-only growth probe | measured pilot | no | no |"
        )
        appended = self.register_text + "\n" + ps121_row + "\n"
        self.assertEqual(
            check_register_integrity(appended),
            [],
            "valid append-only PS-121 row must pass check_register_integrity",
        )
        mod = sys.modules[__name__]
        with mock.patch.object(mod, "read_register_text", return_value=appended):
            suite = unittest.TestLoader().loadTestsFromTestCase(
                ProvisionalSettingsRegisterIntegrityTest
            )
            stream = io.StringIO()
            result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
        self.assertTrue(
            result.wasSuccessful(),
            f"append-only PS-121 must pass ProvisionalSettingsRegisterIntegrityTest: "
            f"{stream.getvalue()}",
        )

    def test_mutation_ps_0_row_fails_integrity(self) -> None:
        ps0_row = (
            "| PS-0 | `SYNTHETIC_ZERO = 1` | `synthetic.py` | the hand | "
            "non-positive ID probe | never | no | no |"
        )
        mutated = self.register_text + "\n" + ps0_row + "\n"
        violations = check_register_integrity(mutated)
        self.assertTrue(
            any("non-positive" in v and "0" in v for v in violations),
            f"adding PS-0 must fail check_register_integrity, got {violations!r}",
        )
        mod = sys.modules[__name__]
        with mock.patch.object(mod, "read_register_text", return_value=mutated):
            suite = unittest.TestLoader().loadTestsFromTestCase(
                ProvisionalSettingsRegisterIntegrityTest
            )
            stream = io.StringIO()
            result = unittest.TextTestRunner(stream=stream, verbosity=0).run(suite)
        self.assertFalse(
            result.wasSuccessful(),
            "adding PS-0 must fail ProvisionalSettingsRegisterIntegrityTest",
        )

    def test_mutation_introducing_a_new_numbering_gap_fails_integrity(self) -> None:
        gap_row = (
            "| PS-122 | `SYNTHETIC = 1` | `synthetic.py` | the hand | "
            "synthetic gap probe | never | no | no |"
        )
        mutated = self.register_text + "\n" + gap_row + "\n"
        violations = check_register_integrity(mutated)
        self.assertTrue(
            any("121" in v for v in violations),
            f"introducing PS-122 without PS-121 should fail integrity, got {violations!r}",
        )

    def test_mutation_removing_ruling_209_scope_statement_fails_integrity(self) -> None:
        mutated = self.register_text.replace(
            "binds the fictional campus only", "binds every campus"
        )
        violations = check_register_integrity(mutated)
        self.assertTrue(
            any("Ruling 209" in v for v in violations),
            f"removing Ruling 209 scope statement should fail, got {violations!r}",
        )

    def test_mutation_unregistered_ps_999_citation_fails_closure(self) -> None:
        citations = scan_production_citations(
            include_migrations=False, include_web=False
        )
        citations[999] = ["packages/spine/synthetic_probe.py"]
        violations = check_citation_closure(citations, self.registered_ids)
        self.assertTrue(
            any("PS-999" in v for v in violations),
            f"unregistered PS-999 citation should fail closure, got {violations!r}",
        )

    def test_mutation_drifting_live_python_constant_fails_parity(self) -> None:
        for key, drifted in (
            ("worker.BEAT_SECONDS", 60),
            ("ride_back.STALE_SENDING_SECONDS", 301),
            ("notify.send.SEND_UNKNOWN_SECONDS", 45),
            ("notify.living_audience.RECORD_LOCK_TIMEOUT", "500ms"),
            ("member_sign_in.CODE_MINUTES", 15),
            ("route.resolve._UNGOVERNED_ACK", timedelta(minutes=10)),
            ("pipeline.BUDGETS.min_confidence", 0.5),
            ("understand.client.MAX_STREAM_BYTES", 4 * 1024 * 1024),
        ):
            with self.subTest(key=key):
                mutated = dict(self.live_values)
                mutated[key] = drifted
                violations = check_live_parity(self.register_map, mutated)
                self.assertTrue(
                    any(key in v for v in violations),
                    f"drifting {key} to {drifted!r} must fail parity",
                )

    def test_mutation_drifting_register_row_value_fails_two_way_parity(self) -> None:
        mutated_map = dict(self.register_map)
        row = mutated_map[1]
        mutated_cells = (row.cells[0], "`BEAT_SECONDS = 45`") + row.cells[2:]
        mutated_map[1] = RegisterRow(row.line_no, row.ps_num, row.raw_id, mutated_cells)
        violations = check_live_parity(mutated_map, self.live_values)
        self.assertTrue(
            any("PS-1" in v for v in violations),
            f"register-side drift on PS-1 must fail two-way parity, got {violations!r}",
        )

    def test_mutation_register_prefix_and_suffix_digit_drift_fails_two_way_parity(
        self,
    ) -> None:
        live_cases = (
            ("ps1_suffix_300", 1, "`BEAT_SECONDS = 30`", "`BEAT_SECONDS = 300`"),
            ("ps1_decimal_30_5", 1, "`BEAT_SECONDS = 30`", "`BEAT_SECONDS = 30.5`"),
            ("ps1_prefix_130", 1, "`BEAT_SECONDS = 30`", "`BEAT_SECONDS = 130`"),
            ("ps2_prefix_16_0", 2, "6.0 s", "16.0 s"),
            ("ps12_prefix_12_min", 12, "2 min per contact", "12 min per contact"),
            ("ps21_suffix_100", 21, "`CARDS_PER_BEAT = 10`", "`CARDS_PER_BEAT = 100`"),
            ("ps22_suffix_0_55", 22, "error rate 0.5", "error rate 0.55"),
            ("ps81_suffix_6_05", 81, "first-progress6.0", "first-progress6.05"),
            (
                "ps82_suffix_10240",
                82,
                "MAX_FRAME_BYTES=4*1024*1024",
                "MAX_FRAME_BYTES=4*1024*10240",
            ),
            ("ps90_suffix_cap200", 90, "admission cap20", "admission cap200"),
            (
                "ps104_suffix_600",
                104,
                "`SEND_UNKNOWN_SECONDS = 60`",
                "`SEND_UNKNOWN_SECONDS = 600`",
            ),
            (
                "ps108_suffix_20",
                108,
                "`UNRENDERED_MINUTES = 2`",
                "`UNRENDERED_MINUTES = 20`",
            ),
            ("ps119_suffix_14400", 119, "1 to 1440", "1 to 14400"),
        )
        for label, ps_num, old_sub, new_sub in live_cases:
            with self.subTest(case=label):
                row = self.register_map[ps_num]
                self.assertIn(old_sub, row.cells[1])
                drifted_cell = row.cells[1].replace(old_sub, new_sub, 1)
                mutated_map = dict(self.register_map)
                mutated_map[ps_num] = RegisterRow(
                    row.line_no,
                    row.ps_num,
                    row.raw_id,
                    (row.cells[0], drifted_cell) + row.cells[2:],
                )
                violations = check_live_parity(mutated_map, self.live_values)
                self.assertTrue(
                    any(f"PS-{ps_num}" in v for v in violations),
                    f"register digit drift {label} must fail live parity, got {violations!r}",
                )

        static_cases = (
            ("ps23_prefix_17_days", 23, "7 days", "17 days"),
            ("ps24_suffix_300_min", 24, "`oncall_page_ack` 30 min", "`oncall_page_ack` 300 min"),
            ("ps107_suffix_100000", 107, "`SEAL_WAIT_MS = 10000`", "`SEAL_WAIT_MS = 100000`"),
            ("ps118_suffix_300", 118, '{"minutes": 30}', '{"minutes": 300}'),
            ("ps119_suffix_2400", 119, '{"minutes": 240}', '{"minutes": 2400}'),
        )
        for label, ps_num, old_sub, new_sub in static_cases:
            with self.subTest(case=label):
                row = self.register_map[ps_num]
                self.assertIn(old_sub, row.cells[1])
                drifted_cell = row.cells[1].replace(old_sub, new_sub, 1)
                mutated_map = dict(self.register_map)
                mutated_map[ps_num] = RegisterRow(
                    row.line_no,
                    row.ps_num,
                    row.raw_id,
                    (row.cells[0], drifted_cell) + row.cells[2:],
                )
                violations = check_static_source_parity(mutated_map)
                self.assertTrue(
                    any(f"PS-{ps_num}" in v for v in violations),
                    f"static register digit drift {label} must fail parity, got {violations!r}",
                )

    def test_mutation_register_unit_drift_fails_two_way_parity(self) -> None:
        live_unit_cases = (
            ("ps81_first_progress_minutes", 81, "first-progress6.0 seconds", "first-progress6.0 minutes"),
            ("ps81_hard_timeout_minutes", 81, "hard timeout30.0 seconds", "hard timeout30.0 minutes"),
            ("ps81_card_landing_minutes", 81, "card landing4.5 seconds", "card landing4.5 minutes"),
            ("ps9_adapter_ms", 9, "10.0 / 300 s", "10.0 / 300 ms"),
            ("ps9_lock_timeout_s", 9, "`lock_timeout` 250 ms", "`lock_timeout` 250 s"),
            ("ps26_lock_timeout_s", 26, "RA-1's 250 ms", "RA-1's 250 s"),
            ("ps20_ten_hours", 20, "ten minutes", "ten hours"),
            ("ps2_first_progress_min", 2, "6.0 s", "6.0 min"),
        )
        for label, ps_num, old_sub, new_sub in live_unit_cases:
            with self.subTest(case=label):
                row = self.register_map[ps_num]
                self.assertIn(old_sub, row.cells[1])
                drifted_cell = row.cells[1].replace(old_sub, new_sub, 1)
                mutated_map = dict(self.register_map)
                mutated_map[ps_num] = RegisterRow(
                    row.line_no,
                    row.ps_num,
                    row.raw_id,
                    (row.cells[0], drifted_cell) + row.cells[2:],
                )
                violations = check_live_parity(mutated_map, self.live_values)
                self.assertTrue(
                    any(f"PS-{ps_num}" in v for v in violations),
                    f"register unit drift {label} must fail live parity, got {violations!r}",
                )

        static_unit_cases = (
            ("ps23_days_to_weeks", 23, "7 days", "7 weeks"),
            ("ps24_min_to_hours", 24, "`oncall_page_ack` 30 min", "`oncall_page_ack` 30 hours"),
        )
        for label, ps_num, old_sub, new_sub in static_unit_cases:
            with self.subTest(case=label):
                row = self.register_map[ps_num]
                self.assertIn(old_sub, row.cells[1])
                drifted_cell = row.cells[1].replace(old_sub, new_sub, 1)
                mutated_map = dict(self.register_map)
                mutated_map[ps_num] = RegisterRow(
                    row.line_no,
                    row.ps_num,
                    row.raw_id,
                    (row.cells[0], drifted_cell) + row.cells[2:],
                )
                violations = check_static_source_parity(mutated_map)
                self.assertTrue(
                    any(f"PS-{ps_num}" in v for v in violations),
                    f"static register unit drift {label} must fail parity, got {violations!r}",
                )

    def test_mutation_non_positive_non_finite_or_bool_constant_fails_bounds(self) -> None:
        for label, key, bad_val in (
            ("zero", "worker.BEAT_SECONDS", 0),
            ("negative", "ride_back.UNSENT_ASK_SECONDS", -1),
            ("nan", "pipeline.BUDGETS.min_confidence", float("nan")),
            ("inf", "pipeline.BUDGETS.hard_timeout_seconds", float("inf")),
            ("bool_as_int", "notify.send.RESENDS_ON_AMBIGUITY", True),
            ("zero_timedelta", "page_delivery.LEASE", timedelta(0)),
            ("empty_str", "page_delivery.BACKUP_ACK", "   "),
            ("zero_lock_ms", "notify.living_audience.RECORD_LOCK_TIMEOUT", "0ms"),
            ("bad_lock_unit", "notify.living_audience.RECORD_LOCK_TIMEOUT", "250s"),
        ):
            with self.subTest(case=label):
                mutated = dict(self.live_values)
                mutated[key] = bad_val
                violations = check_bounds_and_order(mutated)
                self.assertTrue(
                    any(key in v for v in violations),
                    f"invalid bound {label} on {key} must fail, got {violations!r}",
                )

    def test_mutation_violating_ordering_invariants_fails(self) -> None:
        cases = (
            (
                "stale_ge_unsent",
                {"ride_back.STALE_SENDING_SECONDS": 900},
                "STALE_SENDING_SECONDS < UNSENT_ASK_SECONDS",
            ),
            (
                "gap_ge_confidence",
                {"pipeline.BUDGETS.min_candidate_gap": 0.45},
                "min_candidate_gap < min_confidence",
            ),
            (
                "frame_ge_stream",
                {"understand.client.MAX_FRAME_BYTES": 8 * 1024 * 1024},
                "MAX_FRAME_BYTES < MAX_STREAM_BYTES",
            ),
            (
                "ack_ge_sla",
                {"route.resolve._UNGOVERNED_ACK": timedelta(minutes=30)},
                "_UNGOVERNED_ACK < _UNGOVERNED_SLA",
            ),
            (
                "budget_plus_sms_ge_unknown",
                {"notify.twilio_shape.SMS_TOTAL_SECONDS": 35.0},
                "SEND_BUDGET_SECONDS + SMS_TOTAL_SECONDS < SEND_UNKNOWN_SECONDS",
            ),
        )
        for label, patch, expected_fragment in cases:
            with self.subTest(case=label):
                mutated = dict(self.live_values)
                mutated.update(patch)
                violations = check_bounds_and_order(mutated)
                self.assertTrue(
                    any(expected_fragment in v for v in violations),
                    f"ordering mutation {label} must fail with {expected_fragment!r}, "
                    f"got {violations!r}",
                )


if __name__ == "__main__":
    unittest.main()
