"""THE WIRES A STARTED WORKER HOLDS (#502 slice 2): assembled once, at boot, from a PORT and nothing else.

**WHAT IT ASSEMBLES.** With `SPINE_SMS_FAKE_PORT` unset, nothing: the worker says `wires unconfigured`, byte for byte
as before, and every organ that needs the SMS seam says so. With it set to a port, one `TwilioShapedSms` on the
loopback address (`wire_transport.LOOPBACK`, a constant in code) at that port: the provider fake, a separate process
(`tests/sms_provider_fake.py`, or anything an operator runs there). Page delivery, the notice drive and the
ride-back ask all get it. Email stays unconfigured unless its own port is set too (below).

**THE EMAIL WIRE (#502, the email slice) IS A SECOND PORT, AND IT RIDES BEHIND THE SMS ONE.** With
`SPINE_EMAIL_FAKE_PORT` set as well, one `ses_shape.SesShapedEmail` on the loopback address at that port: the email
provider fake (`tests/email_provider_fake.py`), with its own placeholder sender. The notice drive mints and sends
email rows through it. It is held to the same rules: a port and nothing else, the same placeholder account and
credential, and the budget's inequality for its own total. The dispatch organ is gated on the SMS seam
(`worker.beat`), so an email port without the SMS port would send nothing: that refuses the boot. With only the SMS
port set, nothing here changes, the boot line included.

**AN EMAIL WIRE ONLY WITH THE KEY ITS OPT-OUT LINKS ARE SIGNED WITH (#502 round two, the attacker's R3).** Every
email carries its own opt-out link (ruling 116), signed with the deploy's one secret, `SPINE_SESSION_SECRET`, which
the API holds too (`send._stop_key`). Unset, the worker would sign with a key of its own that no other process can
check, and every link it emailed would stop nothing. So with the email port set and that secret unset, no email
wire is started and the boot line says why, naming the variable; the SMS wire starts as it would alone. The boot
is not refused: a missing secret costs the email channel, never the texts.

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

from packages.spine.notify import budget as _budget
from packages.spine.notify import ses_shape, twilio_shape
from packages.spine.notify.send import SEND_UNKNOWN_SECONDS, STOP_KEY_VARIABLE, stop_key_is_shared

#: The one variable this module reads. Engineering's name, not the activation sheet's.
PORT_VARIABLE = "SPINE_SMS_FAKE_PORT"
#: The loopback wire's fictional account, credential placeholder and owned sender. Not a key.
FAKE_ACCOUNT = "loopback-fake-account"
FAKE_CREDENTIAL = "loopback-fake-placeholder-not-a-key"
FAKE_SENDER = "+12025550100"
#: The email wire's variable, and its fake's owned sender: fictional, fixed, not configuration.
EMAIL_PORT_VARIABLE = "SPINE_EMAIL_FAKE_PORT"
FAKE_EMAIL_SENDER = "notices@example.edu"

UNCONFIGURED = "worker: wires unconfigured — sms (no provider), email (no provider)"
WIRED = "worker: wires — sms (the loopback provider fake), email (no provider)"
BOTH_WIRED = "worker: wires — sms (the loopback provider fake), email (the loopback provider fake)"
NOT_A_PORT = (f"worker: {PORT_VARIABLE} is set but is not a port: it must name the provider fake's port in plain "
              "decimal digits and nothing else (no host, no address, no sign, no blank); refusing to boot")
TOO_SLOW = ("worker: the SMS wire's total deadline plus the beat's send budget is not under SEND_UNKNOWN_SECONDS, "
            "so another worker's sweep could call a live send unknown; refusing to boot")
EMAIL_NOT_A_PORT = (f"worker: {EMAIL_PORT_VARIABLE} is set but is not a port: it must name the email provider fake's "
                    "port in plain decimal digits and nothing else (no host, no address, no sign, no blank); "
                    "refusing to boot")
EMAIL_WITHOUT_SMS = (f"worker: {EMAIL_PORT_VARIABLE} is set without {PORT_VARIABLE}: the dispatch organ runs on the "
                     "SMS seam, so an email wire alone would send nothing; refusing to boot")
EMAIL_WITHOUT_KEY = ("worker: wires — sms (the loopback provider fake), email (not started: "
                     f"{STOP_KEY_VARIABLE} is unset, so the API could not honour the opt-out link each email "
                     "carries)")
EMAIL_TOO_SLOW = ("worker: the email wire's total deadline plus the beat's send budget is not under "
                  "SEND_UNKNOWN_SECONDS, so another worker's sweep could call a live send unknown; refusing to boot")


def _port(value: str) -> int | None:
    if not (0 < len(value) <= 5 and value.isascii() and value.isdigit()):
        return None
    port = int(value)
    return port if 1 <= port <= 65535 else None


def assemble_wires(env) -> tuple[object | None, str]:
    """THE SMS HALF: `(sms adapter or None, the boot line that says so when no email port is set)`. Raises
    `SystemExit` naming `PORT_VARIABLE` when it is set to anything but a port, and when the budget's inequality
    would not hold. `assemble` is what the worker calls."""
    if PORT_VARIABLE not in env:
        return None, UNCONFIGURED
    port = _port(env[PORT_VARIABLE])
    if port is None:
        raise SystemExit(NOT_A_PORT)
    total = twilio_shape.SMS_TOTAL_SECONDS
    if not _budget.SEND_BUDGET_SECONDS + total < SEND_UNKNOWN_SECONDS:
        raise SystemExit(TOO_SLOW)
    sms = twilio_shape.TwilioShapedSms(port=port, account=FAKE_ACCOUNT, secret=FAKE_CREDENTIAL, sender=FAKE_SENDER,
                                       connect_seconds=twilio_shape.SMS_CONNECT_SECONDS, total_seconds=total)
    return sms, WIRED


def assemble(env) -> tuple[object | None, object | None, str]:
    """`(sms adapter or None, email adapter or None, the boot line that says which)`. The SMS half first
    (`assemble_wires`); then, when `EMAIL_PORT_VARIABLE` is set, the email wire. Raises `SystemExit` naming the
    variable when it is not a port, naming both when the SMS port is missing, and when the email wire's total
    would break the budget's inequality. With `send.STOP_KEY_VARIABLE` unset, no email wire, and a boot line that
    names it."""
    sms, line = assemble_wires(env)
    if EMAIL_PORT_VARIABLE not in env:
        return sms, None, line
    port = _port(env[EMAIL_PORT_VARIABLE])
    if port is None:
        raise SystemExit(EMAIL_NOT_A_PORT)
    if sms is None:
        raise SystemExit(EMAIL_WITHOUT_SMS)
    total = ses_shape.EMAIL_TOTAL_SECONDS
    if not _budget.SEND_BUDGET_SECONDS + total < SEND_UNKNOWN_SECONDS:
        raise SystemExit(EMAIL_TOO_SLOW)
    if not stop_key_is_shared(env):
        return sms, None, EMAIL_WITHOUT_KEY
    email = ses_shape.SesShapedEmail(port=port, account=FAKE_ACCOUNT, secret=FAKE_CREDENTIAL,
                                     sender=FAKE_EMAIL_SENDER, connect_seconds=ses_shape.EMAIL_CONNECT_SECONDS,
                                     total_seconds=total)
    return sms, email, BOTH_WIRED
