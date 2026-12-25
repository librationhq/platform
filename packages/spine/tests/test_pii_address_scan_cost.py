"""THE ADDRESS SCAN COSTS THE LENGTH OF THE TEXT, AND FINDS WHAT `EMAIL` FINDS.

Every prompt that carries a member's words passes `non_fictional_pii` before
the model is asked, on the worker that also sends urgent notices. `EMAIL`
starts again at every letter of a long run, so a report of 20,000 characters
that is one run and an `@` cost it about half a second a look, and the next
person's notice waited behind that.

Two ways to fail, one test each: the cost grows with the square of the length
again; or the faster scan misses an address that `EMAIL` finds (person-data
reaches the model) or reports one that it does not (a clean report is held).

No literal address outside the register stands here: the file is scanned too.
"""
from __future__ import annotations

import itertools
import pathlib
import sys
import time
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine import pii  # noqa: E402

#: The longest report a door takes, and an eighth of it.
_LONG, _SHORT = 20_000, 2_500

#: Text without one whole address in it, for every way a run can end.
_NO_ADDRESS = {
    "a run, then @": lambda n: "a" * (n - 1) + "@",
    "a run, then a full-width @": lambda n: "a" * (n - 1) + "\uff20",
    "an @, then a run": lambda n: "@ " + "a" * (n - 2),
    "a host without a dot": lambda n: "a@" + "a" * (n - 2),
    "a host that never ends in two letters": lambda n: "a@" + "a." * (n // 2 - 1),
    "nothing but @ and letters": lambda n: "a@" * (n // 2),
}


def _least_cpu(texts: tuple[str, ...], rounds: int = 5) -> list[float]:
    """The least CPU time of each text, taken in turn, so that a busy machine
    slows both sizes alike."""
    least = [float("inf")] * len(texts)
    for _ in range(rounds):
        for i, text in enumerate(texts):
            t0 = time.thread_time()
            pii.non_fictional_pii(text)
            least[i] = min(least[i], time.thread_time() - t0)
    return least


class AddressScanCostTest(unittest.TestCase):
    def test_eight_times_the_text_costs_about_eight_times_as_much(self):
        for label, make in _NO_ADDRESS.items():
            with self.subTest(label):
                self.assertEqual(pii.non_fictional_pii(make(_LONG)), [])
                short, long = _least_cpu((make(_SHORT), make(_LONG)))
                self.assertLess(
                    long / short, 24.0,
                    f"{label}: {short * 1e3:.2f} ms at {_SHORT} characters, {long * 1e3:.2f} ms at {_LONG}; "
                    "in step with the length is 8 times, with its square 64")

    def test_it_finds_exactly_what_EMAIL_finds(self):
        """Every text of up to five pieces, one piece for each kind of byte
        the pattern tells apart, and two whole hosts: one of the register and
        one outside it. Among them are a second address that begins in the
        middle of a run, and one that has no letter left to begin with."""
        outside = "".join(("@", "a", ".", "aa"))
        pieces = ("a", "1", "%", ".", "@", " ", "@example.edu", outside)
        dirty = 0
        for length in range(1, 6):
            for parts in itertools.product(pieces, repeat=length):
                text = "".join(parts)
                expected = any(not pii.registered_email(hit)
                               for hit in pii.EMAIL.findall(text.encode()))
                self.assertEqual("email" in pii.non_fictional_pii(text), expected, text)
                dirty += expected
        self.assertGreater(dirty, 1_000)


if __name__ == "__main__":
    unittest.main()
