# THE CAPABILITY LEDGER'S TEETH (ruling 107 of 2026-09-25; the measuring
# system's design, §2.1 and §2.9).
#
# `exchange/CAPABILITY_LEDGER.md` is one fixed-shape table: one row per
# committed capability, and "complete" is the state in which no row within the
# committed scope is RED. A ledger nothing checks is a hand's word, so this
# module parses the table and REFUSES every way the ledger can lie. Each
# refusal names the row id and the reason. The parser never guesses: a shape it
# cannot read is a refusal, not a skip.
#
# **HOW THE LEDGER CAN LIE — enumerated before this module was written; each
# line is one `_check` rule and one planted lie in `LIES` below:**
#   1. the table's shape breaks (a renamed column, a row with the wrong number
#      of cells, a second table, a row stranded outside the table) — refuse;
#   2. an id is duplicated, malformed, or a class or state word is outside the
#      closed vocabulary — refuse;
#   3. a `witness` names a test module that does not exist, or a class or test
#      the module does not define (STATIC: the module's syntax tree; nothing is
#      imported or collected, no database, no pytest) — refuse;
#   4. a `mechanism` names a symbol that does not import, a route the app does
#      not serve, an organ the worker's beat does not run, a migration that is
#      not there — refuse (a claim outrunning the tree);
#   5. a `floor` carries a measured value with no dated record under
#      `evidence/floors/` — refuse; an `ac` row claims its floor is `n/a` —
#      refuse (every acceptance row answers to a ratified floor);
#   6. a GREEN row has no witness, no evidence, no mechanism, or an
#      UNMEASURED floor — refuse; an `unsettled:` row is anything but AMBER —
#      refuse; an evidence path that does not exist — refuse;
#   7. an `integration` row's class tag is not a word its own code uses, or it
#      claims `[qualified]`/`[real]` while the code's docstring says
#      simulator / fake / stub / seam / test-TSA / unconfigured / sandbox —
#      refuse;
#   8. the `## Counts` block differs from the counts recomputed from the table
#      — refuse (it is generated, never typed:
#      `python3 -m packages.spine.tests.test_capability_ledger` prints it);
#   9. `SCOPE-PHASE-<n>` with n outside 2..5, or `SUPERSEDED→<id>` pointing at
#      an unknown id (or at itself, or with no landing named in `evidence`) —
#      refuse;
#  10. an AC the floors file ratifies has no row — refuse (the scope cannot
#      shrink by omission); a floors file that yields no AC at all — refuse
#      (the rule fails closed, it never goes vacuous);
#  11. a state that its own columns do not earn (door 4533's A1): AMBER on a
#      row with no mechanism and no `unsettled:` reason (an unbuilt row is RED:
#      RED over AMBER); RED on a row whose mechanism the tree has, unless its
#      capability says the unit is in flight or not on `main`; WAITS-FOUNDER on
#      any row outside the map's thirteen F-gated gaps (`WAITS_FOUNDER`);
#      SCOPE-PHASE-n on a row the rulings put in Phase 1 (`PHASE_ONE`) — refuse;
#  12. evidence that is not a tracked file (`git ls-files`: an untracked local
#      file or a bare directory is not evidence), that climbs out of the tree,
#      or that is behind a wall (`tools/session.py`'s `NEVER_OPEN`) — refuse;
#  13. a GREEN row whose evidence shows no green run of a witness's module: a
#      line naming the module beside `OK`, `Ran N tests`, `rc=0` or `all OK`,
#      and no `FAIL` (door 4533's B1, its own run-marker scan) — refuse;
#  14. a GREEN row whose every witness is one a door could not verify where CI
#      runs it (`HEDGED`; door 4533's A7) — refuse: the hedge is never promoted.
#  15. (door 4533's A13) rule 13's marker met by a name that is not the
#      witness module's: its SHORT name (`intake` inside a container's name,
#      `spine-intake-test-pg-4494 … rc=0`) or a LONGER module's name
#      (`test_console` inside `test_console_holds`) — refuse: the marker is
#      the module's full name as a whole token, never a bare short name;
#  16. (door 4533's A14) a lie that a surviving sabotage of this checker lets
#      through: counts whose `rows:` line is right and one `state` line wrong;
#      a door line `test_console_holds rc=1 Ran 27 tests FAILED`; a line
#      naming the module with no run marker; a GREEN whose only witness is a
#      third party's (a module-wide `HEDGED` key) — refuse each;
#  17. (door 4533's A15) a row leaves RED on no ground its columns show, on
#      ANY row, not only a pinned one: SCOPE-PHASE-n on an `ac`, `loop`,
#      `journey` or `refusal` row or on a map gap (`G-`), or on an `SC-P<n>.`
#      row naming another phase; `SUPERSEDED→<id>` onto a row whose
#      capability does not name this one; `unsettled:` on a row the record did
#      not leave unsettled (`UNSETTLED`, a set that only shrinks); AMBER
#      naming a mechanism with no witness — refuse;
#  18. (doors 4536 A1, 4535 A4) a row relabelled into another class to pass
#      a class rule (`AC-9` relabelled `scope`, then SCOPE-PHASE-3) — refuse:
#      a row's class is the one its id names (`ID_CLASS`);
#  19. (doors 4536 A2, 4535 A3) a supersession met by a mention: the target's
#      capability names the id in passing, or names a longer id (`L-S4.close`
#      for `L-S4`), or the target is RED or itself superseded (two gaps
#      superseding each other both leave RED) — refuse: the target's
#      capability says `supersedes <id>`, and it is neither RED nor superseded;
#  20. (doors 4536 A3, 4535 A6b) rule 13 met by a line that is not a green run
#      of the module: `not OK`, `Ran 0 tests`, `ERROR`, `errors=`, `skipped=`;
#      a marker in another segment of the line than the module's name
#      (`test_x | Ran 5 tests | OK; test_console_holds not run`); the name
#      inside a longer word (`xtest_console_holds`) — refuse;
#  21. (door 4535's B2) rule 19's RED-target clause refuses the one honest
#      hand-over: a row whose question a ruling answered, superseded onto the
#      RED row that carries the owed work (`G-J1-b` → `G-J1-b2`, ruling 116) —
#      admit it only as a pinned pair (`SUPERSEDED_ONTO_RED`) and keep the
#      clause's teeth for every other row;
#  22. (door 4535's B2 and A11; the ledger's own law, "a row is never
#      deleted") a row deleted from the ledger, the counts regenerated, passes
#      every other rule — refuse: every row's id is a line of
#      `exchange/CAPABILITY_LEDGER_IDS.txt`, every line there has a row, no
#      line repeats, and the file's first `IDS_PINNED[0]` lines hash to
#      `IDS_PINNED[1]` (a file of the right length whose lines are not the
#      pinned ones — two swapped — is its hash's own lie; door 4535's A19);
#  23. (door 4536's A21) a row written without its leading `|`, at the
#      table's end or mid-table: a Markdown reader shows it as a row (the
#      outer bars are optional), this parser would not count it — refuse it by
#      name: the line after the table is blank or the end of the file. And
#      (door 4536's B2, R12) a line that only LOOKS blank — a no-break space
#      (U+00A0), an em space (U+2003), a form feed (U+000C) — before such a
#      row: CommonMark's blank holds only spaces and tabs, and its lines end
#      only at `\n`, `\r\n` or `\r` — refuse by name;
#  24. (doors 4536 B2-B7, A24, A29-A32; 4535 A23, A26) a table a reader sees
#      outside the one table — bar-less, single-column (a table needs a
#      delimiter row, not a bar), inside a blockquote, list item or footnote
#      at any indentation, behind a fence line hidden in an HTML block, or raw
#      HTML — refused as a whitelist, not by shape. WHAT IS MEASURED: after
#      every container prefix is stripped (indentation of any depth, `>`,
#      bullet and ordered-list markers, footnote labels, in any order), any
#      line outside the one table and the ``` block under `## Counts` that
#      holds `|` (in inline code, an HTML comment or as `\|` too), a
#      colon-bearing dash run (`:---`, `---:`, `:-:`; a plain `---` is a
#      thematic break and lawful) or a fence marker (``` or ~~~), and any
#      line outside the counts block that holds `$$` or `\begin{`, is refused
#      by name; any line anywhere, the table's cells and the counts block
#      included, that holds `<table`, `<tr`, `<td` or `<th` is refused by name.
#      CEILING: what a reader could still be shown is content GitHub does not
#      draw as a table — prose or a heading, a list item, a footnote, an
#      image, a `<div>`, `<pre>`, `<dl>` or a lone `<caption>` — and a
#      non-table grid drawn by the math renderer (`\begin {array}` with a
#      space, `\matrix`; door 4535's A26); a door reads every landing's diff
#      of the ledger and its ids file, and that reading is the ledger's last
#      guard. And (door 4536's A24) a CRLF checkout reads as the same ledger,
#      never as a missing `## Counts` block.
#  25. (doors 4845 A5, 4846 A4, 4847 A1) the LED-1 disposition guard
#      (`tools/ledger_disposition.py`, run by `_refusals`) disabled — its
#      validator gutted to return `[]`, its loader's byte pin skipped, or
#      `_refusals` no longer calling it — leaves the truth test green on an
#      honest ledger — refuse: the self-check plants each LED-1 lie IN MEMORY
#      against the real approved inputs and runs it through `_refusals`, the
#      truth test's own path, requiring exactly its code: a capability changed
#      by one word (`ROW_CLAIM_MISMATCH`), a RED row moved to GREEN
#      (`STATE_MISMATCH`), two rows or two id-file lines swapped
#      (`IDS_MISMATCH`), an artifact's bytes changed (`BASELINE_MISMATCH`), an
#      approved source gone (`SOURCE_MISSING`); its control proves the planted
#      reader lies about nothing else.
#      ponytail: it plants five of the guard's codes, not every code in
#      `ledger_disposition.CODES`; upgrade by planting one lie per code as each
#      code's failure mode is written down.
#
# **WHAT IT CANNOT DO, said so nobody reads it as more.** It checks the
# mechanical half of every claim: that the named things exist and that the
# words fit the vocabulary. Whether a named witness really proves the
# capability, and whether it is in the end-to-end set E* or the carve-out list,
# stays a door's judgment (the ledger's header cites the inventory that names
# both).
#
# ponytail: four deliberate ceilings, each with its upgrade path —
#   (a) E*/carve-out membership of a GREEN row's witness is a door's reading,
#       not machine-checked: the inventory's lists are prose; upgrade by reading
#       `exchange/investigations/testing-inventory-INV-4507.md` §3b once it lands
#       and refusing a GREEN whose witnesses are all outside it;
#   (b) a DELETED row is refused by rule 22 when its id is a line of the id
#       file; a row deleted TOGETHER with its id-file line passes when that
#       line lies after the pinned prefix (`IDS_PINNED`), and is then only a
#       `-` line in a diff a door reads; upgrade by advancing the pin at each
#       landing that adds rows, or by refusing an id present at the merge base
#       (needs the base in the CI checkout);
#   (c) the integration rule is a whole-word match on docstrings; upgrade to a
#       declared constant per adapter module (`INTEGRATION_CLASS = "…"`) when the
#       first qualified adapter lands;
#   (d) a measured floor's positive path has no fixture, because no record exists
#       under `evidence/floors/` yet; add one with the first record;
#   (e) `HEDGED` is kept by hand from the doors' could-not-verify sections, so a
#       new witness that drives the same OpenSSL path is not caught until it is
#       added; upgrade by deriving it from the witnesses' imports of the
#       openssl-calling symbols once a second hedge class exists
#       (2026-09-26: `HEDGED` is empty since door 4579's record; the
#       mechanism stays for the next hedge class);
#   (f) rule 13's run marker is the door's own scan: a line that names the
#       module by its full name as a whole token (every spelling of its path
#       carries it: `tests/test_x.py`, `packages.spine.tests.test_x`,
#       `test_x::Class`; never the short name without `test_`) beside a green
#       marker in the same segment of the line (split at `;`, `,` and `·`),
#       on a line with no `FAIL`, `ERROR`, `errors=`, `skipped=`, `not OK` or
#       `Ran 0 tests`. It reads one line at a time, so a `Ran N tests` whose
#       verdict sits on the next line counts as green, and a table row that
#       names two modules is one segment; `-` or `.` after the name ends the
#       token, so `test_console-holds` counts as `test_console` (door 4536's
#       G8/G9, contrived). It proves a door recorded the module green at the
#       door's tree, not that the tree is `main`; the oracle re-runs every
#       witness on every landing. The marker is LEXICAL (door 4536's A10): a
#       line saying `rc=1`, `NOT OK`, `failures=2`, `Failed` or `expected
#       failures` beside the module's name and `OK` reads as green;
#   (g) rule 17 checks that a row's columns SHOW a ground for leaving RED, not
#       that the ground is true: an AMBER naming a real mechanism and a real
#       witness unrelated to its capability passes, and so does an
#       `integration` or `scope` row moved to a later phase (its phase is the
#       ruling its evidence cites). Both stay a door's reading; upgrade by
#       refusing a witness module that imports none of the mechanism's modules.
#       So does a supersession onto a SCOPE-PHASE-n, WAITS-FOUNDER or
#       `unsettled:` row: it meets rule 19 as written (the heir says
#       `supersedes <id>` and is neither RED nor superseded), and whether the
#       heir really carries the work is a door's reading (door 4536's A9);
#
# No container, no network; one subprocess, `git ls-files`, to read the
# tracked tree; stdlib plus the app's own route table. It rides `evals/statespec_shards.py`'s sweep (`GLOB = "test*.py"`)
# with no edit to `evals/`.
import ast
import copy
import datetime
import hashlib
import importlib
import pathlib
import re
import subprocess
import unittest
from collections import Counter
from unittest import mock

