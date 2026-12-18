"""THE WIRES A STARTED WORKER HOLDS (#502 slice 2): assembled once, at boot, from a PORT and nothing else.

**WHAT IT ASSEMBLES.** With `SPINE_SMS_FAKE_PORT` unset, nothing: the worker says `wires unconfigured`, byte for byte
as before, and every organ that needs the SMS seam says so. With it set to a port, one `TwilioShapedSms` on the
loopback address (`wire_transport.LOOPBACK`, a constant in code) at that port: the provider fake, a separate process
(`tests/sms_provider_fake.py`, or anything an operator runs there). Page delivery, the notice drive and the
ride-back ask all get it. Email stays unconfigured (slice 3).

**THE CONFIGURATION IS A PORT, SO NO HOST CAN BE SMUGGLED IN.** The value must be one to five plain ASCII decimal
digits naming a port from 1 to 65535, with nothing around them; anything else (a URL, a host and port, a port with
something after it, a sign, a blank, digits of another script, an empty value) refuses the boot, naming the
variable and never repeating the value. No URL is parsed, no name resolved, no proxy variable read: the
transport's raw sockets honour none (the attacker's P1, P7).

**THE PLACEHOLDERS ARE CONSTANTS, NOT CONFIGURATION.** The fake checks a credential and owns a sender, as a provider
does, so the adapter presents them: `FAKE_ACCOUNT`, `FAKE_CREDENTIAL` and `FAKE_SENDER` below, fictional and fixed.
They are not a key and none exists: no configuration can point this worker at a real provider or hand it a real
credential. A real destination, its credential's custody and its variable names are the founder's, at activation
(#550); this module does not touch the activation sheet.

**WHAT THIS DOES NOT PROVE.** Loopback is a host boundary, not a network boundary: a forwarder on this host could
carry the bytes onward. What holds whatever listens on the port: no credential exists, the adapter refuses any
number outside the fictional register (`twilio_shape`), and the notice drive refuses a campus that is not
synthetic while its wire is this one (`send._enclosure`), as page delivery and the ride-back do.

**THE BUDGET'S INEQUALITY IS CHECKED HERE** (`budget.py`): a wire whose call could outlast the sweep together with
the beat's budget refuses the boot, so a second worker can never steal its live call.
"""
from __future__ import annotations

from collections.abc import Mapping
import math

from packages.spine.notify import budget as _budget
from packages.spine.notify import send as _send
from packages.spine.notify import twilio_shape

#: The one variable this module reads. Engineering's name, not the activation sheet's.
PORT_VARIABLE = "SPINE_SMS_FAKE_PORT"
#: The loopback wire's fictional account, credential placeholder and owned sender. Not a key.
FAKE_ACCOUNT = "loopback-fake-account"
FAKE_CREDENTIAL = "loopback-fake-placeholder-not-a-key"
FAKE_SENDER = "+12025550100"

UNCONFIGURED = "worker: wires unconfigured — sms (no provider), email (no provider)"
WIRED = "worker: wires — sms (the loopback provider fake), email (no provider)"
NOT_A_PORT = (f"worker: {PORT_VARIABLE} is set but is not a port: it must name the provider fake's port in plain "
              "decimal digits and nothing else (no host, no address, no sign, no blank); refusing to boot")
TOO_SLOW = ("worker: the SMS wire's total deadline plus the beat's send budget is not under SEND_UNKNOWN_SECONDS, "
            "so another worker's sweep could call a live send unknown; refusing to boot")
BAD_ENV = "worker: wires environment must be a mapping; refusing to boot"
BAD_WIRE = "worker: the SMS wire configuration is invalid; refusing to boot"

_MISSING = object()


def _finite_real(value) -> bool:
    if type(value) is float:
        return math.isfinite(value)
    if type(value) is int:
        try:
            return math.isfinite(float(value))
        except OverflowError:
            return False
    return False


def _port(value: str) -> int | None:
    if type(value) is not str:
        return None
    if not (0 < len(value) <= 5 and value.isascii() and value.isdigit()):
        return None
    if value[0] == "0":
        return None
    port = int(value)
    return port if 1 <= port <= 65535 else None


def assemble_wires(env) -> tuple[object | None, str]:
    """`(sms adapter or None, the boot line that says so)`. Raises `SystemExit` naming `PORT_VARIABLE` when it is
    set to anything but a port, and when the budget's inequality would not hold."""
    if not isinstance(env, Mapping):
        raise SystemExit(BAD_ENV)
    try:
        raw_port = env.get(PORT_VARIABLE, _MISSING)
    except Exception:
        raise SystemExit(BAD_ENV) from None
    if raw_port is _MISSING:
        return None, UNCONFIGURED
    port = _port(raw_port)
    if port is None:
        raise SystemExit(NOT_A_PORT)
    budget_seconds = _budget.SEND_BUDGET_SECONDS
    total = twilio_shape.SMS_TOTAL_SECONDS
    unknown_seconds = _send.SEND_UNKNOWN_SECONDS
    if not (
        _finite_real(budget_seconds)
        and _finite_real(total)
        and _finite_real(unknown_seconds)
        and budget_seconds >= 0
        and total > 0
        and unknown_seconds > 0
        and budget_seconds + total < unknown_seconds
    ):
        raise SystemExit(TOO_SLOW)
    connect_seconds = twilio_shape.SMS_CONNECT_SECONDS
    if not (_finite_real(connect_seconds) and connect_seconds > 0):
        raise SystemExit(BAD_WIRE)
    try:
        sms = twilio_shape.TwilioShapedSms(
            port=port,
            account=FAKE_ACCOUNT,
            secret=FAKE_CREDENTIAL,
            sender=FAKE_SENDER,
            connect_seconds=connect_seconds,
            total_seconds=total,
        )
    except (ValueError, TypeError, OverflowError):
        raise SystemExit(BAD_WIRE) from None
    return sms, WIRED
