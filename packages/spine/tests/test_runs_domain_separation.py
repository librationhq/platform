"""THE PIN ON `prompt_hash`'S RESIDUAL — the collision is REAL, and named.

`understand/runs.py`'s `_PAIR_TAG` comment claimed two things. The first is a
proof: length-framing is injective, so no two different `(system, user)`
pairs can produce the same bytes. **The second was false** — *"a pair can
never collide with a bare-string prompt that happens to look like a
framing"* — because the tag is applied on the PAIR path only, and the bare
path is `sha256(prompt.encode())` with no separator at all.

A false proof in a comment is worse than a named residual, because the next
reader builds on it. This module exists so the residual cannot go quiet
again: it PINS the collision as a fact, with its digest, so that

  * a reader who doubts the comment can run this and see it;
  * anyone who later CLOSES the residual (by domain-separating the bare
    path) trips this test rather than sliding a hash change past the
    append-only chain — `spine.ai_runs` forbids repair, so what a prompt
    hashed to on a live campus is not a detail an arc gets to change
    quietly. The RED is the point: it routes the change to the founder.

No database, no container — three pure digests.
"""
import hashlib
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.understand.runs import Prompt, prompt_hash  # noqa: E402

#: The bare string whose UTF-8 bytes ARE `Prompt("A", "BC")`'s whole
#: preimage: the tag, then each half length-framed.
FORGED = "libration/prompt/system+user/v1\n1:A2:BC"
COLLISION = "cf23b858ce0c33ff160ee40f9da48fc1112df43046f95f792874cda4816e25a0"


class DomainSeparation(unittest.TestCase):
    def test_the_bare_path_can_collide_with_a_pair(self):
        """THE RESIDUAL, PINNED AS A FACT RATHER THAN AS PROSE.

        If this ever goes RED, the bare path has been domain-separated and
        every `prompt_hash` a live campus already sealed now answers to a
        different digest. That is a founder decision (the cost was measured
        on a clone at `bc8f690` — 49 tests OK, nothing in THIS repo breaks —
        but a production `ai_runs` row is not something a clone can see).
        Take it to him; do not delete this test to make the bar green.
        """
        self.assertEqual(prompt_hash(FORGED), prompt_hash(Prompt("A", "BC")))
        self.assertEqual(prompt_hash(FORGED).hex(), COLLISION)

    def test_the_clause_that_is_actually_a_proof_holds(self):
        """Within the PAIR path the separation is total: length-framing is
        injective, so moving one byte across the injection boundary always
        moves the digest. This is the clause the comment keeps."""
        self.assertNotEqual(prompt_hash(Prompt("A", "BC")),
                            prompt_hash(Prompt("AB", "C")))
        self.assertNotEqual(prompt_hash(Prompt("", "ABC")),
                            prompt_hash(Prompt("ABC", "")))

    def test_the_bare_path_is_still_the_untagged_digest(self):
        """The append-only promise `prompt_hash`'s docstring makes: *"a bare
        `str` hashes exactly as it always did — byte for byte"*. Pinned, so
        the promise is checkable rather than asserted."""
        self.assertEqual(prompt_hash("classify this report"),
                         hashlib.sha256(b"classify this report").digest())


if __name__ == "__main__":
    unittest.main()