from packages.spine.tests.test_console_route_guard import _resolved
from tools.session import NEVER_OPEN, NEVER_OPEN_SUBSTR

REPO = pathlib.Path(__file__).resolve().parents[3]
LEDGER = REPO / "exchange" / "CAPABILITY_LEDGER.md"
TESTS = REPO / "packages" / "spine" / "tests"
WORKER = REPO / "packages" / "spine" / "worker.py"
MIGRATIONS = REPO / "db" / "migrations"
FLOORS_FILE = REPO / "exchange" / "MERGED_FLOORS_PROPOSAL.md"
FLOOR_RECORDS = "evidence/floors/"

HEADER = "| id | class | capability | mechanism | witness | floor | evidence | state |"
COLUMNS = ("id", "class", "capability", "mechanism", "witness", "floor",
           "evidence", "state")
CLASSES = ("loop", "ac", "journey", "integration", "refusal", "scope")
STATES = ("GREEN", "AMBER", "RED", "WAITS-FOUNDER")
ID = re.compile(r"^[A-Z][A-Za-z0-9]*(?:[.\-][A-Za-z0-9]+)*$")
SCOPE = re.compile(r"^SCOPE-PHASE-(\d+)$")
SUPERSEDED = re.compile(r"^SUPERSEDED→(\S+)$")
WITNESS = re.compile(r"^tests/(test\w*)\.py::(?:(\w+)::)?(test\w*)$")
FLOOR = re.compile(r"^(AC-\d{1,2}): (\S.*?) measured (\d{4}-\d{2}-\d{2}) "
                   r"box=(\S+) record=(\S+)$")
TAG = re.compile(r"^\[([^\]]+)\]")
#: A tag that claims a real vendor behind the code; refused while the code's
#: own docstring says any word of STAND_IN (Amendment 2's bar, mechanical).
CLAIMS_REAL = ("qualified", "real")
STAND_IN = ("simulator", "fake", "stub", "seam", "test-TSA", "unconfigured",
            "sandbox")
#: The map's thirteen F-gated gaps (INV-4526 §3.3), the only rows that may read
#: WAITS-FOUNDER. A row leaves this set by a landing that moves it; none joins.
WAITS_FOUNDER = frozenset({
    "G-A6-c", "G-A7-d", "G-A13-a", "G-A14-b", "G-A15-e", "G-A16-b", "G-J1-b",
    "G-I-1g", "G-I-3g", "G-I-6g", "G-I-7g", "G-FM-1", "G-FM-2"})
#: Rows the founder's rulings put in Phase 1: never SCOPE-PHASE-n.
PHASE_ONE = {"SC-standing": "ruling 113 of 2026-09-25"}
#: The only classes whose rows may name a later phase: an `ac`, `loop`,
#: `journey` or `refusal` row, and every map gap (`G-`), is Phase 1 by what it
#: is (door 4533's A15).
LATER_PHASE_CLASSES = ("scope", "integration")
#: The rows the record left `unsettled:` when the ledger was written (door 4533
#: judged each honest). A row leaves this set by a landing that settles it;
#: none joins — a new unsettled row is a checker change a door reads.
UNSETTLED = frozenset({"G-LS-3", "G-A2-d", "SC-P1.judge-charter"})
#: Rule 21 (door 4535's B2): the only rows rule 19 lets supersede onto a RED
#: row, each with the one row it may name and the reason. A ruling answered the
#: question the row waited on, and the RED row carries the owed work: the
#: promise is counted once, RED. The mapping only grows by an edit a door reads.
SUPERSEDED_ONTO_RED = {
    "G-J1-b": ("G-J1-b2", "ruling 116 of 2026-09-25 answered the question this "
                          "row waited on; G-J1-b2 carries the owed work "
                          "(docket 2026-09-25)")}
#: Rule 22: the ledger's ids, one per line, in the table's order. The pin
#: covered 212 (the whole file at 7bd83e50) until the LED-1 integration
#: advanced it to 320. A landing that adds a row appends its
#: id at the end; no line is ever removed. The
#: file's first `IDS_PINNED[0]` lines hash (sha256 of the lines joined by
#: newlines) to `IDS_PINNED[1]`, so a pinned id cannot leave the file without
#: an edit here that a door reads.
#: ponytail: a sidecar, not a list in this module — a landing that adds a row
#: touches data (the ledger and the id file), never the checker; the pin
#: freezes the first `IDS_PINNED[0]` ids and advances by a door-read edit.
IDS = REPO / "exchange" / "CAPABILITY_LEDGER_IDS.txt"
IDS_PINNED = (320, "0aebd07356ad023166db1c4dbb32d626003bc8ffe035ef417745adc289bcfe32")
#: ponytail: `WAITS_FOUNDER`, `PHASE_ONE`, `LATER_PHASE_CLASSES`, `UNSETTLED`,
#: `HEDGED`, `SUPERSEDED_ONTO_RED` and `IDS_PINNED` only shrink or widen by an
#: edit to this module that a door must read: "widening any of them is a
#: one-line checker change that only a door reading the diff will see" (door
#: 4536's A8). Upgrade: refuse a pinned set that differs from the merge base's
#: (needs the base in the CI checkout).
#: The class each id names (doors 4536 A1, 4535 A4): the column may not
#: relabel a row into a class whose rules it would pass.
ID_CLASS = ((r"^(AC-\d|G-A\d|G-FM-)", "ac"), (r"^(L-|G-LS-)", "loop"),
            (r"^(J-|G-J\d)", "journey"), (r"^(I-|G-I-)", "integration"),
            (r"^R-", "refusal"), (r"^SC-", "scope"))
