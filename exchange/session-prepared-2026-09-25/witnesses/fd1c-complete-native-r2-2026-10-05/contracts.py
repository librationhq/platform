"""FD1c source-only witness contracts for the concrete fixture successor.

The future separately qualified caller supplies exactly one fresh CaseFixture
per selected method (and its named subcases). Missing interfaces are apparatus
failures; they are never intended behavioral reds.
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from ssl import SSLContext
from typing import Any, Protocol

LAW_BASIS = "f05c1bc6be77437b03643cf3e9b7aac83a8eb36b"
BASIS = "afb178b537779feb751dd827b3aa36538cd56d9c"
PLAN_PIN = (39454, "837d501800eaacb9c03eb3a203f3417db95ea33c20c86fe37ee7e53ab8e8a1da")
PLAN_DOOR_PIN = (25403, "500563ea3c7fcd3f65e0f4f0d62f87581bf433f88aa6ff60e437dd6d490e7769")
FRONTEND_CANDIDATE = "17aecbdb"
PROTOCOL = 2
BINDING = 1
COOKIE_NAME = "__Secure-member_attempt"
BODY_LIMIT = 262144
RESPONSE_LIMIT = 1048576
CONTENT_LIMIT = 20000
CONTACT_LIMIT = 320
DATE_LIMIT = 64
CHALLENGE_LIMIT = 1024
WAIT = 10.0
JOIN = 40.0
POLL = 0.01

# Proposed T2 values, UNREGISTERED and UNRUN. No campus duration is selected.
FICTIONAL_POLICY = {
    "policy_ref": "fictional-fd1c-control-v2",
    "policy_version": 1,
    "issued_seconds": 120,
    "metadata_seconds": 600,
    "live_issued_limit": 4,
    "pause_admission": "closed",
    "restore_admission": "current-generation-only",
    "old_generation_reads": "closed-until-certified",
}
VECTOR_T = "00000000-0000-4000-8000-000000000001"
VECTOR_A = "00000000-0000-4000-8000-000000000002"
VECTOR_G = "00000000-0000-4000-8000-000000000003"
VECTOR_N = "AAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAAA"
VECTOR_I = "2026-10-04T00:00:00.000000Z"
VECTOR_KID = "fictional-v2"
VECTOR_SECRET = bytes(range(32))
COOKIE_ENCODING = "unpadded-base64url-32"

class ApparatusFailure(RuntimeError):
    """A fixed-category setup/qualification failure, never product evidence."""

@dataclass(frozen=True)
class FilePin:
    path: Path
    size: int
    digest: str

@dataclass(frozen=True)
class Qualification:
    mode: str
    source_basis: str
    source_pins: tuple[FilePin, ...]
    admission_pins: tuple[FilePin, ...]
    construction_pin: FilePin
    completed_utc: datetime
    actor: str
    native_driver_version: str
    public_origin: str
    server_instance: str

@dataclass(frozen=True)
class BrowserRecord:
    """Actual retained actions/DOM/AX/network/focus, not synthesized assertions."""
    operation: str
    actual_pin: FilePin
    backend: str
    scripts_enabled: bool
    actions: tuple[dict[str, Any], ...]
    before: dict[str, Any]
    after: dict[str, Any]
    requests: tuple[dict[str, Any], ...]
    console: tuple[dict[str, Any], ...]
    observations: tuple[dict[str, Any], ...]
    original_errors: tuple[dict[str, Any], ...]
    started_utc: datetime
    completed_utc: datetime

@dataclass(frozen=True)
class ControlReceipt:
    """Actual fixture act; caller retains its native/source/clock custody."""
    operation: str
    actor_pid: int | None
    native_steps: tuple[dict[str, Any], ...]
    source_pins: tuple[FilePin, ...]
    original_errors: tuple[dict[str, Any], ...]
    completed_utc: datetime
    actual_pin: FilePin

@dataclass(frozen=True)
class VariantReceipt:
    control: str
    source_before: FilePin
    source_after: FilePin
    patch_pin: FilePin
    serving_manifest_pin: FilePin
    act: ControlReceipt

class Lifecycle(Protocol):
    def expire_unswept(self, attempt_id: str) -> ControlReceipt: ...
    def erase(self, attempt_id: str, *, source: bool) -> ControlReceipt: ...
    def pause(self) -> ControlReceipt: ...
    def resume(self) -> ControlReceipt: ...
    def close_policy(self) -> ControlReceipt: ...
    def unset_policy(self) -> ControlReceipt: ...
    def sweep(self) -> ControlReceipt: ...
    def snapshot(self) -> ControlReceipt: ...
    def restore_under_new_generation(self) -> ControlReceipt: ...
    def restart(self) -> ControlReceipt: ...
    def rotate_key(self, *, revoke_old: bool) -> ControlReceipt: ...
    def certify_old_generation_read_only(self) -> ControlReceipt: ...
    def fill_admission_window(self) -> ControlReceipt: ...
    def age_admission_window(self) -> ControlReceipt: ...
    def protected_lane_and_quiet_cleanup(self) -> ControlReceipt: ...
    def activate_conservative_posture(self) -> ControlReceipt: ...
    def replace_issued_nonce(self, attempt_id: str) -> ControlReceipt: ...
    def shield_current_report(self, report_id: str) -> ControlReceipt: ...

class Browser(Protocol):
    # These are fixture adapter methods over actual supported browser/AT APIs,
    # not proposed product hooks. Unavailable actual adapters refuse as apparatus failures.
    def observe(self, operation: str, *, origins: tuple[str, ...],
                values: dict[str, str], attempts: tuple[str, ...]) -> BrowserRecord: ...

class Faults(Protocol):
    # Enter/exit returns a qualified context manager which installs a real
    # fictional SQL constraint/trigger or the precise declared observation cut.
    # No fabricated driver exception is permissible.
    def real_lineage_fault(self, kind: str) -> Any: ...
    def commit_boundary(self, kind: str) -> Any: ...
    def issuer_entropy(self, *, secret: bytes) -> Any: ...
    def poison_queued_payload(self, overflow_id: str) -> ControlReceipt: ...
    def world_lock(self) -> Any: ...

class Controls(Protocol):
    # Future source patch/build receipts must identify exact subject/hunk/hash,
    # restore the positive, and keep all setup/permissions/source checks.
    def safeguard(self, control: str) -> Any: ...

@dataclass(frozen=True)
class CaseFixture:
    qualification: Qualification
    mode: str
    tenant_id: str
    origin: str
    ssl_context: SSLContext | None
    driver: Any
    owner: Any
    observer: Any
    drainer: Any
    damper: Any
    creator: str
    runtime_role: str
    lifecycle: Lifecycle
    browser: Browser
    faults: Faults
    controls: Controls
    peer: Any | None
    expected_help: tuple[str, ...]
    expected_field_messages: dict[str, str]
    expected_words_pin: FilePin | None
    expected_profile: dict[str, Any]
    signing_keys: dict[str, bytes]
    request_pid: Any
    legacy_headers: dict[str, str]
    mounted_entry: str
    schedule: str
    logs: Any
    clock_query: str
    generation_file: Path
    control_hunks: dict[str, FilePin]
    expected_browser_backend: str
    projection_probe: tuple[str, dict[str, str]]
    incumbent_document_pin: FilePin | None
    # logs.capture() yields actual owned application/access log records.
    # request_pid is an observation-only bound factory capture: actual fresh
    # API backend PID, preserving factory arguments, return and exceptions.
    # Its source/cut must be qualified before an ordering witness runs.

@dataclass(frozen=True)
class Phase:
    phase: str
    test: str
    observed_utc: datetime
    values: dict[str, Any]
