"""Every capability claim in a harness adapter carries a source, or admits it has none.

`session/harness/*.md` tells a mind arriving in one particular tool what that
tool loaded before it got here, what it cannot do, and what this campaign uses
instead. Section 3 is the one that makes **claims about a vendor's software**,
and six of the twelve defects an independent verifier found in that package on
2026-09-05 were claims of exactly that kind with nothing behind them — including
one, *"Zero `cron` strings in the binary"*, whose number had been measured on the
wrong file entirely.

**WHAT IT ASSERTS.** Every claim in every adapter's section 3 carries at least
one of five things, and nothing else counts:

  1. a verbatim quotation from the tool's own documentation   -- `*"..."*`
  2. a command run on a machine, named in the text            -- `command -v`,
     `--help`, `features list`, `ls -la`, `strings`, "on this machine",
     "observed"
  3. an external reference                                    -- an issue number
     (`owner/repo#1234`), a URL, or a docs host
  4. an admitted gap                                          -- COULD NOT
     VERIFY, UNVERIFIED, "none documented", "absent from the documentation",
     "assume absent", "no first-party"
  5. an absence that is true by construction                  -- "definitional",
     for a bare shell, which has no sub-agent because there is no agent in it

**WHY THIS FILE AND NOT A SCRIPT IN `build/`.** The first version of this check
lived outside the repository, where nothing would ever have run it. A guard that
is not wired to an oracle is the same shape as a protection rule naming a path
that does not exist -- `session/harness/generic.md` trap 4, which this package
wrote about itself. `evals/statespec_shards.py` sweeps `packages/spine/tests/`
with `test*.py`, and that runner is the `spine-statespec` row of
`evals/run_evals.py` -- what `scripts/land.sh` runs as the local gate AND what
each of the six `ai-code-gates.yml` shard jobs runs. Landing the file wires it.

**WHY IT IS NOT A GLOB.** `EXPECTED_ADAPTERS` is written out. The first version
of this check globbed, split bullets on the literal `- **`, and let a section-3
preamble excuse every bullet beneath it. Three consequences, all measured:

  * strip the `**` from an adapter and the split found no bullets, so the loop
    ran zero times, so the run was green -- **a check that finds nothing to
    check reported success**;
  * delete section 3 from an adapter and it was skipped in silence;
  * 4 of the 8 adapters (22 of 39 rows) were excused wholesale by a regex
    matching their preamble, so nothing in them was ever read.

The last one is the worst and it was self-inflicted: the preamble blanket was
added *because* those four files failed, which is loosening a rule to make it
pass. There is no blanket here. Every unit carries its own marker.

A second door then attacked the repaired version. It could not break what the
check was built for -- it read all 38 rows individually and stripped the source
from each, and 38 of 38 went red -- but it found three shapes the parser did
not recognise as rows: an **indented** bullet, prose **after** the last bullet,
and the **preamble** between the heading and the first bullet. Driven on this
file's own fixture, the old splitter made 4 units out of 7 units' worth of
text, and the two it lost were not merely skipped -- they were absorbed into
the neighbouring row, **donating their sources to it**. That is how
`claude-code.md`'s auto-memory row passed on evidence belonging to the
paragraph below it.

All three holes, and the donation, are the same defect in three costumes: the
parser's population was smaller than a reader's idea of the claims. Matching
more shapes would only shrink the gap. So the parser stopped looking for units
and started **partitioning** the section -- see `claims()` -- and
`test_the_population_is_the_whole_section` proves by line count, per file, that
nothing falls outside. `--show` prints the population so a reader can see it
rather than trust it.

**AND WHY IT FLATTENS WHITESPACE FIRST.** These files are hard-wrapped at ~86
columns, so `COULD NOT VERIFY` is frequently `COULD NOT\\n  VERIFY` on disk. A
line-oriented match misses every marker that wrapped, and did: one row in
`windsurf.md` read as unsourced for that reason alone.

**WHAT IT MAY NOT DO.** Standard library only, no database, no network, no `gh`,
well under a second -- this runs inside a shard that is otherwise building
Postgres containers, and a check that is expensive gets skipped.

**ITS CEILING, NAMED.** This asserts that a source is PRESENT beside a claim.
It cannot tell whether a quotation is real, whether a command was ever run, or
whether the source is *relevant to the claim it sits beside* -- the `cron`
defect above would pass this check, because a number and a binary were both
named. Nor can it tell a claim from an instruction: a unit that asserts nothing
still has to carry a marker, which is why two paragraphs in `generic.md` now
say UNVERIFIED where a reader might have thought no source was owed. That is
the price of a partition and it is the right way round -- noise a human can
dismiss, rather than silence a human cannot see.

It is a floor: it catches text that cites nothing at all, and it catches a
parser that has stopped reading. It is not a proof that anything here is true.
"""