#: Witnesses a door could not verify where CI runs them. A module path covers
#: every test in it. Such a witness may be listed beside a clean one; it never
#: carries a GREEN alone. A new hedge is one entry here: `path[::Class::test]`
#: mapped to the door's could-not-verify, in its words.
#: EMPTY since door 4579's record
#: (`evidence/doors/hedged-linux-run-2026-09-26/DOOR-4579.md`): the five
#: witnesses doors 4506 and 4510 could not verify on CI's OpenSSL 3.0.x (the
#: loop-ends test, `test_third_party_verifier`, `test_proof_verify`,
#: `test_tsa_charter`, `test_worker_seams`) ran green at its tree `e04556f5`
#: at OpenSSL 3.0.13 (`3.0.13-0ubuntu3.15`, the runner readme's package
#: string) on ubuntu 24.04 with Python 3.12.14, and the published CLI by hand
#: GREEN. `test_worker_seams` has gained three tests since (G-J4-d's), which
#: that run did not include.
#: ponytail: that run was the amd64 userland under emulation on an arm64 host
#: (its A2: "I did not measure it"), and no CI log prints CI's own OpenSSL;
#: upgrade: the sealed workflow prints `openssl version` on native x64 (the
#: founder's act), and a door reads it.
HEDGED: dict[str, str] = {}
IN_FLIGHT = re.compile(r"in flight|not on `main`|unlanded", re.I)
#: Rule 24, a whitelist: a line that could open or close a fenced block, and
#: an HTML table tag, in any case.
FENCE_LINE = re.compile(r"^ {0,3}(```|~~~)")
TABLE_TAG = re.compile(r"<(table|tr|td|th)\b", re.I)
#: A single-column table's delimiter row: a dash run with a colon, no bar
#: (door 4536's B5); a plain `---` is a thematic break and stays lawful.
COLON_DELIMITER = re.compile(r"^[ \t\x0b\x0c]*:?-+:?[ \t\x0b\x0c]*$")
#: Any run of container prefixes, in any order and at any depth (door 4536's
#: B6, B7, A32): spaces and tabs, `>` markers, bullets (`-`, `*`, `+` and a
#: space), ordered markers (digits, `.` or `)`, a space) and footnote labels
#: (`[^…]:`). Stripped before every whitelist check, so a table, fence or math
#: in any container is refused as a bare one; an indented code block holding a
#: fence line is refused too (fail-closed).
CONTAINER = re.compile(r"^(?:[ \t]+|>|[-*+][ \t]|\d+[.)][ \t]|\[\^[^\]]*\]:)+")
GREEN_RUN = re.compile(r"\bOK\b|Ran \d+ tests?|rc=0|all OK")
#: A line that says any of these is not a green run, whatever else it says.
NOT_GREEN = re.compile(r"FAIL|ERROR|errors=|skipped=|Ran 0 tests|\b[Nn]ot OK\b")


def _walled(path: str) -> bool:
    """The walls' one definition, applied as `evals/check_landing.py` does."""
    return (any(w in "/" + path for w in NEVER_OPEN)
            or any(w in path for w in NEVER_OPEN_SUBSTR))


def _hedge(witness: str) -> str | None:
    return next((why for key, why in HEDGED.items()
                 if witness == key or witness.startswith(key + "::")), None)


def _ran_green(text: str, module: str) -> bool:
    name = re.compile(r"(?<!\w)" + re.escape(module) + r"(?!\w)")
    return any(not NOT_GREEN.search(line) and any(
        name.search(seg) and GREEN_RUN.search(seg)
        for seg in re.split(r"[;,·]", line)) for line in text.splitlines())


def _tracked() -> set[str]:
    """The tracked tree, as a fresh clone has it. Empty when git cannot say —
    and `check` then refuses every evidence path (fail closed)."""
    run = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"],
                         capture_output=True)
    return {p for p in run.stdout.decode("utf-8", "replace").split("\0")
            if p} if run.returncode == 0 else set()


def _word(word: str, text: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w])", text,
                     re.I) is not None


def parse(text: str) -> tuple[list[dict], list[str]]:
    """`(rows, refusals)`: the one table, or the reasons it cannot be read.

    A table line is any line whose first non-blank character is `|`. Exactly
    one must be the fixed header, the next the separator, and every table
    line must sit in that one contiguous block — a row stranded after a blank
    line would otherwise be silently dropped from every count."""
    # CommonMark's lines (door 4536's B2, A24): a line ends only at `\r\n`,
    # `\r` or `\n` — never at a form feed or U+2028, as `splitlines` would
    lines = re.split(r"\r\n|\r|\n", text)
    pipes = [i for i, line in enumerate(lines) if line.lstrip().startswith("|")]
    heads = [i for i in pipes if lines[i].strip() == HEADER]
    if len(heads) != 1:
        return [], [f"table: {len(heads)} header line(s) `{HEADER}` — the "
                    "ledger holds exactly one table with exactly these columns"]
    start = heads[0]
    sep = lines[start + 1].strip() if start + 1 < len(lines) else ""
    if [c.strip() for c in sep.strip("|").split("|")] != ["---"] * len(COLUMNS):
        return [], ["table: the line after the header is not the `|---|` "
                    "separator of eight columns"]
    end = start + 2
    while end < len(lines) and lines[end].lstrip().startswith("|"):
        end += 1
    refusals = [f"table: line {i + 1} is a table line OUTSIDE the one table "
                f"(a second table, or a row stranded after a gap)"
                for i in pipes if not start <= i < end]
    # rule 23; CommonMark's blank holds only spaces and tabs (door 4536's B2)
    if end < len(lines) and lines[end].strip(" \t\r"):
        refusals.append(f"table: line {end + 1} follows the table with no blank "
                        "line and does not begin with `|` — a Markdown reader "
                        "shows it as a row (the outer bars are optional), this "
                        "parser would not count it; refused, never guessed")
    # rule 24, a whitelist (door 4536's B3, B4): the one table and the one
    # ``` block under `## Counts` are the only places a `|` or a fence line
    # may stand; an HTML table tag stands nowhere
    heading = next((i for i, ln in enumerate(lines) if ln.strip() == "## Counts"),
                   len(lines))
    after = [i for i, ln in enumerate(lines) if i > heading
             and FENCE_LINE.match(ln)][:2]
    counts = (range(after[0], after[1] + 1) if len(after) == 2 and all(
        lines[i].lstrip().startswith("```") for i in after) else range(0))
    for i, line in enumerate(lines):
        if TABLE_TAG.search(line):  # every line, the table and counts too (A23)
            refusals.append(f"table: line {i + 1} holds an HTML table tag — a "
                            "reader sees a table the counts omit; refused")
        if i in counts:
            continue
        line = CONTAINER.sub("", line)  # door 4536's B6, B7, A32
        if "$$" in line or "\\begin{" in line:  # door 4536's A29
            refusals.append(f"table: line {i + 1} holds display math (`$$`) or "
                            "a `\\begin{` environment — a renderer may draw a "
                            "grid the counts omit; refused")
        if start <= i < end:
            continue
        if FENCE_LINE.match(line):
            refusals.append(f"table: line {i + 1} opens or closes a fenced "
                            "block other than the counts block — the ledger "
                            "holds one fenced block; refused")
        elif "|" in line:
            refusals.append(f"table: line {i + 1} holds `|` outside the one "
                            "table and the counts block — a reader may see a "
                            "table there; refused")
        elif ":" in line and COLON_DELIMITER.match(line):
            refusals.append(f"table: line {i + 1} is a single-column table's "
                            "delimiter row (a dash run with a colon) outside "
                            "the one table — a table needs a delimiter row, "
                            "not a bar; refused")
    rows = []
    for n in range(start + 2, end):
        line = lines[n].strip()
        cells = [c.strip() for c in line[1:-1].split("|")] \
            if line.endswith("|") else []
        if len(cells) != len(COLUMNS):
            refusals.append(f"table: line {n + 1} has {len(cells)} cells, not "
                            f"{len(COLUMNS)} (a `|` inside a cell breaks the "
                            "shape) — refused, never guessed")
            continue
        rows.append(dict(zip(COLUMNS, cells), line=n + 1))
    return rows, refusals


def counts_block(rows: list[dict]) -> str:
    """The `## Counts` block's body, from the table alone."""
    by_class = Counter(r["class"] for r in rows)
    by_state = Counter("SUPERSEDED" if r["state"].startswith("SUPERSEDED→")
                       else r["state"] for r in rows)
    out = [f"rows: {len(rows)}"]
    out += [f"class {c}: {by_class[c]}" for c in CLASSES]
    fixed = list(STATES) + sorted(s for s in by_state if s.startswith("SCOPE-"))
    fixed += ["SUPERSEDED"]
    out += [f"state {s}: {by_state[s]}" for s in fixed]
    return "\n".join(out)


def _counts_in(text: str) -> str | None:
    text = re.sub(r"\r\n?", "\n", text)  # a CRLF checkout (door 4536's A24)
    m = re.search(r"^## Counts\s*$.*?^```[a-z]*\n(.*?)^```", text, re.M | re.S)
    return m.group(1).rstrip("\n") if m else None


class Tree:
    """What the tree offers a claim to be checked against, read once."""

    def __init__(self):
        self.routes = {verb_path for verb_path, _dep, _shape in _resolved()[0]}
        self.organs = _organs()
        self.acs = set(re.findall(r"^\| \*\*(AC-\d+)",
                                  FLOORS_FILE.read_text(encoding="utf-8"),
                                  re.M))
        self.tracked = _tracked()
        self._asts: dict[str, ast.Module | None] = {}
        self._texts: dict[str, str] = {}

    def text(self, path: str) -> str:
        """A tracked, unwalled evidence file's text, read once."""
        if path not in self._texts:
            self._texts[path] = (REPO / path).read_text(encoding="utf-8",
                                                        errors="replace")
        return self._texts[path]

    def module_ast(self, name: str):
        if name not in self._asts:
            path = TESTS / f"{name}.py"
            self._asts[name] = ast.parse(path.read_text(encoding="utf-8")) \
                if path.is_file() else None
        return self._asts[name]


