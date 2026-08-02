# THE FICTIONAL REGISTER, MACHINE-CHECKED.
#
# `pii-lint` — "no person-data in prompts, logs, or agent memory" — is
# one of six GATE_CHECKS placeholders that WARN and never pass, and
# wiring it is anchor-branch (Q-10, the founder's). So the gate cannot
# enforce this yet. That is a reason to build the check, not a reason to
# have none: the golden transcript is the first file in this repo that
# carries anything shaped like a person's details, and until now nothing
# machine-checked it at all.
#
# WHAT THIS CAN AND CANNOT DO, said plainly. Addresses and phone numbers
# are mechanically checkable and are checked. **NAMES ARE NOT** — no
# regex separates a fictional "Okonkwo" from a real one, and pretending
# otherwise would be exactly the guard-that-guards-nothing this slice
# keeps finding. Names stay a human review duty, and this file says so
# rather than implying coverage it does not have.
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

ROOT = pathlib.Path(__file__).resolve().parents[3]

#: The register the repo has used since G-12: `@example.edu` for people,
#: `555-01xx` for telephones — both reserved by standard for fiction.
_EMAIL = re.compile(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
_ALLOWED_DOMAINS = (b"example.edu", b"example.com", b"example.org",
                    b"example.net")
#: NANP-shaped, deliberately loose: it is better to flag a version
#: string that looks like a phone number than to miss a phone number
#: that looks like a version string.
_PHONE = re.compile(rb"(?<![\d.-])(?:\+1[ -]?)?\(?\d{3}\)?[ -]\d{3}[ -]\d{4}"
                    rb"(?![\d.-])")
_ALLOWED_PHONE = re.compile(rb"555[ -]01\d\d")

_SCANNED = ("packages", "db", "evals")
_SKIP_SUFFIX = (".pyc", ".sha256")


def _files():
    for top in _SCANNED:
        for path in (ROOT / top).rglob("*"):
            if (path.is_file() and not path.name.endswith(_SKIP_SUFFIX)
                    and "__pycache__" not in path.parts
                    and path.name != pathlib.Path(__file__).name):
                yield path


class FictionalRegisterTest(unittest.TestCase):
    def test_every_email_address_is_in_the_fictional_register(self):
        bad = []
        for path in _files():
            for hit in _EMAIL.findall(path.read_bytes()):
                if not any(hit.lower().endswith(d) for d in _ALLOWED_DOMAINS):
                    bad.append(f"{path.relative_to(ROOT)}: {hit.decode()}")
        self.assertEqual(bad, [],
                         "an address outside the fictional register — the "
                         "repo is T0 and NO real person-data may appear in "
                         "it, in a fixture least of all")

    def test_every_telephone_number_is_in_the_fictional_register(self):
        bad = []
        for path in _files():
            for hit in _PHONE.findall(path.read_bytes()):
                if not _ALLOWED_PHONE.search(hit):
                    bad.append(f"{path.relative_to(ROOT)}: {hit.decode()}")
        self.assertEqual(bad, [],
                         "a telephone number outside 555-01xx, which is the "
                         "range reserved for fiction")

    def test_the_scan_REACHES_the_golden_fixture(self):
        """The witness that this witness is not inert.

        Three times in this slice a test passed because it could not
        reach the condition it named. A register check that silently
        scanned nothing would be the fourth — and the golden transcript
        is the exact file the docket says nothing machine-checks.
        """
        scanned = {p.relative_to(ROOT).as_posix() for p in _files()}
        self.assertIn("packages/spine/tests/golden/aspen_elevator.json",
                      scanned)
        self.assertGreater(len(scanned), 20)

    def test_a_PLANTED_violation_is_caught(self):
        """And that it would actually fire. Asserting a clean tree is
        clean proves nothing about a dirty one."""
        planted = b"contact j.smith@realuniversity.edu or 415-555-2671"
        self.assertTrue(
            [h for h in _EMAIL.findall(planted)
             if not any(h.lower().endswith(d) for d in _ALLOWED_DOMAINS)])
        self.assertTrue(
            [h for h in _PHONE.findall(planted) if not _ALLOWED_PHONE.search(h)])


if __name__ == "__main__":
    unittest.main()
