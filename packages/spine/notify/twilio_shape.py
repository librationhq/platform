"""SKELETON (#502 slice 1): the Twilio-shaped SMS adapter. Behaviour not built yet."""
from __future__ import annotations

from packages.spine.notify.provider import SendAmbiguous
from packages.spine.notify.wire_transport import SendNotAttempted  # noqa: F401

SMS_CONNECT_SECONDS = 5.0
SMS_TOTAL_SECONDS = 20.0


class TwilioShapedSms:
    wire = "fake"

    def __init__(self, *, port, account, secret, sender,
                 connect_seconds=SMS_CONNECT_SECONDS,
                 total_seconds=SMS_TOTAL_SECONDS):
        self.port = port

    def send(self, *, endpoint, body, client_ref):
        raise SendAmbiguous("adapter fault: not built")