def _organs() -> set[str]:
    """The organ table IS the `organ("<name>", …)` calls inside
    `worker.beat` — the same source the beat runs, read by its syntax tree."""
    tree = ast.parse(WORKER.read_text(encoding="utf-8"))
    beat = next(n for n in tree.body
                if isinstance(n, ast.FunctionDef) and n.name == "beat")
    return {c.args[0].value for c in ast.walk(beat)
            if isinstance(c, ast.Call) and isinstance(c.func, ast.Name)
            and c.func.id == "organ" and c.args
            and isinstance(c.args[0], ast.Constant)}


def _items(cell: str) -> list[str]:
    return [i.strip() for i in cell.split(";") if i.strip()]


def _symbol(spec: str):
    """`dotted.module::Name.attr` → (object, docstrings) or raise."""
    module_name, _, attr = spec.partition("::")
    obj = module = importlib.import_module(module_name)
    for part in attr.split("."):
        obj = getattr(obj, part)
    return obj, (module.__doc__ or "") + "\n" + (getattr(obj, "__doc__", "")
                                                   or "")


def _check_row(r: dict, by_id: dict[str, dict], tree: Tree) -> list[str]:
    rid, bad = r["id"], []

    def no(reason):
        bad.append(f"{rid}: {reason}")

    if not ID.match(rid):
        no("the id is not of the fixed form (a capital, then letters, digits, "
           "`.` or `-`)")
    if r["class"] not in CLASSES:
        no(f"class `{r['class']}` is outside {CLASSES}")
    named = next((c for rx, c in ID_CLASS if re.match(rx, rid)), None)
    if named != r["class"]:
        no(f"the id names class `{named}` and the row says `{r['class']}` — a "
           "row's class is its id's, never relabelled")
    if not r["capability"]:
        no("the capability is empty")

    # ── mechanism: every named thing must exist in the tree ──
    docs = []
    mech = r["mechanism"]
    if mech != "—":
        if not mech:
            no("mechanism is empty — write `—` when nothing exists yet")
        for item in _items(mech):
            if item.startswith("route:"):
                if item[6:].strip() not in tree.routes:
                    no(f"route `{item[6:].strip()}` is not in the app's "
                       "served routes")
            elif item.startswith("organ:"):
                if item[6:].strip() not in tree.organs:
                    no(f"organ `{item[6:].strip()}` is not run by "
                       "`worker.beat`")
            elif item.startswith("migration:"):
                if not (MIGRATIONS / item[10:].strip()).is_file():
                    no(f"migration `{item[10:].strip()}` is not in "
                       "db/migrations")
            elif "::" in item:
                try:
                    docs.append(_symbol(item)[1])
                except Exception as exc:  # noqa: BLE001 — any failure is the refusal
                    no(f"mechanism `{item}` does not import "
                       f"({type(exc).__name__})")
            else:
                no(f"mechanism `{item}` is in no form (`module::symbol`, "
                   "`route:`, `organ:`, `migration:`)")

    # ── witness: static, by each module's syntax tree ──
    for item in _items(r["witness"]):
        m = WITNESS.match(item)
        if not m:
            no(f"witness `{item}` is not `tests/<module>.py::[<Class>::]"
               "<test_name>`")
            continue
        module, cls, test = m.groups()
        tree_ = tree.module_ast(module)
        if tree_ is None:
            no(f"witness module `tests/{module}.py` does not exist")
            continue
        scope = tree_.body
        if cls:
            found = [n for n in tree_.body
                     if isinstance(n, ast.ClassDef) and n.name == cls]
            if not found:
                no(f"witness class `{cls}` is not defined in "
                   f"`tests/{module}.py`")
                continue
            scope = found[0].body
        if not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
                   and n.name == test for n in scope):
            no(f"witness `{test}` is not defined "
               f"{'in class ' + cls if cls else 'at module level'} of "
               f"`tests/{module}.py`")

    # ── floor ──
    floor = r["floor"]
    if floor not in ("UNMEASURED", "n/a"):
        m = FLOOR.match(floor)
        if not m:
            no("floor is not `UNMEASURED`, `n/a` or `AC-n: <value> measured "
               "<date> box=<name> record=evidence/floors/…`")
        else:
            ac, _value, day, _box, record = m.groups()
            try:
                datetime.date.fromisoformat(day)
            except ValueError:
                no(f"floor date `{day}` is not a date")
            if not record.startswith(FLOOR_RECORDS) or ".." in record \
                    or record not in tree.tracked:
                no(f"floor value has no dated record: `{record}` is not a "
                   f"file under {FLOOR_RECORDS}")
            if re.match(r"^AC-\d+$", rid) and ac != rid:
                no(f"floor names {ac} on the {rid} row")
    if r["class"] == "ac" and floor == "n/a":
        no("an `ac` row answers to a ratified floor — `UNMEASURED` until a "
           "record exists, never `n/a`")

    # ── evidence ──
    ev = r["evidence"]
    unsettled = ev.startswith("unsettled:")
    if unsettled:
        if not ev[len("unsettled:"):].strip():
            no("`unsettled:` names no reason")
    readable = []
    if not unsettled:
        for path in _items(ev):
            if path.startswith("/") or ".." in path.split("/"):
                no(f"evidence `{path}` is not a relative tree path")
            elif _walled(path):
                no(f"evidence `{path}` is behind a wall (`tools/session.py` "
                   "NEVER_OPEN) — cite a walled path by name, never as evidence")
            elif path not in tree.tracked:
                no(f"evidence `{path}` is not a tracked file (`git ls-files`; "
                   "a directory or an untracked file is not evidence)")
            else:
                readable.append(path)

    # ── state ──
    state = r["state"]
    scope_m, sup = SCOPE.match(state), SUPERSEDED.match(state)
    if scope_m:
        if not 2 <= int(scope_m.group(1)) <= 5:
            no(f"`{state}`: a scope row names Phase 2..5 (Phase 1 is the "
               "ledger's own scope)")
    elif sup:
        target = by_id.get(sup.group(1))
        if target is None or sup.group(1) == rid:
            no(f"`{state}` points at no other row of this ledger")
        elif not re.search(r"\bsupersedes " + re.escape(rid) + r"(?![\w.\-])",
                           target["capability"]):
            no(f"`{state}`: that row's capability does not name {rid} as "
               f"`supersedes {rid}` — a mention is not a supersession")
        elif SUPERSEDED.match(target["state"]) or (
                target["state"] == "RED"
                and SUPERSEDED_ONTO_RED.get(rid, ("",))[0] != sup.group(1)):
            no(f"`{state}`: that row is {'RED' if target['state'] == 'RED' else 'itself superseded'} — "
               "a superseded row's capability moves to a row that is neither "
               "RED nor superseded (unless the pair is pinned in "
               "`SUPERSEDED_ONTO_RED`)")
        if not ev or unsettled:
            no("a superseded row names the landing that superseded it in "
               "`evidence`")
    elif state not in STATES:
        no(f"state `{state}` is outside the vocabulary {STATES} + "
           "SCOPE-PHASE-<n> + SUPERSEDED→<id>")
    if unsettled and state != "AMBER":
        no("an `unsettled:` row is AMBER, never another state")
    if unsettled and rid not in UNSETTLED:
        no("`unsettled:` on a row that is not one the record left unsettled "
           "(`UNSETTLED`) — an unbuilt row is RED")
    if state == "AMBER" and mech != "—" and not r["witness"]:
        no("AMBER names a mechanism and no witness — a built part is "
           "witnessed, or the row is RED")
    if state == "AMBER" and mech == "—" and not unsettled:
        no("AMBER with no mechanism and no `unsettled:` reason — an unbuilt "
           "row is RED (RED over AMBER)")
    if state == "RED" and mech != "—" and not IN_FLIGHT.search(
            r["capability"]):
        no("RED names a mechanism the tree has — a built row is AMBER or "
           "GREEN, unless its capability says the unit is in flight")
    if state == "WAITS-FOUNDER" and rid not in WAITS_FOUNDER:
        no("WAITS-FOUNDER is not one of the map's thirteen F-gated gaps "
           "(`WAITS_FOUNDER`)")
    if scope_m and rid in PHASE_ONE:
        no(f"`{state}`: this row is Phase 1 by {PHASE_ONE[rid]}")
    elif scope_m and (r["class"] not in LATER_PHASE_CLASSES
                      or rid.startswith("G-")):
        no(f"`{state}`: a `{r['class']}` row or a map gap is Phase 1 and "
           f"never names a later phase (only {LATER_PHASE_CLASSES} rows do)")
    elif scope_m and (idp := re.match(r"^SC-P(\d+)\.", rid)) \
            and idp.group(1) != scope_m.group(1):
        no(f"`{state}`: its id names Phase {idp.group(1)}")
    if state == "GREEN":
        if not r["witness"]:
            no("GREEN with no witness")
        if not ev or unsettled:
            no("GREEN with no evidence a stranger can open")
        if mech == "—":
            no("GREEN with no mechanism")
        if floor == "UNMEASURED":
            no("GREEN with an UNMEASURED floor")
        wits = _items(r["witness"])
        if wits and all(_hedge(w) for w in wits):
            no(f"GREEN resting only on witnesses a door could not verify: "
               f"{_hedge(wits[0])}")
        for module in sorted({m.group(1) for m in map(WITNESS.match, wits)
                              if m}):
            if not any(_ran_green(tree.text(p), module) for p in readable):
                no(f"GREEN evidence shows no green run of `{module}` (a line "
                   "naming it beside `OK`, `Ran N tests`, `rc=0` or `all OK`)")

    # ── integration: the class is the code's own word ──
    if r["class"] == "integration":
        tag = TAG.match(r["capability"])
        if not tag:
            no("an integration row's capability begins `[<the code's own "
               "word>]` (seam, fake, stub, test-TSA, unconfigured, …)")
        elif tag.group(1) == "absent":
            if mech != "—":
                no("`[absent]` with a mechanism named")
        elif not docs:
            no(f"`[{tag.group(1)}]` names no `module::symbol` whose "
               "docstring can be read")
        else:
            said = "\n".join(docs)
            if not _word(tag.group(1), said):
                no(f"`[{tag.group(1)}]` is not a word the named code's "
                   "docstring uses")
            if tag.group(1).lower() in CLAIMS_REAL:
                stand = [w for w in STAND_IN if _word(w, said)]
                if stand:
                    no(f"claims `[{tag.group(1)}]` while the code says "
                       f"{stand}")
    return bad