from __future__ import annotations

import re
import unittest
from pathlib import Path

#: The repository root, from THIS FILE, never from the working directory: the
#: gate runs from the repo root and a shard does not.
#: `<repo>/packages/spine/tests/test_adapter_sources.py` -> 3 up.
REPO = Path(__file__).resolve().parents[3]
HARNESS = REPO / "session" / "harness"

#: Printed in every failure message, so a wrong answer is a path a reader can
#: see is wrong rather than a mystery.
_WHERE = f"(repository root resolved from {__file__} as {REPO})"

#: The adapters, BY NAME. A directory listing that comes back empty passes a
#: glob and fails this.
EXPECTED_ADAPTERS = (
    "aider.md", "bare-terminal.md", "claude-code.md", "codex.md",
    "copilot.md", "cursor.md", "generic.md", "windsurf.md",
)

#: Files in that directory that are NOT adapters and make no capability claim.
#: Exempt BY NAME WITH A REASON, never by a pattern: adding one is a visible
#: diff a door can argue with.
EXEMPT = {
    "devin.md": "a pointer to windsurf.md under the tool's current name; it "
                "carries the rebrand evidence and no capability claim",
}

#: A section-3 row must carry at least one of these. The label is printed on
#: failure so the cure is legible without reading this file.
SOURCE_FORMS = (
    ("a verbatim quotation", re.compile(r'\*"')),
    ("a command named in the text",
     re.compile(r"command -v|--help|features list|\bls -l?a\b|\bstrings\b"
                r"|on this machine|\bobserved\b|`grep ")),
    ("an external reference",
     re.compile(r"[\w.-]+/[\w.-]+#\d+|https?://|docs\.[\w.]+")),
    ("an admitted gap",
     re.compile(r"COULD NOT VERIFY|UNVERIFIED|unverified|none documented"
                r"|documents no|absent from the documentation|not documented"
                r"|no first-party|assume absent|not researched")),
    ("an absence true by construction", re.compile(r"definitional")),
)

#: Fewest claims a real section 3 has. Measured 2026-09-05 over the eight
#: adapters: 5, 5, 5, 6, 6, 7, 7, 8. A file that suddenly yields fewer has had
#: its markup changed under the parser -- strip the list markers and a whole
#: section collapses into one paragraph, which the accounting below cannot see
#: because the lines all still land somewhere. Raise it when the files justify
#: it; never lower it to go green.
MIN_CLAIMS_PER_ADAPTER = 4


def section_three(text: str) -> str | None:
    """Section 3 of an adapter, or None when it has none.

    Bounded by the section 4 heading. The five-section shape is a constraint on
    these files, so an unbounded section 3 is itself a defect and is reported
    as a missing one rather than silently swallowing the rest of the file.
    """
    match = re.search(r"^## 3\..*?(?=^## 4\.)", text, re.S | re.M)
    return match.group(0) if match else None


def claims(section: str) -> list[str]:
    """EVERY unit of a section 3. A partition, not an extraction.

    The population is the whole section body, and this is the one design
    decision in the file. An earlier version looked for rows shaped `- **`,
    then `- `, and each time the rows it did not recognise were text a reader
    counts as a claim and the check never read: an indented sub-bullet, prose
    after the last bullet, and the preamble between the heading and the first
    bullet. Worse than invisible -- a trailing paragraph attached to the last
    bullet and DONATED its sources to it, so `claude-code.md`'s auto-memory
    row passed on evidence that belonged to a different paragraph.

    So: no unit is looked for. The body is cut at every list marker (at any
    indentation) and at every blank line, and whatever falls between the cuts
    is a unit that must carry its own source. `test_the_population_is_the_
    whole_section` proves by line count that nothing falls outside.
    """
    body = section.split("\n", 1)[1] if "\n" in section else ""
    units: list[str] = []
    current: list[str] = []

    def flush():
        if any(line.strip() for line in current):
            units.append("\n".join(current))
        current.clear()

    for line in body.split("\n"):
        if re.match(r"^\s*- ", line) or not line.strip():
            flush()
        if line.strip():
            current.append(line)
    flush()
    return units


def _flat(text: str) -> str:
    """One line, single-spaced. These files are hard-wrapped; markers wrap."""
    return re.sub(r"\s+", " ", text)


