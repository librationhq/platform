# THE FICTIONAL REGISTER, MACHINE-CHECKED.
#
# `pii-lint` — "no person-data in prompts, logs, or agent memory" — is
# one of six GATE_CHECKS placeholders that WARN and never pass, and
# wiring it is anchor-branch (Q-10, the founder's). So the gate cannot
# enforce this yet. That is a reason to build the check, not a reason to
# have none.
#
# THE FIRST VERSION GAVE A FALSE REASON FOR ITS OWN EXISTENCE, and a
# door caught it: it said the golden transcript was "the first file in
# this repo carrying anything shaped like a person's details". The
# golden transcript carries no address, no telephone number and no
# person name at all, and `contracts.py` had carried a fictional
# `j.okonkwo@example.edu` and `+1-555-0142` since before it existed.
# The true reason is the plainer one — 100 files carry the fictional
# register and nothing machine-checked any of them.
#
# WHAT THIS CAN AND CANNOT DO, and the first version of this paragraph
# got it wrong in the direction that flatters. It said "addresses and
# phone numbers are checked", which reads as a promise about POSTAL
# addresses; only EMAIL addresses are checked, and a door proved the
# telephone half was entirely VACUOUS — 78 emails matched across 60
# files and ZERO phone numbers, while the repo's own fictional
# `+1-555-0142` in `contracts.py` went unseen by the pattern.
#
# CHECKED: email addresses, and telephone numbers in the natural prose
# forms (trailing punctuation, dots, parens, long-distance `1-`, bare
# ten-digit runs, `+CC` international).
#
# NOT CHECKED, and no wording here should imply otherwise: **names** (no
# regex separates a fictional surname from a real one), **postal
# addresses**, anything split across lines, and anything base64- or
# JSON-escaped. Those stay a human review duty. A guard that pretended
# otherwise would be exactly the guard-that-guards-nothing this slice
# keeps finding — and claiming coverage in a header is the same lie as
# claiming it in a test name.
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
#: THE BOUNDARY THAT DISCRIMINATES IS HEX, NOT `.-`. The first version
#: excluded `[\d.-]` on both sides — which is to say it excluded the very
#: separators a telephone number is written with: `1-617-555-0142` and
#: any number ending a sentence were both invisible, and the author's own
#: planted string escaped only because it sat at end-of-string. Removing
#: the lookarounds outright then matched a nil UUID and two sha256
#: digests (measured: `000000-0000` in `db_util.py`, `8202920641` inside
#: `prompt_sha256`). Hex boundaries take the digests and the UUID while
#: keeping every prose form — a check has to be BOTH non-vacuous and
#: quiet enough to be believed when it fires.
_PHONE = re.compile(
    rb"(?<![0-9A-Fa-f])"
    rb"(?:\+\d{1,3}[ .-]?|1[ .-])?"            # +1, +44, long-distance 1-
    rb"(?:\(\d{3}\)[ .]?|\d{3}[ .-])\d{3}[ .-]\d{4}"
    rb"(?![0-9A-Fa-f])"
    rb"|(?<![0-9A-Fa-f])\d{10}(?![0-9A-Fa-f])"  # bare, as people paste them
    rb"|\+\d{1,3}(?:[ .-]\d{2,4}){2,4}")      # +44 20 7946 0958
_ALLOWED_PHONE = re.compile(rb"555[ .-]?01\d\d")

#: The first version scanned three trees and missed four — `web/`,
#: `exchange/`, `specs/`, `briefs/` and the root records, where the
#: architecture, the decisions and the foreign examiners' reports live.
_SCANNED = ("packages", "db", "evals", "web", "exchange", "specs", "briefs")
_SKIP_SUFFIX = (".pyc", ".sha256")
#: VENDORED CODE IS NOT OURS AND IS NOT SCANNED. `web/node_modules`
#: carries ~40 real maintainer addresses in upstream LICENSE and
#: package.json files. They are not person-data this system collected,
#: and a guard that went red on every `npm install` would be weakened by
#: whoever met it next — which is how a guard dies.
_VENDOR = frozenset({"node_modules", ".next", "dist", "build", ".venv",
                     "__pycache__", ".git"})

#: ONE NAMED EXCEPTION, not a widened rule. A foreign examiner (Codex
#: GPT-5.6 Sol, EXAM 2, sealed 2026-07-28 under `MANIFEST.sha256`) used
#: `route-agent-7@example.app` for a software agent in a report stamped
#: fictional-data-only. `example.app` is registrable, so it does not
#: join `_ALLOWED_DOMAINS` — and the report is ANOTHER OFFICE'S SEALED
#: RECORD, which this hand may not edit to make its own test green.
#: Pinned as one address in one file so the sealed lane keeps being
#: scanned: a REAL leak there still fires, loudly, and routes to the
#: founder rather than to a cure.
_SEALED_FOREIGN = {("exchange/sealed-lane/EXAM2_HORIZON.md",
                    b"route-agent-7@example.app")}