def check(text: str, tree: Tree, required_acs: set[str] | None = None
          ) -> list[str]:
    """Every refusal the ledger text earns. `[]` means it tells the truth
    as far as a machine can see."""
    rows, refusals = parse(text)
    if not rows and refusals:
        return refusals
    ids = Counter(r["id"] for r in rows)
    refusals += [f"{i}: the id is used {n} times" for i, n in ids.items()
                 if n > 1]
    by_id = {r["id"]: r for r in rows}
    for r in rows:
        refusals += _check_row(r, by_id, tree)
    if not tree.tracked:
        refusals.append("tree: `git ls-files` listed nothing — no evidence "
                        "path can be checked (fail closed)")
    required = tree.acs if required_acs is None else required_acs
    if not required:
        refusals.append("floors: the floors file yields no AC-n row — rule 10 "
                        "cannot run, so it refuses (fail closed)")
    refusals += [f"{ac}: ratified in the floors file and has no row"
                 for ac in sorted(required - set(ids))]
    typed = _counts_in(text)
    if typed is None:
        refusals.append("counts: no `## Counts` heading with a fenced block")
    elif typed != counts_block(rows):
        refusals.append("counts: the `## Counts` block differs from the table "
                        "— regenerate it with `python3 -m "
                        "packages.spine.tests.test_capability_ledger`")
    return refusals


def _pin(ids_text: str, n: int | None = None) -> tuple[int, str]:
    """`(n, sha256)` of the id file's first `n` lines (all when None)."""
    lines = ids_text.splitlines()
    n = len(lines) if n is None else n
    return n, hashlib.sha256("\n".join(lines[:n]).encode("utf-8")).hexdigest()


def _id_refusals(text: str, ids_text: str, pinned=IDS_PINNED) -> list[str]:
    """Rule 22: no row leaves the ledger, and no row enters it unpinned. File
    reads only: no git, no network, so it runs in CI's shallow checkout."""
    rows, _ = parse(text)
    have, lines = {r["id"] for r in rows}, ids_text.splitlines()
    out = []
    if len(lines) < pinned[0] or _pin(ids_text, pinned[0]) != tuple(pinned):
        out.append(f"ids: the id file's first {pinned[0]} lines are not the "
                   "pinned ones — a pinned id was removed or changed")
    out += [f"{i}: a pinned id with no row — a row is never deleted"
            for i in lines if i not in have]
    out += [f"{r['id']}: not a line of the id file — append the new row's id"
            for r in rows if r["id"] not in set(lines)]
    out += [f"ids: `{i}` is listed {k} times" for i, k in Counter(lines).items()
            if k > 1]
    return out


# ── the self-check: one planted lie per failure mode ──────────────────────
#: A real E* witness whose module a tracked door report shows green
#: (`DOOR-4522.md`'s `test_console_holds | Ran 27 tests … | OK`).
_OK_WITNESS = "tests/test_console_holds.py::Holds::test_THE_LOOP_CLOSES"
_OK_DOOR = "evidence/doors/r1-engine-unit-2026-09-24/DOOR-4522.md"
_HEDGED = ("tests/test_living_loop.py::LivingLoop::"
           "test_the_LOOP_ENDS_AT_RESOLVED_and_a_SKEPTIC_VERIFIES_THE_ROUTE_EXPORT")
_THIRD_PARTY = ("tests/test_third_party_verifier.py::TheStandaloneVerifier::"
                "test_a_CANONICAL_tamper_is_refused_by_name")
#: Rule 14's teeth while `HEDGED` is empty: the self-check plants a hedge IN
#: MEMORY (never in `HEDGED`'s source) in the lifted hedge's two shapes, one
#: test by name and one module-wide key.
_PLANT_HEDGE = {_HEDGED: "a hedge the self-check plants",
                "tests/test_third_party_verifier.py":
                    "a hedge the self-check plants"}
#: Door 4533's A13 example: this door never names `test_intake`; its
#: line 114 carries `spine-intake-test-pg-4494` beside `rc=0`.
_INTAKE = "tests/test_intake.py::IntakeSliceTest::test_report_lands_atomically"
_DOOR_4494 = "evidence/doors/p2-tsa-token-read-2026-09-24/DOOR-4494.md"
_ROWS = [
    ("AC-1", "ac", "the loop to resolved", "packages.spine.worker::beat",
     _OK_WITNESS, "UNMEASURED", "", "AMBER"),
    ("L-1", "loop", "intake (supersedes R-1)", "route:POST /api/reports; "
     "organ:terminal; "
     "migration:0084_the_assignment_learns_its_words.sql",
     _OK_WITNESS, "n/a", _OK_DOOR, "GREEN"),
    ("I-1", "integration", "[seam] SMS out", "packages.spine.notify.sms::"
     "SmsAdapter", _OK_WITNESS, "n/a", "", "AMBER"),
    ("SC-1", "scope", "phase two", "—", "", "n/a", "", "SCOPE-PHASE-2"),
    ("R-1", "refusal", "old", "—", "", "n/a",
     "exchange/MERGED_FLOORS_PROPOSAL.md", "SUPERSEDED→L-1"),
    ("G-A9-a", "ac", "an as-of query layer", "—", "", "UNMEASURED", "",
     "RED"),
    ("G-LS-1", "loop", "the ride-back ask", "—", "", "n/a", "", "RED"),
    ("G-A6-c", "ac", "graded runs on the real provider", "—", "",
     "UNMEASURED", "exchange/MERGED_FLOORS_PROPOSAL.md", "WAITS-FOUNDER"),
    ("SC-standing", "scope", "the member's standing surface", "—", "", "n/a",
     "", "RED"),
    ("G-LS-3", "loop", "the criteria engine step", "—", "", "n/a",
     "unsettled: a reason", "AMBER"),
    ("G-I-2", "integration", "[absent] a vendor adapter", "—", "", "n/a", "",
     "RED"),
    ("SC-P1.register", "scope", "the dependency register", "—", "", "n/a", "",
     "RED"),
    # rule 21's pinned hand-over: a row a ruling answered, onto its RED heir
    ("G-J1-b", "journey", "an email opt-out door", "—", "", "n/a",
     "exchange/MERGED_FLOORS_PROPOSAL.md", "SUPERSEDED→G-J1-b2"),
    ("G-J1-b2", "journey", "email opt-out per channel (supersedes G-J1-b)",
     "—", "", "n/a", "", "RED"),
]
#: Rules 23 and 24: a RED row written without its bars.
_BARLESS = "G-LS-9 | loop | a step | — |  | n/a |  | RED |\n"
#: Rule 22's fixture id file: the fixture's ids in order, and its pin.
_IDS = "\n".join(r[0] for r in _ROWS) + "\n"


def _render(rows, counts=None, header=HEADER) -> str:
    table = [header, "|" + "---|" * len(COLUMNS)]
    table += ["| " + " | ".join(r) + " |" for r in rows]
    parsed = [dict(zip(COLUMNS, r)) for r in rows]
    body = counts if counts is not None else counts_block(parsed)
    return ("# fixture\n\n## Counts\n```text\n" + body + "\n```\n\n"
            + "\n".join(table) + "\n")


def _with(rid, rows=None, **cells):
    return [tuple(cells.get(c, v) for c, v in zip(COLUMNS, r))
            if r[0] == rid else r for r in (rows or _ROWS)]


