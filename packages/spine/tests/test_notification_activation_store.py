"""The 56 native cases are evidence made once by hand; this entry checks it still binds.

The founder's ruling 239 of 2026-10-11: the 56 native cases ran once, by hand,
on the maker's machine (local macOS CPython 3.14.3, one owned container per
case), and are recorded as an authority record. This entry sits in the normal
path of every gate and every CI shard. It starts no container, reads no
binding and no deadline record, and runs the same on Linux 3.12: it refuses
when the record, or any input the record pins, has drifted from the accepted
bytes, and it names what drifted. The cure for a refusal is a new by-hand run
and a new record; moving a pin alone is a checker change.
"""
import hashlib
import json
import unittest
from pathlib import Path

from .notification_activation_store_support import approved_selectors

ROOT = Path(__file__).resolve().parents[3]
RECORD = "exchange/AUTHORITY-2026-10-11-STORE-NATIVE56.md"
RECORD_PIN = [9331, "68086eb593f4b53dc5376552973df50f0447af788406e60e86433c6ba3586f32"]
#: The three inputs ruling 239 names. A record that stops pinning one is refused.
NAMED = ("db/migrations/0129_notification_activation_store.sql",
         "packages/spine/tests/notification_activation_store_support.py",
         "exchange/session-prepared-2026-09-25/source/act1-store-integration-2026-10-06/native/operate.py")


def _pin(body):
    return [len(body), hashlib.sha256(body).hexdigest()]


def _read(path):
    return path.read_bytes() if path.is_file() else b""


def native56_drift(root=ROOT, record=RECORD, record_pin=RECORD_PIN):
    """Every name that drifted from the accepted record, in order; [] when it binds."""
    body = _read(root / record)
    if _pin(body) != record_pin:
        return [record]
    bound = json.loads(body.split(b"```json\n", 1)[1].split(b"\n```", 1)[0])
    drift = [name for name in NAMED if name not in bound["pins"]]
    drift += [name for name, want in sorted(bound["pins"].items()) if _pin(_read(root / name)) != want]
    verdicts = bound["verdicts"]
    if (bound["overall"] != "all_56_pass" or sorted(verdicts) != sorted(approved_selectors())
            or any(value != "pass" for value in verdicts.values())):
        drift.append("verdicts")
    # ponytail: the record's eleven pins are what ruling 239's "pinned input"
    # names (the hand's reading; the founder's word on the wider reading is
    # pending, batch item 24). The other 158 rows of the controller's MANIFEST
    # (migrations 0001-0128 and 30 package files) are checked by the controller
    # at run time, not here: drift there keeps this entry green while a re-run
    # would refuse. Upgrade, if he takes the wider reading: also compare every
    # MANIFEST row, parsed with ast from the pinned controller, with the tree.
    return drift


class NotificationActivationStoreNormal(unittest.TestCase):
    def test_native56_evidence_binds(self):
        self.assertEqual(native56_drift(), [], "notification activation store: the native56 "
                         "authority record no longer binds; run the 56 by hand and record anew")
