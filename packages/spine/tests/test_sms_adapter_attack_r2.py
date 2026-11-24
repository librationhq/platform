"""Attack round two on #847 (#502 slice 1): the linearity witness on a busy runner, and the adapter's own area-code
gate.

Each test here is a finding: it fails on the candidate (BLOCKING) or is marked as an expected failure naming what it
waits for (OPEN). The provider is the candidate's own fake, in its own process. Every number is built at run time
from a three-digit area code and the fictional `555 0142`, so this file holds no telephone number.

Round two's linearity test (`TheLinearityWitnessHoldsOnABusyRunner`) was removed at the reviewer's word in round
three: it had become vacuous, and the guard
`test_sms_adapter_attack_r3.TheTimingWitnessReadsNoWallClock` replaces it.

No database. Fictional data only.
"""
import unittest

from packages.spine.notify.provider import SendRefused
from packages.spine.tests.test_sms_adapter import NOT_DIALABLE, _Case

#: Non-geographic service area codes of the North American plan (general knowledge, not verified against the
#: numbering authority): none is a place, so none is covered by the reasoning that makes `555 0100` to `0199`
#: fictional in a geographic area code, exactly as the gate's own docstring says of the toll-free codes it refuses.
NON_GEOGRAPHIC = {
    "456": "inbound international carrier services",
    "500": "personal communications services",
    "521": "personal communications services",
    "533": "personal communications services",
    "600": "Canadian non-geographic services",
    "622": "Canadian non-geographic services",
    "700": "interexchange carrier services",
    "710": "United States government",
    "900": "premium-rate services",
}


def _number(area: str) -> str:
    return "+1" + area + "555" + "0142"


class TheAreaCodeGateKeepsItsOwnRule(_Case):
    def test_a_NON_GEOGRAPHIC_service_area_code_is_refused_before_a_byte_as_toll_free_is(self):
        """

        FINDING A2-NONGEO-AREA (OPEN: waits for a real provider, #550; nothing is wired). `_dialable_area`
        (`packages/spine/notify/twilio_shape.py:108`) refuses the toll-free codes because it is not established that the
        fictional hundred of the 555 exchange is reserved for fiction under them as under geographic codes, and says that
        admitting a code that is not dialable-and-fictional "would be the adapter's wall failing". The same is not
        established for the other non-geographic codes, and the gate admits every one of them, 900 (premium rate)
        included. The candidate's fake accepts them too, so the adapter returns an id for each."""
        fake = self.fake()
        admitted = []
        for area, kind in NON_GEOGRAPHIC.items():
            ref, exc, _ = self.send(self.adapter(fake.port), endpoint=_number(area))
            if not (type(exc) is SendRefused and str(exc) == NOT_DIALABLE):
                admitted.append(f"{area} ({kind}): {'an id' if exc is None else type(exc).__name__}")
        self.assertEqual(admitted, [], "non-geographic area codes the gate let through to the provider")
        self.assertEqual((fake.rows(), fake.connections()), ([], 0))


if __name__ == "__main__":
    unittest.main()