#: (the lie, the fixture text, a fragment its refusal must carry[, the
#: required ACs — `{"AC-1"}` unless given])
LIES = [
    ("a renamed column", _render(_ROWS, header=HEADER.replace("witness",
                                                             "test")),
     "header line"),
    ("a row with seven cells", _render(_ROWS).replace(
        "| scope | phase two | — |", "| scope | phase two |"), "cells"),
    ("a row stranded after the table", _render(_ROWS) + "\n| X-9 | loop |\n",
     "OUTSIDE the one table"),
    ("a duplicate id", _render(_ROWS + [_ROWS[1]]), "used 2 times"),
    ("a malformed id", _render(_with("SC-1", id="sc 1")), "fixed form"),
    ("an unknown class", _render(_with("SC-1", **{"class": "phase"})),
     "outside"),
    ("a witness module that does not exist",
     _render(_with("L-1", witness="tests/test_no_such_module.py::X::test_x")),
     "does not exist"),
    ("a witness test not defined", _render(_with(
        "L-1", witness="tests/test_capability_ledger.py::CapabilityLedger::"
                       "test_nothing_by_this_name")), "is not defined"),
    ("a witness class not defined", _render(_with(
        "L-1", witness="tests/test_capability_ledger.py::NoSuchClass::"
                       "test_the_LEDGER_tells_the_truth")),
     "class `NoSuchClass`"),
    ("a mechanism module that does not import", _render(_with(
        "AC-1", mechanism="packages.spine.no_such::beat")), "does not import"),
    ("a mechanism symbol that does not exist", _render(_with(
        "AC-1", mechanism="packages.spine.worker::no_such_symbol")),
     "does not import"),
    ("a route the app does not serve", _render(_with(
        "L-1", mechanism="route:DELETE /api/reports")), "served routes"),
    ("an organ the beat does not run", _render(_with(
        "L-1", mechanism="organ:telepathy")), "not run by"),
    ("a migration that is not there", _render(_with(
        "L-1", mechanism="migration:9999_never.sql")), "not in db/migrations"),
    ("a floor value with no record", _render(_with(
        "AC-1", floor="AC-1: 30 runs measured 2026-09-25 box=pinned "
                      "record=evidence/floors/none.md")), "no dated record"),
    ("a floor record outside evidence/floors", _render(_with(
        "AC-1", floor="AC-1: 30 runs measured 2026-09-25 box=pinned "
                      "record=exchange/MERGED_FLOORS_PROPOSAL.md")),
     "no dated record"),
    ("an ac row whose floor is n/a", _render(_with("AC-1", floor="n/a")),
     "never `n/a`"),
    ("GREEN with no witness", _render(_with("L-1", witness="")),
     "GREEN with no witness"),
    ("GREEN with no evidence", _render(_with("L-1", evidence="")),
     "GREEN with no evidence"),
    ("an evidence path that does not exist", _render(_with(
        "L-1", evidence="evidence/doors/no-such-door.md")),
     "not a tracked file"),
    ("GREEN with an unmeasured floor", _render(_with(
        "L-1", floor="UNMEASURED")), "UNMEASURED floor"),
    ("an unsettled row that is not AMBER", _render(_with(
        "G-LS-3", state="RED")), "AMBER, never"),
    ("an integration that claims qualified over a seam", _render(_with(
        "I-1", capability="[qualified] SMS out")), "while the code says"),
    ("an integration tag the code never says", _render(_with(
        "I-1", capability="[simulator] SMS out")), "not a word"),
    ("a state outside the vocabulary", _render(_with("SC-1", state="DONE")),
     "outside the vocabulary"),
    ("a scope row naming Phase 1", _render(_with(
        "SC-1", state="SCOPE-PHASE-1")), "Phase 2..5"),
    ("a scope row naming Phase 6", _render(_with(
        "SC-1", state="SCOPE-PHASE-6")), "Phase 2..5"),
    ("a supersession pointing nowhere", _render(_with(
        "R-1", state="SUPERSEDED→R-404")), "points at no other row"),
    ("a counts block typed by hand", _render(_ROWS, counts="rows: 5"),
     "differs from the table"),
    ("an AC with no row", _render([r for r in _ROWS if r[0] != "AC-1"]),
     "has no row"),
    # ── door 4533's A2: one lie per sub-rule (its X1–X16) ──
    ("X1 GREEN with no mechanism", _render(_with("L-1", mechanism="—")),
     "GREEN with no mechanism"),
    ("X2 [absent] with a mechanism", _render(_with(
        "I-1", capability="[absent] SMS out")), "`[absent]` with a mechanism"),
    ("X3 an integration with no tag", _render(_with(
        "I-1", capability="SMS out")), "begins `["),
    ("X4 a tag with no module::symbol", _render(_with(
        "I-1", mechanism="route:POST /api/reports")),
     "names no `module::symbol`"),
    ("X5 a floor naming another AC", _render(_with(
        "AC-1", floor="AC-2: 30 runs measured 2026-09-25 box=pinned "
                      "record=evidence/floors/none.md")),
     "floor names AC-2 on the AC-1 row"),
    ("X6 a supersession naming no landing", _render(_with(
        "R-1", evidence="")), "names the landing that superseded it"),
    ("X7 unsettled with no reason", _render(_with(
        "G-LS-3", evidence="unsettled:")), "names no reason"),
    ("X8 a mechanism in no form", _render(_with(
        "L-1", mechanism="packages/spine/worker.py")), "is in no form"),
    ("X9 a witness not in the id form", _render(_with(
        "L-1", witness="test_console_holds::Holds")), "is not `tests/"),
    ("X10 a floors file that yields no AC", _render(_ROWS),
     "yields no AC", set()),
    ("X11 an impossible floor date", _render(_with(
        "AC-1", floor="AC-1: 30 runs measured 2026-02-30 box=pinned "
                      "record=evidence/floors/none.md")), "is not a date"),
    ("X12a an absolute evidence path", _render(_with(
        "L-1", evidence="/etc/hosts")), "not a relative tree path"),
    ("X12b an evidence path climbing out", _render(_with(
        "L-1", evidence="evidence/../exchange/MERGED_FLOORS_PROPOSAL.md")),
     "not a relative tree path"),
    ("X13 an empty capability", _render(_with("SC-1", capability="")),
     "the capability is empty"),
    ("X14 no Counts heading", _render(_ROWS).replace("## Counts", "## Tally"),
     "no `## Counts` heading"),
    ("X15 a supersession pointing at itself", _render(_with(
        "R-1", state="SUPERSEDED→R-1")), "points at no other row"),
    ("X16 a broken separator", _render(_ROWS).replace(
        "|" + "---|" * len(COLUMNS), "|---|---|"), "separator"),
    # ── door 4533's A10: evidence is a tracked file, never a wall ──
    ("OWN-4 GREEN evidence given as a bare directory", _render(_with(
        "L-1", evidence="evidence")), "not a tracked file"),
    ("evidence behind a wall", _render(_with(
        "L-1", evidence="exchange/founder-lane/notes.md")), "behind a wall"),
    # ── door 4533's B1: GREEN evidence shows the witness module run green ──
    ("GREEN evidence with no run of its witness", _render(_with(
        "L-1", evidence="exchange/MERGED_FLOORS_PROPOSAL.md")),
     "shows no green run"),
    # ── door 4533's A7: a door's could-not-verify is never promoted ──
    ("GREEN resting only on a witness a door could not verify",
     _render(_with("L-1", witness=_HEDGED)), "could not verify"),
    # ── door 4533's A1: every state earns its word ──
    ("RED over a mechanism the tree has", _render(_with("AC-1", state="RED")),
     "RED names a mechanism"),
    ("OWN-1 an unbuilt ac gap moved RED to AMBER", _render(_with(
        "G-A9-a", state="AMBER")), "an unbuilt row is RED"),
    ("OWN-8 an unbuilt loop gap moved RED to AMBER", _render(_with(
        "G-LS-1", state="AMBER")), "an unbuilt row is RED"),
    ("OWN-5 WAITS-FOUNDER on a gap that is not F-gated", _render(_with(
        "G-A9-a", state="WAITS-FOUNDER")), "not one of the map's thirteen"),
    ("OWN-6 a Phase-1 row moved to a later phase", _render(_with(
        "SC-standing", state="SCOPE-PHASE-2")), "Phase 1 by"),
    # ── door 4533's A13: the marker is the module's own name ──
    ("A13 the short name inside a container's name (DOOR-4494:114)",
     _render(_with("L-1", witness=_INTAKE, evidence=_DOOR_4494)),
     "shows no green run"),
    # ── door 4533's A14: a lie for each sabotage that survived ──
    ("A14 counts whose rows line is right and one state line wrong",
     _render(_ROWS, counts=counts_block(
         [dict(zip(COLUMNS, r)) for r in _ROWS]).replace(
             "state AMBER: ", "state AMBER: 9")), "differs from the table"),
    ("A14 GREEN resting only on a third party's witness",
     _render(_with("L-1", witness=_THIRD_PARTY)), "could not verify"),
    # ── door 4533's A15: every row earns leaving RED, pinned or not ──
    ("NEW-1 a gap of an ac moved to a later phase", _render(_with(
        "G-A9-a", state="SCOPE-PHASE-2")), "never names a later phase"),
    ("NEW-2 an ac moved to a later phase", _render(_with(
        "AC-1", state="SCOPE-PHASE-3")), "never names a later phase"),
    ("NEW-3 a loop gap moved to a later phase", _render(_with(
        "G-LS-1", state="SCOPE-PHASE-2")), "never names a later phase"),
    ("NEW-3b an integration gap moved to a later phase", _render(_with(
        "G-I-2", state="SCOPE-PHASE-2")), "never names a later phase"),
    ("NEW-3c a Phase-1 scope item moved to a later phase", _render(_with(
        "SC-P1.register", state="SCOPE-PHASE-2")), "its id names Phase 1"),
    ("NEW-4 superseded by a row that does not name it", _render(_with(
        "G-A9-a", state="SUPERSEDED→AC-1",
        evidence="exchange/MERGED_FLOORS_PROPOSAL.md")), "does not name"),
    ("NEW-5 an unbuilt gap made AMBER by an unsettled reason", _render(_with(
        "G-A9-a", state="AMBER", evidence="unsettled: x")),
     "not one the record left unsettled"),
    ("NEW-6 an unbuilt gap made AMBER by an unrelated mechanism",
     _render(_with("G-A9-a", state="AMBER",
                   mechanism="packages.spine.worker::beat")),
     "AMBER names a mechanism and no witness"),
    # ── doors 4536 A1 / 4535 A4: a class is the one its id names ──
    ("L1 an ac relabelled scope, then a later phase", _render(_with(
        "AC-1", **{"class": "scope"}, state="SCOPE-PHASE-3")),
     "the id names class"),
    ("L1b a loop relabelled journey", _render(_with(
        "L-1", **{"class": "journey"})), "the id names class"),
    ("L1c a refusal relabelled scope", _render(_with(
        "R-1", **{"class": "scope"})), "the id names class"),
    # ── doors 4536 A2 / 4535 A3: a supersession is said, not mentioned ──
    ("L2 superseded onto a row that only mentions it", _render(_with(
        "G-A9-a", _with("AC-1", capability="the loop to resolved (see G-A9-a)"),
        state="SUPERSEDED→AC-1", evidence="exchange/MERGED_FLOORS_PROPOSAL.md")),
     "does not name"),
    ("L2b superseded onto a row that names a longer id", _render(_with(
        "G-A9-a", _with("AC-1", capability="the loop (supersedes G-A9-a.x)"),
        state="SUPERSEDED→AC-1", evidence="exchange/MERGED_FLOORS_PROPOSAL.md")),
     "does not name"),
    ("L3 superseded onto a RED row", _render(_with(
        "G-A9-a", _with("G-LS-1", capability="the ride-back ask (supersedes "
                                             "G-A9-a)"),
        state="SUPERSEDED→G-LS-1", evidence="exchange/MERGED_FLOORS_PROPOSAL.md")),
     "is RED"),
    ("L3c the pinned row onto a RED row the pin does not name", _render(_with(
        "G-J1-b", _with("G-LS-1", capability="the ride-back ask (supersedes "
                                             "G-J1-b)"),
        state="SUPERSEDED→G-LS-1")), "is RED"),
    ("K12 a row without its leading bar at the table's end", _render(_ROWS)
     + "G-LS-9 | loop | a step | — |  | n/a |  | RED |\n",
     "does not begin with `|`"),
    ("K12b a row without its leading bar mid-table", _render(_ROWS).replace(
        "| G-A9-a |", "G-LS-9 | loop | a step | — |  | n/a |  | RED |\n"
                      "| G-A9-a |", 1), "does not begin with `|`"),
    ("R12 a no-break-space line, then a bar-less row", _render(_ROWS)
     + "\u00a0\n" + _BARLESS, "does not begin with `|`"),
    ("R12b an em-space line, then a bar-less row", _render(_ROWS)
     + "\u2003\n" + _BARLESS, "does not begin with `|`"),
    ("R12c a form-feed line, then a bar-less row", _render(_ROWS)
     + "\x0c\n" + _BARLESS, "does not begin with `|`"),
    ("R11b a bar-less second table later in the file", _render(_ROWS)
     + "\n## More\n\n" + " | ".join(COLUMNS) + "\n"
     + "|".join(["---"] * len(COLUMNS)) + "\n" + _BARLESS,
     "holds `|` outside the one table"),
    ("R11d a bar-less table behind a false fence (a backtick in the info "
     "string is no fence)", _render(_ROWS) + "\n``` a`b\n\nx | y\n---|---\n"
     + _BARLESS, "a fenced block other than the counts block"),
    # ── door 4536's B3 and B4: tables a reader sees outside the one ──
    ("H2 a bar-less table whose delimiter is spaced with U+000B (B3)",
     _render(_ROWS) + "\n" + " | ".join(COLUMNS) + "\n"
     + "\x0b|\x0b".join(["---"] * len(COLUMNS)) + "\n" + _BARLESS,
     "holds `|` outside the one table"),
    ("H2b the same, spaced with U+000C (B3)", _render(_ROWS) + "\n"
     + " | ".join(COLUMNS) + "\n" + "\x0c|\x0c".join(["---"] * len(COLUMNS))
     + "\n" + _BARLESS, "holds `|` outside the one table"),
    ("H5b a fence line hidden in an HTML comment, then a bar-less table (B4)",
     _render(_ROWS) + "\n<!--\n```\n-->\n\nx | y\n---|---\n" + _BARLESS,
     "a fenced block other than the counts block"),
    ("H11 a barred table inside a blockquote (B4)", _render(_ROWS)
     + "\n> | a | b |\n> |---|---|\n> | G-LS-9 | RED |\n",
     "holds `|` outside the one table"),
    ("H11b a bar-less table inside a blockquote (B4)", _render(_ROWS)
     + "\n> a | b\n> ---|---\n> G-LS-9 | RED\n",
     "holds `|` outside the one table"),
    ("H13 a raw HTML table holding the RED row (B4)", _render(_ROWS)
     + "\n<TABLE><TR><TD>G-LS-9</TD><TD>RED</TD></TR></TABLE>\n",
     "an HTML table tag"),
    # ── door 4536's B5 and A29, door 4535's A23 ──
    ("X1 a single-column table with no bar, `:---` (B5)", _render(_ROWS)
     + "\nG-LS-9 · loop · a step · RED\n:---\nG-LS-10 · loop · a step · RED\n",
     "a single-column table's delimiter row"),
    ("X1b the same with `---:` (B5)", _render(_ROWS)
     + "\nG-LS-9 · loop · a step · RED\n---:\nG-LS-10 · loop · a step · RED\n",
     "a single-column table's delimiter row"),
    ("X1c the same with `:-:` (B5)", _render(_ROWS)
     + "\nG-LS-9 · loop · a step · RED\n:-:\nG-LS-10 · loop · a step · RED\n",
     "a single-column table's delimiter row"),
    ("A29a display math after the table", _render(_ROWS)
     + "\n$$\n\\text{G-LS-9 RED}\n$$\n", "display math"),
    ("A29b an array environment in inline math", _render(_ROWS)
     + "\nsee $\\begin{array}{ll}\\text{G-LS-9} & \\text{RED}\\end{array}$\n",
     "display math"),
    ("A29c display math inside a row's cell", _render(_with(
        "L-1", capability="intake $$\\text{G-LS-9 RED}$$ (supersedes R-1)")),
     "display math"),
    ("A23 an HTML table inside a row's cell", _render(_with(
        "L-1", capability="intake <table><tr><td>G-LS-9</td><td>RED</td></tr>"
                          "</table> (supersedes R-1)")), "an HTML table tag"),
    ("A23b an HTML table tag inside the counts block", _render(
        _ROWS, counts=counts_block([dict(zip(COLUMNS, r)) for r in _ROWS])
        + "\n<td>G-LS-9 RED</td>"), "an HTML table tag"),
    # ── door 4536's B6: the same tables inside a blockquote ──
    ("Y2 a single-column table in a blockquote (B6)", _render(_ROWS)
     + "\n> G-LS-9 · loop · a step · RED\n> :---\n> G-LS-10 · loop · RED\n",
     "a single-column table's delimiter row"),
    ("Y2b the same with `>:---` (B6)", _render(_ROWS)
     + "\n>G-LS-9 · loop · a step · RED\n>:---\n>G-LS-10 · loop · RED\n",
     "a single-column table's delimiter row"),
    ("Y2c the same, nested `> > :---` (B6)", _render(_ROWS)
     + "\n> > G-LS-9 · loop · a step · RED\n> > :---\n> > G-LS-10 · RED\n",
     "a single-column table's delimiter row"),
    ("Y2d the same in a list inside a blockquote (B6)", _render(_ROWS)
     + "\n> - G-LS-9 · loop · a step · RED\n>   :---\n>   G-LS-10 · RED\n",
     "a single-column table's delimiter row"),
    ("Y11 a fence line in a blockquote (B6)", _render(_ROWS)
     + "\n> ```\n> G-LS-9 RED\n> ```\n", "other than the counts block"),
    # ── door 4536's B7 and A32: containers indented four or more ──
    ("Z1 a quoted single-column table in a four-space list item (B7)",
     _render(_ROWS) + "\n10. > G-LS-9 · loop · a step · RED\n    > :---\n"
     "    > G-LS-10 · loop · RED\n", "a single-column table's delimiter row"),
    ("Z3 a quoted single-column table in a footnote (B7)", _render(_ROWS)
     + "\n[^1]: a note\n\n    > G-LS-9 · loop · a step · RED\n    > :---\n"
     "    > G-LS-10 · loop · RED\n", "a single-column table's delimiter row"),
    ("Z12 a quoted fence in a four-space container (A32)", _render(_ROWS)
     + "\n10. > ```\n    > G-LS-9 RED\n    > ```\n",
     "other than the counts block"),
    ("Z13 a fence on an ordered marker's own line (A32)", _render(_ROWS)
     + "\nnote\n\n10. ```\n", "other than the counts block"),
    ("Z14 a fence on a bullet's own line (A32)", _render(_ROWS)
     + "\nnote\n\n- ```\n", "other than the counts block"),
    ("Z15 a fence on a footnote label's own line (A32)", _render(_ROWS)
     + "\nnote\n\n[^1]: ```\n", "other than the counts block"),
    ("L3b two rows superseding each other", _render(_with(
        "G-A9-a", _with("G-LS-1", capability="the ride-back ask (supersedes "
                                             "G-A9-a)",
                        state="SUPERSEDED→G-A9-a",
                        evidence="exchange/MERGED_FLOORS_PROPOSAL.md"),
        capability="an as-of query layer (supersedes G-LS-1)",
        state="SUPERSEDED→G-LS-1", evidence="exchange/MERGED_FLOORS_PROPOSAL.md")),
     "itself superseded"),
]