def accounting(section: str) -> tuple[int, int]:
    """(non-blank lines in the section body, non-blank lines inside the units).

    The two must be equal. This is the whole guarantee the partition buys and
    it is arithmetic, not argument: if any text falls outside every unit the
    second number is smaller, and the check is reading less than a reader
    thinks it is. That gap is the defect that cost this campaign the most --
    a check whose population is quietly smaller than the one it is believed
    to cover -- and this is the assertion that makes it impossible here.
    """
    body = section.split("\n", 1)[1] if "\n" in section else ""
    in_section = sum(1 for line in body.split("\n") if line.strip())
    in_units = sum(1 for unit in claims(section)
                   for line in unit.split("\n") if line.strip())
    return in_section, in_units


def forms_in(unit: str) -> list[str]:
    """Which source forms a unit carries, by name. Empty means none."""
    return [label for label, pattern in SOURCE_FORMS if pattern.search(_flat(unit))]


def unsourced(section: str) -> list[str]:
    """The units of one section 3 that carry no source form. Empty is good."""
    return [u for u in claims(section) if not forms_in(u)]


def audit(read) -> list[str]:
    """Every complaint about the adapter set. `read(name) -> str | None`.

    Returns a list of human-readable failures; empty means clean. Taking a
    reader rather than a directory is what lets the witness class below drive
    this over strings, so the failure paths are exercised on every run instead
    of being asserted to exist.
    """
    problems: list[str] = []
    for name in EXPECTED_ADAPTERS:
        text = read(name)
        if text is None:
            problems.append(f"{name}: missing from the adapter directory")
            continue
        section = section_three(text)
        if section is None:
            problems.append(
                f"{name}: has no section 3 bounded by a section 4 heading. "
                f"An adapter without it makes no stated limitations, and this "
                f"check has nothing to read. If the file is genuinely not an "
                f"adapter, name it in EXEMPT with a reason.")
            continue
        found = claims(section)
        if len(found) < MIN_CLAIMS_PER_ADAPTER:
            problems.append(
                f"{name}: section 3 yielded {len(found)} claim(s), fewer than "
                f"{MIN_CLAIMS_PER_ADAPTER}. Either the section lost its "
                f"content or its list markers are gone and the rows have "
                f"collapsed into one paragraph -- and a parser that sees "
                f"almost nothing would otherwise pass this file.")
            continue
        for unit in unsourced(section):
            problems.append(
                f"{name}: no source beside this claim -- "
                f"{_flat(unit)[:96].strip()}")
    return problems


def _read_repo(name: str) -> str | None:
    path = HARNESS / name
    return path.read_text(encoding="utf-8") if path.is_file() else None


class AdapterClaimsAreSourced(unittest.TestCase):
    """The repository's OWN session/harness/*.md."""

    def test_the_adapter_directory_is_there(self):
        self.assertTrue(
            HARNESS.is_dir(),
            f"session/harness/ is missing: {HARNESS} {_WHERE}.\n"
            f"START_HERE.md sends every arriving mind to its own adapter "
            f"there. Restore the directory, or the door points at nothing.")

    def test_every_file_present_is_an_adapter_or_exempt_by_name(self):
        """No silent third category. A new file is checked or it is named."""
        present = {p.name for p in HARNESS.glob("*.md")}
        stray = sorted(present - set(EXPECTED_ADAPTERS) - set(EXEMPT))
        self.assertEqual(
            [], stray,
            f"unrecognised file(s) in session/harness/ {_WHERE}: "
            f"{', '.join(stray)}.\n"
            f"Add it to EXPECTED_ADAPTERS so its claims are checked, or to "
            f"EXEMPT with a reason saying why it makes none. Leaving it out "
            f"of both is how a file stops being read.")

    def test_the_population_is_the_whole_section(self):
        """Nothing in a section 3 falls outside the text this check reads.

        Proved by line count, per file, so a reader does not have to trust the
        parser: run `python3 <this file> --show` to see every unit and the
        source form that satisfied it.
        """
        for name in EXPECTED_ADAPTERS:
            text = _read_repo(name)
            self.assertIsNotNone(text, f"{name} missing {_WHERE}")
            section = section_three(text)
            self.assertIsNotNone(section, f"{name} has no section 3 {_WHERE}")
            in_section, in_units = accounting(section)
            self.assertEqual(
                in_section, in_units,
                f"{name}: section 3 has {in_section} non-blank lines but only "
                f"{in_units} of them are inside a unit this check reads "
                f"{_WHERE}.\nThe {in_section - in_units} line(s) in between "
                f"are text a reader counts as claims and this check does not. "
                f"Fix the partition in claims(), never the number.")

    def test_every_claim_carries_a_source(self):
        """The whole point."""
        problems = audit(_read_repo)
        if problems:
            forms = "\n".join(f"    {label}" for label, _ in SOURCE_FORMS)
            self.fail(
                "AN ADAPTER CLAIMS SOMETHING ABOUT A TOOL WITH NOTHING "
                "BEHIND IT " + _WHERE + ".\n\n"
                + "\n".join(f"  - {p}" for p in problems)
                + "\n\nWhat to do: give the claim one of these, or say plainly "
                  "that you could not establish it:\n" + forms
                + "\n\nA wrong source is worse than an admitted gap, so "
                  "UNVERIFIED is always available and is never the wrong "
                  "answer. Do NOT widen SOURCE_FORMS to go green: the first "
                  "version of this check was loosened until 4 of 8 adapters "
                  "were excused, and that is how the defect it exists to "
                  "catch got in.")


