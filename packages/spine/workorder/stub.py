"""The VENDOR adapter with the wire STUBBED — §6 Phase 1, verbatim:
"CMMS adapter built to the contract, stubbed at the wire".

**THE STUB CAN NEVER RETURN `Created`.** A stub that fabricates a
vendor id would seal `workorder.linked` for a crossing that never
happened — presumed shown as confirmed, in the append-only store, at
the exact boundary §5.3's visible states exist to keep honest. So its
`create` records what WOULD have crossed (the packet sha and the
correlation key, which ride the refusal into the
`workorder.sync_degraded` seal) and refuses, typed. When Phase 2 wires
a live vendor, THIS class is replaced by one that talks to it — the
contract, the store, and every seal stay put.
"""
from __future__ import annotations

from packages.spine.workorder.contract import (
    CONTRACT_VERSION, Created, CreateRequest, PollResult, RedactedPacketView,
    Refused)


class StubbedVendor:
    """Built to the contract; the wire does not exist."""

    def __init__(self):
        #: What WOULD have crossed, in memory, for witnesses to read.
        #: The durable record is the `workorder.sync_degraded` seal —
        #: this list is test-side corroboration, not the record.
        self.would_have_crossed: list[CreateRequest] = []

    def create(self, request: CreateRequest) -> Created | Refused:
        from packages.spine.workorder.store import (
            _refuse_a_foreign_contract, packet_sha256)
        if type(request) is not CreateRequest:
            raise ValueError(
                "request must be an exact CreateRequest, not a subclass or "
                "unrecognized type")
        if type(request.contract_version) is not str:
            raise ValueError(
                f"this port speaks {CONTRACT_VERSION!r}; "
                f"request.contract_version must be an exact str, got "
                f"{type(request.contract_version).__name__}")
        if request.contract_version != CONTRACT_VERSION:
            raise ValueError(
                f"this port speaks {CONTRACT_VERSION!r}; the request "
                f"declares {request.contract_version!r}")
        if type(request.packet) is not RedactedPacketView:
            raise ValueError(
                "request.packet must be an exact RedactedPacketView")
        if type(request.idempotency_key) is not str:
            raise ValueError(
                "request.idempotency_key must be an exact str")
        # Both implementations check, or the check is a fact about one
        # port rather than about the contract.
        _refuse_a_foreign_contract(request)
        self.would_have_crossed.append(request)
        return Refused(cause="wire_stubbed",
                       packet_sha256=packet_sha256(request.packet),
                       idempotency_key=request.idempotency_key)

    def poll(self, their_ref: str) -> PollResult:
        raise ValueError(
            "the stubbed wire has nothing to poll: no create ever "
            "crossed it, so a their_ref cannot exist. Polling a stub "
            "returning fabricated statuses would be sync theatre")