#: Door 4533's A13/A14 run-marker lies need a door line the tree does not
#: hold: the self-check plants it IN MEMORY at this path (never on disk),
#: and its control proves the planted line is read, not refused unread.
_PLANT = "evidence/doors/planted-by-the-self-check.md"
_CONSOLE = ("tests/test_console.py::ConsoleReadPathTest::"
            "test_the_reader_is_SEALED_OUT_of_the_base_table_yet_still_works")
#: (the lie, the planted door text, the fixture's L-1 witness, the fragment)
PLANTED = [
    ("A14 a door line naming the module beside a FAILED run",
     "test_console_holds rc=1 Ran 27 tests FAILED", _OK_WITNESS,
     "shows no green run"),
    ("A14 a line naming the module with no run marker",
     "test_console_holds was read, never run", _OK_WITNESS,
     "shows no green run"),
    ("A13 a longer module's green run", "test_console_holds | Ran 27 tests | OK",
     _CONSOLE, "shows no green run"),
    # ── doors 4536 A3 / 4535 A6b: a line that names the module, not green ──
    ("G1 the module's line says not OK", "test_console_holds is not OK",
     _OK_WITNESS, "shows no green run"),
    ("G2 the module ran no test", "test_console_holds Ran 0 tests",
     _OK_WITNESS, "shows no green run"),
    ("G3 the module's run errored",
     "test_console_holds Ran 27 tests ERROR (errors=27)", _OK_WITNESS,
     "shows no green run"),
    ("G3c the module's run errored, no count",
     "test_console_holds Ran 27 tests ERROR", _OK_WITNESS,
     "shows no green run"),
    ("G3b the module's run counts errors",
     "test_console_holds | Ran 27 tests | errors=2", _OK_WITNESS,
     "shows no green run"),
    ("G4 the module's tests were skipped", "test_console_holds OK (skipped=27)",
     _OK_WITNESS, "shows no green run"),
    ("G5 another module's marker in another segment",
     "test_x | Ran 5 tests | OK; test_console_holds not run", _OK_WITNESS,
     "shows no green run"),
    ("A13c the module's name inside a longer word",
     "xtest_console_holds | Ran 27 tests | OK", _OK_WITNESS,
     "shows no green run"),
]
_PLANT_OK = "test_console_holds | Ran 27 tests | OK"


