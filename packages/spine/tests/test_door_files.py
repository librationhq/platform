"""The CLAUDE.md / AGENTS.md mirror, enforced by the gate instead of by memory.

The two door files are ONE canonical body plus exactly one marked harness
block each (the founder's ruling 4 of 2026-09-05). The pair says of itself:
*"A landing that changes one file and not the other does not go green."*

**Before this module, nothing ran that check.** `tools/session.py verify`
held the mirror check and neither oracle ever called it — driven 2026-09-05:

    grep -c 'session.py' scripts/land.sh evals/run_evals.py   ->  0  0

A landing that edited one half and not the other went green. That is a
document asserting that an instrument stands behind it when no instrument
does, which is the exact shape this campaign exists to refuse. The cure is
this file rather than a softer sentence.

**WHY IT IS RUN.** `evals/statespec_shards.py` sweeps `packages/spine/tests/`
with the glob `test*.py` — its own words: *"`test*.py`, NOT `test_*.py`. That
is `unittest discover`'s OWN default pattern"* — and that runner is the
`spine-statespec` row of `evals/run_evals.py` — the oracle `scripts/land.sh`
runs as the local gate, and the one each of the six `ai-code-gates.yml` shard
jobs runs, one shard of the module partition per job. So this module runs once
per local gate and once per CI run, never zero times. Nothing had to be wired.

**WHAT IT MAY NOT DO.** Standard library only, no database, no network, no
`gh`, well under a second — this module runs inside a shard that is otherwise
building Postgres containers, and a check that is expensive gets skipped.

**WHY `check_mirror` IS IMPORTED BY PATH FROM `tools/mirror_check.py` AND NOT
FROM `tools/session.py`.** `session.py` folds the same check in, and is the
larger, faster-moving instrument. A mirror check that can only run when the
whole session tool imports cleanly is a check with a second way to go quiet.
The pure function is imported directly from the module that owns it.

**ITS CEILING, NAMED.** This asserts that the two bodies AGREE, never that
either says anything true. A landing that makes the same wrong edit to both
halves is green here and should be.
"""

from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

#: The repository root, from THIS FILE, never from the working directory: the
#: gate runs from the repo root and a shard does not, and a check that reads
#: `./CLAUDE.md` would silently read the wrong pair — or none — depending on
#: who started it. `<repo>/packages/spine/tests/test_door_files.py` -> 3 up.
REPO = Path(__file__).resolve().parents[3]
MIRROR_CHECK = REPO / "tools" / "mirror_check.py"

#: Printed in every failure message. When the layout moves, the wrong answer
#: is a path a reader can see is wrong, rather than a mystery.
_WHERE = f"(repository root resolved from {__file__} as {REPO})"

_MODULE = None


def _mirror_check_module():
    """`tools/mirror_check.py`, loaded by path, once. Loud if it is absent."""
    global _MODULE
    if _MODULE is None:
        if not MIRROR_CHECK.is_file():
            raise AssertionError(
                f"the mirror instrument is missing: {MIRROR_CHECK} does not "
                f"exist {_WHERE}.\n"
                f"CLAUDE.md and AGENTS.md claim an instrument enforces their "
                f"mirror. Restore tools/mirror_check.py, or the claim is "
                f"false and the sentence in both files must come out.")
        spec = importlib.util.spec_from_file_location(
            "_door_files_mirror_check", MIRROR_CHECK)
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        _MODULE = module
    return _MODULE


