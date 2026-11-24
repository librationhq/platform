"""SKELETON (#502 slice 1): the loopback transport. Behaviour not built yet."""
from __future__ import annotations

LOOPBACK = "127.0.0.1"


class SendNotAttempted(Exception):
    """The send provably never left. Skeleton."""