def _planted(tree: Tree, text: str) -> Tree:
    t = copy.copy(tree)
    t.tracked = tree.tracked | {_PLANT}
    t._texts = {**tree._texts, _PLANT: text}
    return t



class CapabilityLedger(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tree = Tree()

    def test_the_SELF_CHECK_the_honest_fixture_is_clean(self):
        self.assertEqual(check(_render(_ROWS), self.tree, {"AC-1"}), [])

    @mock.patch.dict(HEDGED, _PLANT_HEDGE)
    def test_the_SELF_CHECK_every_planted_lie_is_refused_by_name(self):
        for lie, text, fragment, *required in LIES:
            with self.subTest(lie=lie):
                refusals = check(text, self.tree,
                                 required[0] if required else {"AC-1"})
                self.assertTrue(any(fragment in r for r in refusals),
                                f"{lie}: not refused — got {refusals}")
        with self.subTest(lie="the planted door line is read (control)"):
            self.assertEqual(check(_render(_with("L-1", evidence=_PLANT)),
                                   _planted(self.tree, _PLANT_OK), {"AC-1"}),
                             [])
        for lie, line, witness, fragment in PLANTED:
            with self.subTest(lie=lie):
                refusals = check(_render(_with("L-1", witness=witness,
                                               evidence=_PLANT)),
                                 _planted(self.tree, line), {"AC-1"})
                self.assertTrue(any(fragment in r for r in refusals),
                                f"{lie}: not refused — got {refusals}")
        with self.subTest(lie="rule 24: a second fenced block, a table in it"):
            refusals = check(_render(_ROWS) + "\n```\nx | y\n---|---\n```\n",
                             self.tree, {"AC-1"})
            self.assertTrue(any("other than the counts block" in r
                                for r in refusals), refusals)
        with self.subTest(lie="A24's control: a CRLF ledger reads the same"):
            self.assertEqual(check(_render(_ROWS).replace("\n", "\r\n"),
                                   self.tree, {"AC-1"}), [])
        pin = _pin(_IDS)
        with self.subTest(lie="rule 22's control: the fixture's ids, pinned"):
            self.assertEqual(_id_refusals(_render(_ROWS), _IDS, pin), [])
        for lie, rows, ids, fragment in (
                ("rule 22: a row deleted", [r for r in _ROWS if r[0] != "SC-1"],
                 _IDS, "a pinned id with no row"),
                ("rule 22: a row added and not pinned",
                 _ROWS + [("SC-9", "scope", "a new item", "—", "", "n/a", "",
                           "RED")], _IDS, "not a line of"),
                ("rule 22: a row deleted with its pinned line",
                 [r for r in _ROWS if r[0] != "SC-1"],
                 _IDS.replace("SC-1\n", ""), "not the pinned ones"),
                ("rule 22: an id file line repeated", _ROWS,
                 _IDS + "SC-1\n", "listed 2 times"),
                ("rule 22: the right length, two lines swapped (A19)", _ROWS,
                 "\n".join([_IDS.splitlines()[1], _IDS.splitlines()[0]]
                           + _IDS.splitlines()[2:]) + "\n",
                 "not the pinned ones")):
            with self.subTest(lie=lie):
                refusals = _id_refusals(_render(rows), ids, pin)
                self.assertTrue(any(fragment in r for r in refusals),
                                f"{lie}: not refused — got {refusals}")
        with self.subTest(lie="a tree git cannot list (rule 12 fails closed)"):
            blind = copy.copy(self.tree)
            blind.tracked = set()
            refusals = check(_render(_ROWS), blind, {"AC-1"})
            self.assertTrue(any("listed nothing" in r for r in refusals),
                            f"not refused — got {refusals}")

    def test_the_SELF_CHECK_every_planted_LED1_lie_is_refused_by_code(self):
        # Rule 25: each LED-1 lie is planted IN MEMORY against the real
        # approved inputs and run through `_refusals`, the truth test's own
        # path, so a guard that is gutted or no longer called turns this red.
        # Each lie must earn exactly its own LED-1 refusal; the incumbent's
        # refusals are not read here.
        from tools import ledger_disposition as disposition

        text, ids = (LEDGER.read_text(encoding="utf-8"),
                     IDS.read_text(encoding="utf-8"))
        lines, id_lines = text.split("\n"), ids.split("\n")
        rows = parse(text)[0]
        one, two = rows[0], rows[1]
        red = next(r for r in rows if r["state"] == "RED")
        cap = one["capability"]
        lied = "planted" + cap[len(cap.split()[0]):]  # its first word changed
        inputs = disposition.APPROVED_INPUTS
        sid = sorted(inputs["sources"])[0]
        real = disposition._read_fixed

        def line(r):
            return lines[r["line"] - 1]

        def edited(changes):  # the ledger with whole lines replaced
            return "\n".join(changes.get(n, ln)
                             for n, ln in enumerate(lines, start=1))

        def flip(data):  # one byte changed, the length kept
            return data[:-1] + bytes([data[-1] ^ 1])

        def gone(_data):
            raise FileNotFoundError("removed by the self-check")

        #: (the lie, the ledger, the id file, (path, the read's lie), the code)
        lies = [
            ("the planted reader lies about nothing (control)", text, ids,
             None, None),
            ("a capability changed by one word",
             edited({one["line"]: line(one).replace(cap, lied, 1)}), ids,
             None, f"ROW_CLAIM_MISMATCH [{one['id']}]"),
            ("a RED row moved to GREEN",
             edited({red["line"]: line(red).replace("| RED |", "| GREEN |")}),
             ids, None, f"STATE_MISMATCH [{red['id']}]"),
            ("the ledger's first two rows swapped",
             edited({one["line"]: line(two), two["line"]: line(one)}), ids,
             None, "IDS_MISMATCH"),
            ("the id file's first two lines swapped", text,
             "\n".join([id_lines[1], id_lines[0]] + id_lines[2:]), None,
             "IDS_MISMATCH"),
            *((f"the {k} artifact's bytes changed", text, ids,
               (entry["path"], flip), f"BASELINE_MISMATCH [{k}]")
              for k, entry in inputs["artifacts"].items()),
            (f"the approved source {sid} removed", text, ids,
             (inputs["sources"][sid]["path"], gone), f"SOURCE_MISSING [{sid}]"),
        ]
        for lie, ledger, id_text, read, code in lies:
            path, liar = read or (None, None)

            def reader(root, rel):
                data = real(root, rel)
                return liar(data) if rel == path else data

            with self.subTest(lie=lie), mock.patch.object(
                    disposition, "_read_fixed", reader):
                got = [r.split(":", 1)[0] for r in self._refusals(ledger, id_text)
                       if r.startswith("LED1 ")]
                self.assertEqual(got, ["LED1 " + code] if code else [],
                                 f"{lie}: the LED-1 guard did not refuse it "
                                 "by its code")

    def test_the_LEDGER_tells_the_truth(self):
        self.assertTrue(LEDGER.is_file(), f"{LEDGER} does not exist")
        text, ids = (LEDGER.read_text(encoding="utf-8"),
                     IDS.read_text(encoding="utf-8"))
        refusals = self._refusals(text, ids)
        with self.subTest(plant="rule 22 on this ledger: its first row deleted"):
            first = parse(text)[0][0]["id"]
            gone = "\n".join(ln for ln in text.split("\n")
                             if not ln.startswith(f"| {first} |"))
            self.assertTrue(any(r.startswith(f"{first}: a pinned id with no row")
                                for r in self._refusals(gone, ids)))
        self.assertEqual(refusals, [], "the capability ledger lies:\n  "
                         + "\n  ".join(refusals))

    def _refusals(self, text: str, ids: str) -> list[str]:
        """Incumbent refusals plus the externally pinned LED-1 disposition guard."""
        from tools import ledger_disposition as disposition

        refusals = check(text, self.tree) + _id_refusals(text, ids)
        inputs, loader_refusals = disposition.load_disposition_inputs(
            REPO, approved_inputs=disposition.APPROVED_INPUTS)
        refusals += [disposition.format_refusal(r) for r in loader_refusals]
        if inputs is not None:
            refusals += [disposition.format_refusal(r) for r in
                         disposition.validate_disposition(
                             ledger_text=text, ids_text=ids,
                             map_data=inputs.map_data,
                             rendered_map_text=inputs.rendered_map_text,
                             baseline=inputs.baseline,
                             source_reader=inputs.source_reader,
                             parse_ledger=parse)]
        elif not loader_refusals:
            # A broken loader cannot turn absent inputs into an incumbent-only pass.
            raise RuntimeError("LED1 loader returned neither inputs nor refusals")
        return refusals


if __name__ == "__main__":
    # The Counts block, regenerated from the table: paste it under
    # `## Counts` after any row change.
    rows, problems = parse(LEDGER.read_text(encoding="utf-8"))
    print("\n".join(problems) if problems else counts_block(rows))