class TheCheckGoesRed(unittest.TestCase):
    """A check that cannot fail is not a check.

    Every case is driven over STRINGS through `audit`. This class never writes
    to the repository and never edits the adapters it guards. It is the
    falsification witness: it runs wherever the check above runs, so the check
    cannot go quiet without these going red.
    """

    #: A minimal well-formed adapter, used as the thing to break. It carries
    #: one of every unit shape a real adapter has -- a preamble, top-level
    #: rows, an indented row, and trailing prose -- because three of those
    #: four were shapes an earlier parser never examined.
    PREAMBLE = "Everything below is COULD NOT VERIFY unless it says otherwise."
    INDENTED = "  - **Nor under `-p`: none documented.** → The same queue."
    TRAILING = ("Resume survives, observed in `--help` on this machine. → "
                "Read the log before you plan.")
    GOOD = (
        "# A tool — the campaign's adapter\n\n"
        "## 1. What it loads at boot\n\nNothing.\n\n"
        "## 2. How you get the door in front of it\n\nPaste it.\n\n"
        "## 3. What it cannot do, and what the campaign uses instead\n\n"
        + PREAMBLE + "\n\n"
        "- **Sub-agents: COULD NOT VERIFY.** → Write the report to a file.\n"
        "- **A blocking question.** The docs say *\"it exits\"*. → Queue it.\n"
        + INDENTED + "\n"
        "- **A scheduler: none documented.** → Write the next action down.\n"
        "- **No memory** — `command -v` found no store. → The repo is the memory.\n\n"
        + TRAILING + "\n\n"
        "## 4. The role it holds by default\n\nReport-only.\n\n"
        "## 5. Known traps\n\n1. **The ledger reads tail-first.**\n"
    )

    def _reader(self, **overrides):
        """Serve GOOD for every adapter, with named files replaced."""
        def read(name):
            if name in overrides:
                return overrides[name]
            return self.GOOD
        return read

    def test_the_clean_set_is_green(self):
        """Without this, every case below could be passing for one reason."""
        self.assertEqual([], audit(self._reader()))

    def test_a_row_with_no_source_is_caught(self):
        broken = self.GOOD.replace(
            "- **A scheduler: none documented.** → Write the next action down.\n",
            "- **A scheduler.** There is not one. → Write the next action down.\n")
        problems = audit(self._reader(**{"codex.md": broken}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("no source beside this claim", problems[0])
        self.assertIn("codex.md", problems[0])

    def test_a_removed_section_three_is_caught(self):
        """The old check skipped this in silence."""
        gutted = re.sub(r"^## 3\..*?(?=^## 4\.)", "", self.GOOD, flags=re.S | re.M)
        problems = audit(self._reader(**{"cursor.md": gutted}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("has no section 3", problems[0])

    def test_stripped_markup_does_not_hide_the_rows(self):
        """The mutation that made the old check vacuous: remove every `**`.

        The rows must still be read, and the one that then carries no source
        must still be caught.
        """
        stripped = self.GOOD.replace("**", "").replace(
            "A scheduler: none documented.", "A scheduler.")
        problems = audit(self._reader(**{"aider.md": stripped}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("no source beside this claim", problems[0])

    def test_rows_that_stop_being_rows_are_caught(self):
        """Strip EVERY list marker and the floor catches the vacuity.

        This mutation used to be `.replace("\\n- ", "\\n")`, which left the
        indented row's marker untouched, so the section still partitioned into
        five units and this case passed while asserting less than it claimed.
        The partition found that; the fix is a stronger mutation, not a lower
        floor.
        """
        flattened = re.sub(r"(?m)^\s*- ", "", self.GOOD)
        problems = audit(self._reader(**{"generic.md": flattened}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("fewer than", problems[0])

    def test_an_indented_row_is_read(self):
        """A sub-bullet is its own claim, not a rider on its parent's source."""
        broken = self.GOOD.replace(
            self.INDENTED, "  - **Nor under `-p`.** It simply cannot. → The same queue.")
        problems = audit(self._reader(**{"aider.md": broken}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("no source beside this claim", problems[0])
        self.assertIn("Nor under", problems[0])

    def test_prose_after_the_last_row_is_read(self):
        """It used to be invisible AND to donate its sources to the last row."""
        broken = self.GOOD.replace(
            self.TRAILING, "Resume survives here. → Read the log before you plan.")
        problems = audit(self._reader(**{"codex.md": broken}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("Resume survives here", problems[0])

    def test_the_preamble_is_read(self):
        """Where the blanket used to live, so it is the first place to check."""
        broken = self.GOOD.replace(
            self.PREAMBLE, "Everything below is absent in every harness we know of.")
        problems = audit(self._reader(**{"generic.md": broken}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("Everything below is absent", problems[0])

    def test_no_text_falls_between_the_units(self):
        """The accounting, over the fixture, including its trailing prose."""
        section = section_three(self.GOOD)
        self.assertEqual(*accounting(section))
        # and it still holds when the shapes are deranged
        for mutant in (self.GOOD.replace("**", ""),
                       self.GOOD.replace("\n- ", "\n"),
                       self.GOOD.replace(self.INDENTED, self.INDENTED.strip())):
            self.assertEqual(*accounting(section_three(mutant)))

    def test_the_donation_bug_stays_fixed(self):
        """The last row must not inherit the trailing paragraph's evidence.

        Named for the real instance: `claude-code.md`'s auto-memory row passed
        on sources belonging to the paragraph below it.
        """
        broken = self.GOOD.replace(
            "- **No memory** — `command -v` found no store. → The repo is the memory.",
            "- **No memory at all.** → The repo is the memory.")
        problems = audit(self._reader(**{"cursor.md": broken}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("No memory at all", problems[0])

    def test_a_missing_adapter_is_caught(self):
        problems = audit(self._reader(**{"windsurf.md": None}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("missing from the adapter directory", problems[0])

    def test_a_wrapped_marker_still_counts(self):
        """`COULD NOT VERIFY` hard-wrapped across a line is still the marker."""
        wrapped = self.GOOD.replace(
            "- **Sub-agents: COULD NOT VERIFY.** → Write the report to a file.\n",
            "- **Sub-agents, background jobs and a scheduler: COULD NOT\n"
            "  VERIFY, all three.** → Write the report to a file.\n")
        self.assertEqual([], audit(self._reader(**{"copilot.md": wrapped})))

    def test_the_exempt_file_is_exempt_by_name_and_only_by_name(self):
        """`devin.md` is a pointer. It is excused because it is named, and a
        file that is NOT named is not excused for looking similar."""
        self.assertIn("devin.md", EXEMPT)
        self.assertNotIn("devin.md", EXPECTED_ADAPTERS)
        # audit() never asks for it: an exempt file is not read at all.
        asked = []

        def read(name):
            asked.append(name)
            return self.GOOD
        audit(read)
        self.assertNotIn("devin.md", asked)
        # and a look-alike that is not named is still checked
        problems = audit(self._reader(**{"cursor.md": "# pointer\n\nSee elsewhere.\n"}))
        self.assertEqual(1, len(problems), problems)
        self.assertIn("has no section 3", problems[0])


def _show() -> int:
    """Print every unit this check reads, and what satisfied it.

    The point of the flag: a reader should not have to believe the parser.
    `python3 packages/spine/tests/test_adapter_sources.py --show`
    """
    total = 0
    for name in EXPECTED_ADAPTERS:
        text = _read_repo(name)
        section = section_three(text) if text else None
        if section is None:
            print(f"\n{name}: NO SECTION 3")
            continue
        in_section, in_units = accounting(section)
        units = claims(section)
        total += len(units)
        print(f"\n{name}  —  {len(units)} unit(s), "
              f"{in_units}/{in_section} non-blank lines accounted"
              f"{'' if in_units == in_section else '   <-- TEXT IS ESCAPING'}")
        for unit in units:
            forms = forms_in(unit)
            mark = ", ".join(forms) if forms else "*** NO SOURCE ***"
            print(f"  [{mark}]\n      {_flat(unit)[:92]}")
    print(f"\n{total} unit(s) across {len(EXPECTED_ADAPTERS)} adapters; "
          f"{len(EXEMPT)} file(s) exempt by name: {', '.join(EXEMPT)}")
    return 0


if __name__ == "__main__":
    import sys
    if "--show" in sys.argv:
        raise SystemExit(_show())
    unittest.main(verbosity=2)