def _files():
    for top in _SCANNED:
        for path in (ROOT / top).rglob("*"):
            if (path.is_file() and not path.name.endswith(_SKIP_SUFFIX)
                    and not _VENDOR & set(path.parts)
                    and path.name != pathlib.Path(__file__).name):
                yield path
    yield from sorted(ROOT.glob("*.md"))


def _registered_email(hit: bytes) -> bool:
    """THE predicate, so the planted-violation witness tests the real
    rule rather than a second copy that agrees today. A BARE SUFFIX TEST
    let `dean@notexample.edu` and `dean@subexample.com` through — the
    domain must BE an allowed one or a subdomain of it."""
    domain = hit.lower().rsplit(b"@", 1)[-1]
    return any(domain == d or domain.endswith(b"." + d)
               for d in _ALLOWED_DOMAINS)


class FictionalRegisterTest(unittest.TestCase):
    def test_every_email_address_is_in_the_fictional_register(self):
        bad = []
        for path in _files():
            rel = path.relative_to(ROOT).as_posix()
            for hit in _EMAIL.findall(path.read_bytes()):
                if _registered_email(hit) or (rel, hit) in _SEALED_FOREIGN:
                    continue
                bad.append(f"{rel}: {hit.decode()}")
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

    def test_the_TELEPHONE_pattern_is_not_vacuous(self):
        """A door measured ZERO phone matches across 60 files while the
        repo carried a fictional `+1-555-0142` the pattern could not
        see. A check that never fires on real content is not a check,
        and asserting a clean tree stays clean proves nothing."""
        seen = sum(len(_PHONE.findall(p.read_bytes())) for p in _files())
        self.assertGreater(seen, 0,
                           "the telephone pattern matches NOTHING in this "
                           "repo — it is vacuous, not clean")
        for form in (b"617-555-0142.", b"1-617-555-0142", b"617.555.0142",
                     b"(617) 555-0142", b"(617)555-0142", b"6175550142",
                     b"+1-555-0142", b"+44 20 7946 0958"):
            with self.subTest(form=form.decode()):
                self.assertTrue(_PHONE.findall(form),
                                "a natural prose form of a telephone "
                                "number is invisible to the pattern")

    def test_the_TELEPHONE_pattern_does_not_cry_wolf(self):
        """The other edge of the same blade. A pattern loose enough to
        see every prose form matched a nil UUID and two sha256 digests
        — and a check that fires on every hash gets weakened by whoever
        meets it next, which is how a guard dies."""
        for quiet in (b"00000000-0000-4000-8000-000000000001",
                      b"245e655f6e8202920641c8a69673bb5b9477ef779f1b94ac",
                      b"b70a55060fa63f6e8075175727b415ed23923a",
                      b"version 1.20.0400", b"2026-08-02T07:45:00Z"):
            with self.subTest(quiet=quiet.decode()):
                self.assertFalse(_PHONE.findall(quiet),
                                 "a digest, a UUID or a timestamp read as "
                                 "a telephone number")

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
        # A `> 20` floor let half the tree vanish while this witness
        # stayed green. 100 files today across seven trees plus the root
        # records; the floor now sits where a dropped tree is felt.
        self.assertGreater(len(scanned), 90)
        for tree in ("packages/", "db/", "evals/", "web/", "exchange/",
                     "specs/", "briefs/"):
            with self.subTest(tree=tree):
                self.assertTrue(any(f.startswith(tree) for f in scanned),
                                f"{tree} is not being scanned")
        self.assertIn("ARCHITECTURE.md", scanned)

    def test_a_PLANTED_violation_is_caught(self):
        """And that it would actually fire. Asserting a clean tree is
        clean proves nothing about a dirty one."""
        planted = b"contact j.smith@realuniversity.edu or 415-555-2671"
        self.assertTrue([h for h in _EMAIL.findall(planted)
                         if not _registered_email(h)])
        # The suffix bug the door found, pinned so it cannot return.
        self.assertFalse(_registered_email(b"dean@notexample.edu"))
        self.assertFalse(_registered_email(b"dean@subexample.com"))
        self.assertTrue(_registered_email(b"dean@mail.example.edu"))
        self.assertTrue(
            [h for h in _PHONE.findall(planted) if not _ALLOWED_PHONE.search(h)])


if __name__ == "__main__":
    unittest.main()