class DoorFileMirror(unittest.TestCase):
    """The repository's OWN CLAUDE.md and AGENTS.md."""

    def test_both_door_files_exist(self):
        for name in ("CLAUDE.md", "AGENTS.md"):
            path = REPO / name
            self.assertTrue(
                path.is_file(),
                f"{name} is missing from the repository root: {path} {_WHERE}.\n"
                f"The two are one mirrored pair under the founder's ruling 4 "
                f"of 2026-09-05; one of them alone is not the law, it is half "
                f"of it. Restore the file or land the removal of both.")

    def test_the_pair_is_mirrored(self):
        """The whole point. Read the two files; require them to agree."""
        failures = _mirror_check_module().verify_mirror(REPO)
        if failures:
            # `fail`, not `assertEqual`: a tired human should read the cure,
            # not a list diff printed above it.
            self.fail(
                "THE MIRRORED PAIR HAS DRIFTED " + _WHERE + ".\n\n"
                + "\n".join(f"  - {f}" for f in failures)
                + "\n\nWhat to do: CLAUDE.md and AGENTS.md are one shared "
                  "body plus ONE `## HARNESS BLOCK: <LABEL> ONLY` ... "
                  "`## END HARNESS BLOCK` fence each. An edit to one is made "
                  "to the other in the same change, UNLESS it is genuinely "
                  "specific to one harness — and then it belongs INSIDE that "
                  "file's harness block, where this check does not compare "
                  "it.\n"
                  "Re-check with:  python3 tools/mirror_check.py  (its own "
                  "tests)  and  python3 tools/session.py verify.\n"
                  "Founder's ruling 4 of 2026-09-05. Do not silence this by "
                  "widening the fence.")


class MirrorCheckGoesRed(unittest.TestCase):
    """A check that cannot fail is not a check.

    Every case below is built from STRINGS or in a temporary directory. This
    class never writes to the repository, and never edits the pair it guards.
    """

    #: A minimal well-formed pair, used as the thing to break.
    HEAD = "# THE DOOR\n\nMirrored pair.\n"
    TAIL = "\n## THE LAWS\n\n1. The vault is READABLE in full.\n"

    def _doc(self, label, body="details.", head=None, tail=None,
             end="## END HARNESS BLOCK"):
        head = self.HEAD if head is None else head
        tail = self.TAIL if tail is None else tail
        return (f"{head}\n## HARNESS BLOCK: {label} ONLY\n"
                f"*If you are not {label}, ignore this block: it is not "
                f"addressed to you.*\n{body}\n{end}\n{tail}")

    def setUp(self):
        self.check_mirror = _mirror_check_module().check_mirror
        self.good_c = self._doc("CLAUDE CODE", "Claude Code reads this half.")
        self.good_a = self._doc("CODEX", "Codex reads this half.")

    def _red(self, claude, agents, needle):
        failures = self.check_mirror(claude, agents)
        self.assertTrue(
            failures,
            f"expected the mirror check to REFUSE and mention {needle!r}; it "
            f"returned a clean pass. The falsification witness for this "
            f"module has itself gone blind — the mirror is no longer being "
            f"enforced, whatever the other tests print.")
        joined = "\n".join(failures)
        self.assertIn(needle, joined,
                      f"expected {needle!r} in the refusal:\n{joined}")

    def test_a_clean_pair_passes(self):
        """The control. Without it, every case below is red for free."""
        self.assertEqual(self.check_mirror(self.good_c, self.good_a), [])

    def test_one_byte_outside_the_block_goes_red(self):
        self._red(self.good_c,
                  self.good_a.replace("READABLE", "READABLe"),
                  "the shared body differs on 1 line(s)")

    def test_a_line_added_to_only_one_half_goes_red(self):
        self._red(self.good_c, self.good_a + "an unmirrored afterthought\n",
                  "the shared body differs")

    def test_a_missing_fence_goes_red(self):
        self._red(self.good_c, self._doc("CODEX", end="## END OF HARNESS BLOCK"),
                  "expected exactly one line '## END HARNESS BLOCK'")

    def test_a_duplicated_fence_goes_red(self):
        self._red(self.good_c + "\n## HARNESS BLOCK: EXTRA ONLY\n",
                  self.good_a, "found 2")

    def test_two_files_with_the_same_harness_label_go_red(self):
        """Both halves claiming one harness means one harness reads neither."""
        self._red(self._doc("CODEX"), self.good_a,
                  "declare the same harness block label")

    def test_a_missing_file_goes_red_rather_than_crashing(self):
        with tempfile.TemporaryDirectory() as empty:
            failures = _mirror_check_module().verify_mirror(empty)
        self.assertTrue(any("not found" in f for f in failures),
                        f"an absent pair must REFUSE, not pass: {failures}")


if __name__ == "__main__":
    unittest.main()
