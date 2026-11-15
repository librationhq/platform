"""THE LANDING ENGINE (`tools/landing`, ruling 278), driven end to end on a fictional
landing, and every refusal the windows' catalogue names exercised by a tampered fixture.

Hermetic: each test builds temporary git repositories (a main, a unit branch, a bare
remote standing in for GitHub through a `url.<bare>.insteadOf` rewrite, and a hand's
checkout holding fictional door and maker reports), with no network, no Docker, no
`gh` and no real remote. The tree tools the engine reuses are the repository's own
files copied into the fixture (`evals/check_landing.py`, `packages/spine/pii.py`,
`packages/spine/tests/sqltext.py`); the map, the §22 seal and the stranger contract
are small stand-ins with the same command-line contract, so the engine's handling of
their verdicts is what is tested, never their internals. One test also runs the
ledger form over this checkout; it reads the checkout's index.

The end-to-end tests are the primary verdict: `dry` then `run` on the fixture end in
a staged tree whose porcelain, generated texts and carried records are checked; the
controls each tamper one thing and assert the one `REFUSE` line it must produce.
"""
import contextlib
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import tempfile
import textwrap
import tomllib
import types
import unittest
from pathlib import Path
from unittest import mock

REPO = Path(__file__).resolve().parents[3]
import sys  # noqa: E402
sys.path.insert(0, str(REPO))
from tools import landing  # noqa: E402
from tools.landing import __main__ as cli, carry, checks, gate, manifest, merge, merged, texts, write  # noqa: E402

GH = "https://github.com/librationhq/platform.git"
HOME = "/Users/fixture-account"           # a fictional home: the redaction's subject in these tests
ENV = {**os.environ, "GIT_ALLOW_PROTOCOL": "file", "GIT_AUTHOR_NAME": "Fixture", "GIT_AUTHOR_EMAIL": "fixture@example.edu",
       "GIT_COMMITTER_NAME": "Fixture", "GIT_COMMITTER_EMAIL": "fixture@example.edu",
       "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull}
TODAY = "2026-10-14"
#: The fixture's delegation, headed `**265. ` (the heading shape door 5146's round-2 A6 found on main).
DELEGATION = {"file": "exchange/RULINGS_2026-10-14.md", "line": 21, "opening": "**265. ", "what": "the fixture's delegation"}


def git(cwd, *args, check=True):
    p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True, env=ENV)
    if check and p.returncode:
        raise AssertionError(f"git {args}: {p.stderr}")
    return p.stdout.strip()


def put(root, rel, text):
    p = Path(root) / rel
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(text, encoding="utf-8")


def filler(n, last):
    return "".join(f"filler line {i}\n" for i in range(1, n)) + last + "\n"


ARCHMAP = '''import pathlib, sys
root = pathlib.Path(__file__).resolve().parents[1]
mods = sorted(p.name for p in (root / "packages/spine").glob("*.py"))
migs = sorted(p.name for p in (root / "db/migrations").glob("*.sql"))
text = "# map\\n\\n**%d modules · %d migrations**\\n\\n" % (len(mods), len(migs))
text += "".join("| `%s` | module |\\n" % m for m in mods) + "".join("| `%s` |\\n" % m for m in migs)
if sys.argv[1:] == ["--check"]:
    sys.exit(0 if (root / "ARCHITECTURE_MAP.md").read_text() == text and not (root / "BREAK_MAP").exists() else 1)
print(text, end="")
'''
PINS = 'import pathlib, sys\nr = pathlib.Path(__file__).resolve().parents[1]\nok = not (r / "BREAK_SEAL").exists()\n' \
       'print("" if (r / "QUIET_SEAL").exists() else "• §22 seal: ✓ intact (5 blocks)" if ok else "• §22 seal: ✗ moved")\n' \
       'sys.exit(0 if ok else 1)\n'
STRANGER = ('def check_source(root):\n    if (root / "BREAK_STRANGER").exists():\n'
            '        raise Exception("source differs from reviewed contract: x")\n    return {"files": {}}\n')


#: The ledger form's stand-in for test_capability_ledger: it reads its own tree's `git ls-files -z` as that module's
#: `_tracked` does, requires exit 0, and writes the set to the path filled in, outside the copy, for the test to compare.
LEDGER_STUB = '''import pathlib, subprocess, unittest
REPO = pathlib.Path(__file__).resolve().parents[3]
class Stub(unittest.TestCase):
    def test_tracked(self):
        ran = subprocess.run(["git", "-C", str(REPO), "ls-files", "-z"], capture_output=True)
        self.assertEqual(ran.returncode, 0, "the copy has no git index")
        pathlib.Path(%r).write_text("\\n".join(sorted(p for p in ran.stdout.decode().split("\\0") if p)))
'''


#: A stand-in oracle with the real one's row shape and output form: a statespec row and another gate, a wired and a waived
#: check, `run_command_list` and `main` as module globals. Its statespec stand-in passes.
STANDIN_ORACLE = '''import shlex, subprocess, sys
GATES: list[tuple[str, str]] = [
    ("canon-pins", "python3 -c pass"),
    ("spine-statespec", "python3 evals/statespec_shards.py"),
]
GATE_CHECKS: list[tuple[str, str]] = [
    ("pii-lint", "python3 -c pass"),
    ("exit-drill", "<a drill the fixture never wires>"),
]
GATE_CHECK_WAIVERS: dict[str, str] = {"exit-drill": "WAIVED (the fixture) — NOT REMOVED."}
def run_command_list(items, kind):
    ok, executed = True, 0
    for label, cmd in items:
        print(f"• {kind}: {label:<22} $ {cmd}")
        r = subprocess.run(shlex.split(cmd), capture_output=True, text=True, timeout=1800)
        executed += 1
        if r.returncode == 0:
            print("  ✓ pass")
        else:
            ok = False
            print(f"  ✗ FAIL (exit {r.returncode})")
    return ok, executed
def main():
    print("== run_evals: the oracle ==")
    gates_ok, executed = run_command_list(GATES, "gate")
    for label, _ in GATE_CHECKS:
        if label in GATE_CHECK_WAIVERS:
            print(f"• gate-check: {label:<22} ⊘ {GATE_CHECK_WAIVERS[label]}")
    checks_ok, _ = run_command_list([r for r in GATE_CHECKS if r[0] not in GATE_CHECK_WAIVERS], "gate-check")
    ok = gates_ok and checks_ok and executed > 0
    print("== RESULT:", "GREEN ✅" if ok else "RED ❌", "==")
    return 0 if ok else 1
if __name__ == "__main__":
    sys.exit(main())
'''
#: `gh` answered from files under $GH_STUB: a pull request opened (its body read, its branch kept), its head (the
#: branch's head on the stand-in remote, or the file `head`), the check runs (the file `runs`), no open pull request.
#: Each `api` call's whole argv goes to the file `polled`, one line a call, each argument followed by a tab. A `runs`
#: line marked `~` is an earlier attempt of its name that a later attempt superseded: it is answered, unmarked, only
#: when the request's path asks `filter=all`; every other line is answered either way.
GH_STUB = '''#!/bin/sh
d="$GH_STUB"
case "$1 $2" in
  "pr create") cat > "$d/body"; prev=""; for a in "$@"; do [ "$prev" = "--head" ] && printf '%s' "$a" > "$d/branch"; prev="$a"; done
               echo "https://github.com/librationhq/platform/pull/7" ;;
  "pr view") if [ -f "$d/head" ]; then cat "$d/head"; else git --git-dir="$d/../remote.git" rev-parse "refs/heads/$(cat "$d/branch")"; fi ;;
  "pr list") echo 0 ;;
  "api "*) { printf '%s\\t' "$@"; printf '\\n'; } >> "$d/polled"
           if printf '%s' "$2" | grep -Eq '[?&]filter=all(&|$)'; then sed 's/^~//' "$d/runs"; else sed '/^~/d' "$d/runs"; fi ;;
  *) echo "gh stub: unanswered $*" >&2; exit 9 ;;
esac
'''
CANON_PASS = f"• gate: {'canon-pins':<22} $ python3 -c pass\n  ✓ pass\n"
PII_PASS = f"• gate-check: {'pii-lint':<22} $ python3 -c pass\n  ✓ pass\n"
SUCCESS = "shard 1 of 2|completed|success\nshard 2 of 2|completed|success\nthe deterministic checker|completed|success\n"


def migrations_test_file(always):
    return textwrap.dedent(f'''\
        import re
        ALLOWED_WEAKENINGS: dict[str, list[str]] = {{
            "0001": [],
        }}
        def l6(version):
            return ALLOWED_WEAKENINGS.get(version, [])
        class T:
            def test_anchor(self, stripped):
                self.assertEqual(
                    sum(len(re.findall(r"ENABLE\\s+ALWAYS\\s+TRIGGER", s, re.IGNORECASE))
                        for s in stripped), {always},
                    "the ENABLE ALWAYS TRIGGER anchor moved")
                self.assertEqual(
                    sum(len(re.findall(r"ENABLE\\s+ROW\\s+LEVEL\\s+SECURITY", s,
                                       re.IGNORECASE)) for s in stripped), 1,
                    "the RLS anchor moved")
        ''')


def report(title, body, last, header="*Saved verbatim by the orchestrating hand from a fictional agent's message.*"):
    return f"{header}\n\n{title}\n\n{body}\n\n{last}\n"


def disclosed(original: str, spans: list, role="investigator", number="5000", unit="FX-1", k=None, sha=None) -> str:
    """A disclosed-substitution save in the save tool's form (ruling 320): each of `spans`, invented words standing in
    for a withheld span, replaced by its marker, under the two header lines; `k` and `sha` default to the true ones."""
    body = original
    for sp in spans:
        body = body.replace(sp, f"[withheld under ruling 320: {len(sp)} character{'' if len(sp) == 1 else 's'}]", 1)
    return (f"*Saved from the report of {role} {number} on {unit}; below the next line nothing is added or removed except "
            f"by the markers it counts.*\n*Under ruling 320, {len(spans) if k is None else k} span(s) withheld, each replaced "
            f"by one marker naming how many characters it replaced; the original report's sha256 is "
            f"{sha or landing.sha256(original.encode())}.*\n\n" + body)


#: A writer's fictional report, as the save tool takes one: its heading on line 1; QZALPHA and QZBETA stand for spans.
WRITERS = "# INVESTIGATOR 5000: the fixture's question, saved by disclosure\n\nMeasured QZALPHA once and QZBETA twice.\n\nREPORT-ONLY\n"


def guard_spy(flag):
    """`carry.tree_pii_module` delegating to the tree's real module, whose `non_fictional_pii` also returns a fictional
    kind, "marker", for any text `flag` picks: a stand-in for a person-data shape that only a generated text holds."""
    real = carry.tree_pii_module

    def module(w):
        m = real(w)
        found = m.non_fictional_pii
        spy = type(m)(m.__name__)
        spy.__dict__.update(vars(m))
        spy.non_fictional_pii = lambda t: found(t) + (["marker"] if flag(t) else [])
        return spy
    return module


#: The records lane's basis statement as main's engine wrote it: it states what ruling 279 decides, the basis, and the
#: records paragraph and the Not carried list say what a landing carried (root's engine ruling E9(c); door 7004's A1).
MAINS_RECORDS_STATEMENT = "the code pull request takes two reports, and every other report follows in a records pull request"
#: The fixture basis's statement, in its own words: the Landing-Basis carries it, and never the ruling line's words.
STATEMENT = "the fixture is kept as its own ruling decides"
#: A Codex landing's fictional thread and co-author address: the fixture's main carries them in commits that end with
#: `Codex-Session:` and `Co-Authored-By:`, and the engine reads the address from there. Main's pii.py returns nothing
#: for either (`test_a_codex_manifest_lands_with_its_session_and_the_co_author_mains_history_carries`).
CODEX_THREAD = "codex://threads/00000000-0000-4000-8000-000000000001"
CODEX_ADDR = "codex-bot@example.net"
CODEX_LINE = f"Co-Authored-By: Codex <{CODEX_ADDR}>"
#: Appended to the fixture tree's own packages/spine/pii.py (the engine imports the tree's guard by path): that guard then
#: reads the Codex address's domain as person data, so a test can show which bytes of a Codex landing the guards read.
STRICT_PII = ("\n\n_fictional_only = non_fictional_pii\n\n\ndef non_fictional_pii(text):\n"
              "    return sorted(set(_fictional_only(text)) | ({'email'} if '@example.net' in text.lower() else set()))\n")


class Fixture:
    """main, a unit branch FX-1 and a hand's checkout, built once per class and copied per test."""

    def __init__(self, root: Path):
        self.root = root
        w = root / "work"
        w.mkdir(parents=True)
        git(w, "init", "-q", "-b", "main")
        for rel in ("evals/check_landing.py", "packages/spine/pii.py", "packages/spine/tests/sqltext.py"):
            put(w, rel, (REPO / rel).read_text(encoding="utf-8"))
        for src in sorted((REPO / "tools/landing").glob("*.py")):     # main's engine: the gate's scan reads main's rules
            put(w, f"tools/landing/{src.name}", src.read_text(encoding="utf-8"))
        put(w, "packages/spine/tests/__init__.py", "")
        put(w, "packages/spine/tests/test_fictional_register.py",
            '_COMMIT_TRAILER = {("evidence/", b"landing-bot@example.org")}\n')
        put(w, "tools/session.py", 'SEALED = [\n    "AGENTS.md",\n    "evals/check_pins.py",\n]\n')
        put(w, "tools/door.py", 'MAX_DIFF_BYTES = 800_000\nMANIFEST_PREFIXES = ("evidence/captures/",)\n')
        put(w, "tools/archmap.py", ARCHMAP)
        put(w, "tools/stranger.py", STRANGER)
        put(w, "evals/check_pins.py", PINS)
        put(w, "AGENTS.md", "# the door\n")
        # the gate's leg reaches land.sh only past every check: this stub says so and pushes nothing (door 5146's A7)
        put(w, "scripts/land.sh", "#!/bin/sh\necho \"the fixture's stub land.sh was reached; it pushes nothing\"\nexit 3\n")
        os.chmod(w / "scripts/land.sh", 0o755)
        put(w, ".github/workflows/gates.yml", "name: gates\non:\n  pull_request:\njobs:\n  gates:\n    name: shard "
            "${{ matrix.shard }} of 2\n    strategy:\n      matrix:\n        shard: [1, 2]\n  checker:\n    name: the "
            "deterministic checker\n")
        put(w, "fix_plan.md", "# fix_plan\n\n## Now (top unchecked item = next pass's work)\n\n> **⟢ 2026-10-01 · AN "
            "OLDER BANNER (X-0).** It stays.\n\n- [ ] the next item\n")
        put(w, "session/HANDOFF_LOG.md", "# the log\n\n## 2026-10-01 — an older entry\n\nIt stays.\n")
        put(w, "exchange/CHECKER_CHANGES.md", "# the register\n\n## 1 · 2026-09-01 — the first\n\nBody.\n\n"
            "## 2 · 2026-09-02 — the second\n\nBody.\n")
        put(w, "exchange/RULINGS_2026-09-12.md", filler(262, "## 13. THE AUTHORITY THAT REPLACES IT"))
        put(w, "exchange/STANDING_AUTHORITY.md", filler(143, "**36 · A RULING IS CITABLE ONLY FROM AN ARTIFACT**")
            + filler(15, "**38 · EVIDENCE A LANDING RESTS ON MUST BE RETRIEVABLE**"))
        put(w, "exchange/RULINGS_2026-10-14.md", "# RULINGS\n\n" + "".join(
            f"**{n} — ruling {n} of the fixture.** Selected: **\"Yes\"**.\n\n" for n in (278, 279, 282, 286, 287, 290))
            + "**300 — the fixture's own ruling.** Selected: **\"Land the fixture\"**.\n"
            + "\n**64 — instrument changes, by the fixture.** Selected: **\"Yes\"**.\n"
            + "\n**89 — instrument changes, again.** Selected: **\"Yes\"**.\n"
            + "\n**265. The fixture's delegation, headed by its number and a period.** Selected: **\"Yes\"**.\n"
            + "\n**320 — ruling 320 of the fixture.** Selected: **\"Yes\"**.\n")
        put(w, "db/migrations/0001_a.sql", "CREATE TRIGGER a; ALTER TABLE t ENABLE ALWAYS TRIGGER a;\n"
            "ALTER TABLE t ENABLE ROW LEVEL SECURITY;\n")
        put(w, "db/migrations/0002_b.sql", "-- ENABLE ALWAYS TRIGGER in a comment does not count\n"
            "ALTER TABLE u ENABLE ALWAYS TRIGGER b;\n")
        put(w, "packages/spine/tests/test_migrations.py", migrations_test_file(2))
        put(w, "packages/spine/shared.py", "def top():\n    return 1\n\n\n" + "".join(f"# line {i}\n" for i in range(30))
            + "\n\ndef bottom():\n    return 2\n")
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "base")
        self.base = git(w, "rev-parse", "HEAD")
        # the unit, on its branch: a migration, a module, the register entry, both-sided and tip-only files
        git(w, "checkout", "-q", "-b", "claude/fx1-5002")
        put(w, "db/migrations/0003_c.sql", "-- FIXTURE-1: EVERY FIXTURE IS KEPT.\nALTER TABLE v ENABLE ALWAYS TRIGGER c;\n")
        put(w, "packages/spine/tests/test_migrations.py", migrations_test_file(3))
        put(w, "packages/spine/unit.py", '"""FIXTURE-1 — EVERY FIXTURE IS KEPT, BY THE SCHEMA.\n\n'
            'The fold flips `folded` once and refuses every other write."""\n')
        put(w, "packages/spine/tests/test_fixture_unit.py", "import unittest\n\n\nclass T(unittest.TestCase):\n"
            "    def test_one(self):\n        pass\n\n    def test_two(self):\n        pass\n\n\n"
            "SOURCE = \"\"\"\n    def test_in_a_string(self):\n        pass\n\"\"\"\n")     # a string, no test: counted by the parse
        put(w, "web/src/fixture.test.tsx", "it('one', () => {});\nit.each([1, 2])('a table, %s', () => {});\n")
        s = (w / "packages/spine/shared.py").read_text()
        put(w, "packages/spine/shared.py", s.replace("return 2", "return 2 + 0  # the unit's change"))
        r = (w / "exchange/CHECKER_CHANGES.md").read_text()
        put(w, "exchange/CHECKER_CHANGES.md", r + "\n## 32 (provisional) · 2026-10-14 — the fixture unit's checker move"
            "\n\nThe unit's entry.\n\n## ADDED test_fixture (1 calls)\n")
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "FX-1: the unit\n\nCo-Authored-By: Claude Opus 5.5 <landing-bot@example.org>")
        self.tip = git(w, "rev-parse", "HEAD")
        # a variant that also moves a sealed path
        git(w, "checkout", "-q", "-b", "claude/fx1-sealed")
        put(w, "AGENTS.md", "# the door, moved\n")
        git(w, "commit", "-q", "-am", "moves a sealed path")
        self.sealed_tip = git(w, "rev-parse", "HEAD")
        git(w, "checkout", "-q", "-b", "claude/fx1-sealed-list", self.tip)
        put(w, "tools/session.py", 'SEALED = [\n    "AGENTS.md",\n]\n')
        git(w, "commit", "-q", "-am", "moves the SEALED list itself")
        self.sealed_list_tip = git(w, "rev-parse", "HEAD")
        # a predecessor P on the base, and a unit FX-2 cut onto P; main will land P as one commit
        git(w, "checkout", "-q", "-b", "claude/pred", self.base)
        put(w, "packages/spine/pred.py", "PRED = 1\n")
        r0 = (w / "exchange/CHECKER_CHANGES.md").read_text()
        self.pred_entry = "\n## 32 (provisional) · 2026-10-12 — the predecessor's entry\n\nBody.\n"
        put(w, "exchange/CHECKER_CHANGES.md", r0 + self.pred_entry)
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "PRED: the predecessor")
        self.pred = git(w, "rev-parse", "HEAD")
        git(w, "checkout", "-q", "-b", "claude/fx2-5006")
        put(w, "packages/spine/fx2.py", '"""FIXTURE-2 — CUT ONTO ITS PREDECESSOR."""\n')
        put(w, "exchange/CHECKER_CHANGES.md", r0 + self.pred_entry + "\n## 32 (provisional) · 2026-10-14 — FX-2's entry\n\nBody.\n")
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "FX-2: the unit")
        self.fx2_tip = git(w, "rev-parse", "HEAD")
        # The same functional unit without a checker-register addition; generation must not invent an entry.
        git(w, "checkout", "-q", "-b", "claude/fx1-noentry", self.tip)
        git(w, "checkout", self.base, "--", "exchange/CHECKER_CHANGES.md")
        git(w, "commit", "-q", "-m", "FX-1: functional unit without a register addition")
        self.noentry_tip = git(w, "rev-parse", "HEAD")
        # then main advances: a second unit is merged, adding its own register entry and a module (so the map conflicts)
        git(w, "checkout", "-q", "main")
        put(w, "packages/spine/other.py", "OTHER = 1\n")
        s = (w / "packages/spine/shared.py").read_text()
        put(w, "packages/spine/shared.py", s.replace("return 1", "return 1 + 0  # main's change"))
        r = (w / "exchange/CHECKER_CHANGES.md").read_text()
        put(w, "exchange/CHECKER_CHANGES.md", r + "\n## 32 (provisional) · 2026-10-13 — another unit's entry\n\nBody.\n")
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "land: another unit (#1)")
        put(w, "packages/spine/pred.py", "PRED = 1\n")         # the predecessor lands as one commit
        put(w, "exchange/CHECKER_CHANGES.md", (w / "exchange/CHECKER_CHANGES.md").read_text() + self.pred_entry)
        self.regen(w)
        git(w, "add", "-A")
        git(w, "commit", "-q", "-m", "land: the predecessor — PRED (rulings 300) (#2)")
        self.main = git(w, "rev-parse", "HEAD")
        # no sample hooks and one pack each: the template is copied once per test, so its file count is its cost
        git(root, "clone", "-q", "--template=", "--bare", str(w), "remote.git")
        git(root / "remote.git", "repack", "-a", "-d", "-q")
        git(root, "clone", "-q", "--template=", str(root / "remote.git"), "clone")
        git(root / "clone", "repack", "-a", "-d", "-q")
        git(root / "clone", "config", "remote.origin.url", GH)
        git(root / "clone", "config", f"url.{root / 'remote.git'}.insteadOf", GH)
        self.hand()

    @staticmethod
    def regen(w):
        put(w, "ARCHITECTURE_MAP.md", subprocess.run([sys.executable, w / "tools/archmap.py"], capture_output=True,
                                                     text=True, check=True).stdout)

    def hand(self):
        h = self.root / "hand" / "exchange/session"
        put(h, "DOOR-FX1-a-5001.md", report("# DOOR 5001: the ordinary door on FX-1, first read",
                                            "## BLOCKING\n\n**B1. The fixture's first finding\nwraps onto a second line.**",
                                            "REFUSED", header="*Saved verbatim by the hand; this header was re-cut.*"))
        put(h, "DOOR-FX1-a-r2-5001.md", report("# DOOR 5001, round 2: the ordinary door on FX-1",
                                               "## BLOCKING\n\n**None.**\n\n## Advisory\n\n**A1. A fixture advisory.**",
                                               "SAFE"))
        put(h, "DOOR-FX1-b-r2-5004.md", report("# DOOR 5004, round 2: the second door on FX-1",
                                               "## BLOCKING\n\n**None.**", "SAFE"))
        put(h, "DOOR-FX1-banner-5003.md", report("# DOOR 5003: the banner door on FX-1's package",
                                                 "Read the package.\n\nRead M-FX1-5002-round2-report.md, the final maker's report.",
                                                 "SAFE"))
        put(h, "M-FX1-5002-report.md", report("MAKER 5002: FX-1, the first cut", "Built it.", "Tip, not pushed: abc",
                                              header="*Saved by the hand; the maker read the fixture's re-cut branch.*"))
        put(h, "M-FX1-5002-round2-report.md", report("MAKER 5002, FX-1, round 2: the final cut",
                                                     f"Scratch at {HOME}/Work/x and -Users-fixture-account-Work-y.",
                                                     "Tip, not pushed: def"))
        put(h, "INV-FX1-5000.md", report("INVESTIGATOR 5000: the fixture's question, " + "asked at length " * 15,
                                         "Measured.", "REPORT-ONLY"))

    def manifest(self, root, **over):
        h = root / "hand"
        pin = lambda rel: {"path": rel, "sha256": landing.sha256((h / rel).read_bytes()),
                           "last": landing.last_line((h / rel).read_text())}
        x = "exchange/session/"
        m = {
            "unit": {"id": "FX-1", "title": "every fixture is kept by the schema",
                     "branch": "claude/fx1-5002", "tip": self.tip, "base": self.base, "rulings": "300"},
            "merge": {"mechanics": "merge", "file": [
                {"path": "exchange/CHECKER_CHANGES.md", "strategy": "register-append", "hunks": 1},
                {"path": "ARCHITECTURE_MAP.md", "strategy": "regenerate-map"},
                {"path": "packages/spine/shared.py", "strategy": "line-for-line"}]},
            "basis": {"kind": "founder", "date": "2026-10-14", "ruling": 300, "cite": "exchange/RULINGS_2026-10-14.md:15",
                      "statement": STATEMENT, "gloss": "the fixture lands",
                      "session": "https://claude.ai/code/session_fixture", "co_author": "Claude Fable 5.1"},
            "records": {"door_tag": "FX1", "globs": [x + "*FX1*"], "final_maker": pin(x + "M-FX1-5002-round2-report.md"),
                        "lane": [pin(x + n) for n in ("DOOR-FX1-a-5001.md", "DOOR-FX1-a-r2-5001.md",
                                                      "DOOR-FX1-b-r2-5004.md", "M-FX1-5002-report.md", "INV-FX1-5000.md")],
                        "not_carried": []},
            "substance": {"what_it_is": "Its module opens: \"FIXTURE-1 — EVERY FIXTURE IS KEPT, BY THE SCHEMA.\" "
                                        "The fold flips `folded` once.",
                          "what_it_does_not_do": "- it does not close the fixture's ceiling;",
                          "what_does_not_change": "No real wire.",
                          "revert": "the fold and its checker changes"},
            "decisions": [{"door": 5001, "round": 2, "id": "A1", "disposition": "left, as named",
                           "cite": "exchange/RULINGS_2026-10-14.md:15"}],
            "basis_cites": [{"file": "exchange/RULINGS_2026-10-14.md", "line": 15, "opening": "**300 — ",
                             "what": "the fixture's own"}],
        }
        for k, v in over.items():
            sect, _, key = k.partition("__")
            if key:
                m[sect][key] = v
            else:
                m[sect] = v
        return m


def toml(m) -> str:
    """The manifest dict as TOML — the subset the engine reads, written by hand (stdlib has no writer)."""
    def val(v):
        if isinstance(v, str):
            return json.dumps(v, ensure_ascii=False)
        if isinstance(v, bool):
            return "true" if v else "false"
        if isinstance(v, (int, float)):
            return str(v)
        if isinstance(v, list):
            return "[" + ", ".join(val(x) for x in v) + "]"
        if isinstance(v, dict):
            return "{" + ", ".join(f"{json.dumps(k)} = {val(x)}" for k, x in v.items()) + "}"
        raise TypeError(v)
    out = []
    cites = m.pop("basis_cites", [])
    for sect in ("unit", "deps", "merge", "basis", "records", "substance"):
        if sect not in m:
            continue
        out.append(f"[{sect}]")
        for k, v in m[sect].items():
            if sect == "merge" and k == "file":
                continue
            out.append(f"{k} = {val(v)}")
        if sect == "merge":
            for f in m["merge"].get("file", []):
                out.append("[[merge.file]]")
                out += [f"{k} = {val(v)}" for k, v in f.items()]
        if sect == "basis":
            for c_ in cites:
                out.append("[[basis.cites]]")
                out += [f"{k} = {val(v)}" for k, v in c_.items()]
    for d in m.get("decisions", []):
        out.append("[[decisions]]")
        out += [f"{k} = {val(v)}" for k, v in d.items()]
    return "\n".join(out) + "\n"


def saves_lane(lane, code=(), records=(), part2=()):
    """The dry run's lane with saves under ruling 320 (engine follow-up 2, S2): the code lane's reports given `code`'s
    withheld counts in order, the first records part's given `records`', and, for each of `part2`'s, a copy of that
    part's last report as a save in a second part. A count of 0 leaves a report as it is."""
    sv = lambda r, k: {**r, "withheld": k, "orig": "ab" * 31 + f"{k:02x}"} if k else r
    cd = [sv(r, k) for r, k in zip(lane["code"], [*code, *[0] * len(lane["code"])])]
    p1 = [sv(r, k) for r, k in zip(lane["parts"][0], [*records, *[0] * len(lane["parts"][0])])]
    p2 = [{**sv(lane["parts"][0][-1], k), "rel": f"exchange/session/INV-FX1-50{20 + i}.md", "name": f"INV-FX1-50{20 + i}.md",
           "agent": f"50{20 + i}"} for i, k in enumerate(part2)]
    parts = [p1, *lane["parts"][1:], *([p2] if p2 else [])]
    return {**lane, "code": cd, "records": [r for p in parts for r in p], "parts": parts}


def refused_maker_lane(lane, heading, b):
    """The dry run's lane with maker 5015's report carried in records part 1, ending REFUSED with `heading` and B headings
    `b` (engine follow-up 2, round 2, E4c: the banner quotes either)."""
    mk = {**lane["records"][-1], "rel": "exchange/session/M-FX1-5015-report.md", "name": "M-FX1-5015-report.md",
          "kind": "maker", "agent": "5015", "round": None, "heading": heading, "last": "REFUSED", "b": b}
    return {**lane, "records": lane["records"] + [mk], "parts": [lane["parts"][0] + [mk], *lane["parts"][1:]]}


#: A carried door report's last line as the real case gives it: the ending of door 9010's preliminary refusal on F-1, the
#: bytes between `": ` and ` — ` in its bullet of pull request 399's commit message (its count, 122, is a report's word).
ENDING_399 = ("Read-only evidence in `units/9000/red-capability/results.jsonl` shows the new negative module "
              "red on old main (exit 1), and baseline `test_deflection_channel` green on Python 3.12 and 3.14. "
              "Baseline `test_api` was interrupted by the gate on both interpreters. "
              "`units/9000/baseline-web.log` reports three web files and 122 tests passed before this diff. No "
              "post-change targeted test results were available to this checker at the snapshot. No scan is "
              "claimed here. Re-review of this finding and green results is owed before final verdict.")


def ending_lane(lane, name, last):
    """The dry run's lane with the carried report `name` ending in `last` (one object per report, as the lane holds it)."""
    new = {id(r): ({**r, "last": last} if r["name"] == name else r) for r in lane["code"] + lane["records"]}
    return {**lane, "code": [new[id(r)] for r in lane["code"]], "records": [new[id(r)] for r in lane["records"]],
            "parts": [[new[id(r)] for r in p] for p in lane["parts"]]}


#: Round 2's words (E4a, E4b), asserted literally where a population holds a save.
SAVES_WORDS = ("; in a save marking withheld spans, each span its header counts was, as the header states, replaced by a "
               "marker naming how many characters it replaced before the hand saved the file, and the engine never compares "
               "a save with its original")
README_320 = ("A file whose first two lines, or whose two lines after ruling 287's header line and an empty line, are a save's "
              "header (ruling 320, ")
MARKER_CLAUSE = "A marker in a quoted heading stands where a span was withheld."
#: Round 3's words (G1, G2): the README head where its rows hold a save, the head with none (byte-equal to round 2's),
#: and the ruling-320 sentence's clause on the header's first line.
README_HEAD_SAVE = ("never typed, but a save's last two cells are read from its header: its count of spans withheld, which the "
                    "engine checks equals the number of markers in the file, and the writer's report's sha256, as the header "
                    "states it; and no row copies a report's words.*")
README_HEAD_PLAIN = "measured on the carried file, never typed, and no row copies a report's words.*"
README_320_FIRST_LINE = ("and the header's first line states that below its second line nothing is added or removed except by the "
                         "markers that line counts. The engine never compares a save with its original.")
#: G3: a REFUSED report's heading whose 240-character cut falls inside a marker (door 7041's probe's shape).
CUT_MARK_HEADING = ("MAKER 5015: FX-1, " + "a quiet fold " * 17)[:220] + "[withheld under ruling 320: 7 characters] and the rest"


# ---- ruling 241 over the engine's own words (engine follow-up, item a) ----------------------------------
def every_text(c, f, lane) -> dict:
    """Every text the engine generates, rendered from a dry run's measured inputs (`c` is copied, never mutated): the
    message, banner, log entry and the code lane's READMEs; each records README kind, the records entry and the records
    message with both size lines; and the branches of door_count, refusal_sentence, lane_counts, not_carried and
    redaction_sentence: nothing held, held, held and refused, a bare refusal, each singular and plural, banner and
    message forms, and the advisories' head with a held row."""
    import copy
    out = {}

    def bare_lane(names_):
        """The lane with each named report's B headings dropped, the part lists rebuilt on the new rows (`where` reads
        identity)."""
        swap = {id(r): {**r, "b": []} for r in lane["code"] + lane["records"] if r["name"] in names_}
        get = lambda r: swap.get(id(r), r)
        return {**lane, "code": [get(r) for r in lane["code"]], "records": [get(r) for r in lane["records"]],
                "parts": [[get(r) for r in p] for p in lane["parts"]]}

    doors = [r for r in lane["code"] + lane["records"] if r["kind"] == "door"]
    refused = [r["name"] for r in doors if r["last"] == "REFUSED"]
    held1, held2 = ["DOOR-FX1-c-5007.md"], ["DOOR-FX1-c-5007.md", "M-FX1-5008-report.md"]
    variants = {"none": ([], [], [], lane), "held-one": (held1, [], [], lane),
                "held-two-refused-one": (held2, held1, [], lane), "held-refused-two": (held2 + ["DOOR-FX1-d-5009.md"],
                                                                                   [held1[0], "DOOR-FX1-d-5009.md"], [], lane),
                "bare-one": ([], [], refused[:1], bare_lane(refused[:1])),
                "bare-two": ([], [], [d["name"] for d in doors[:2]], bare_lane([d["name"] for d in doors[:2]])),
                "held-and-bare": (held1, held1, refused[:1], bare_lane(refused[:1]))}
    adv = {"none": None, "held-one": ["held"], "held-two-refused-one": ["carried", "held"],
           "held-refused-two": ["held", "held"]}
    for v, (held, held_refused, bare, ln) in variants.items():
        cc = copy.copy(c)
        cc.m = copy.deepcopy(c.m)
        cc.m["records"]["not_carried"] = [{"path": "exchange/session/" + n, "why": "held for the fixture's founder"} for n in held]
        ds = by = texts.by_agent(r for r in ln["code"] + ln["records"] if r["kind"] == "door")
        for doors_ in ([by] if v != "none" else [by, by[:1]]):
            fx = {"doors": doors_, "held": held, "held_doors": [n for n in held if n.startswith("DOOR-")],
                  "held_refused": held_refused, "bare": [n for n in bare], "others": []}
            rows = []
            for kind in adv.get(v) or []:
                rows.append(f"- door 5001's round-2 \"**A1. A fixture advisory.**\": left, as named" if kind == "carried"
                            else f"- door 5007's round-1 A1: left, as named; {texts.HELD}")
            patches = [mock.patch.object(texts, "record_facts", lambda c_, l_, fx=fx: fx), mock.patch.object(carry, "home", lambda: HOME)]
            if rows:
                patches.append(mock.patch.object(texts, "advisories", lambda c_, l_, rows=rows: rows))
            with contextlib.ExitStack() as stack:
                for p in patches:
                    stack.enter_context(p)
                tag = f"{v}{'' if doors_ is ds else '-one-door'}"
                for name, text in texts.generate(cc, f, ln).items():
                    out[f"{tag}/{name}"] = text
                out[f"{tag}/door_count-banner"] = texts.door_count(fx, banner=True)
                out[f"{tag}/refusal_sentence"] = texts.refusal_sentence(cc, ln)
                out[f"{tag}/not_carried"] = texts.not_carried(cc)
    # 7003's B1, through the real `record_facts`: carried reports that are not a door's and end REFUSED, an independent
    # review's and a maker's with no B heading and an investigator's with one in each form, beside the doors' refusal
    base = lane["records"][-1]
    others = [{**base, "rel": "exchange/session/" + n, "name": n, "kind": k, "agent": a, "round": None, "heading": h,
               "last": "REFUSED", "b": b} for n, k, a, h, b in (
        ("REVIEW-FX1-5014.md", "reviewer", "5014", "Worker5014 — independent review of FX-1. Built none of the candidate.", []),
        ("M-FX1-5015-report.md", "maker", "5015", "MAKER 5015: FX-1, a cut it would not stand behind", []),
        ("INV-FX1-5016.md", "investigator", "5016", "INVESTIGATOR 5016: the fixture's second question",
         ["**B1. The fold's quiet flag, first.**", "**B2 — BLOCKING. The fold's quiet flag, again in the CI form.**"]))]
    bl = bare_lane(refused[:1])
    for tag, ln in (("others", {**lane, "records": lane["records"] + others, "parts": [lane["parts"][0] + others, *lane["parts"][1:]]}),
                    ("others-bare", {**bl, "records": bl["records"] + others[:1], "parts": [bl["parts"][0] + others[:1], *bl["parts"][1:]]})):
        with mock.patch.object(carry, "home", lambda: HOME):
            for name, text in texts.generate(c, f, ln).items():
                out[f"{tag}/{name}"] = text
            out[f"{tag}/door_count-banner"] = texts.door_count(texts.record_facts(c, ln), banner=True)
            out[f"{tag}/refusal_sentence"] = texts.refusal_sentence(c, ln)
    # door 7004's A4: the no-refusal clause, on a lane where no carried report ends REFUSED, through the real
    # `record_facts`; and the carried-file header of a report the redaction changed
    calm = {id(r): {**r, "last": "SAFE", "b": []} for r in lane["code"] + lane["records"] if r["last"] == "REFUSED"}
    keep = lambda r: calm.get(id(r), r)
    ln = {**lane, "code": [keep(r) for r in lane["code"]], "records": [keep(r) for r in lane["records"]],
          "parts": [[keep(r) for r in p] for p in lane["parts"]]}
    with mock.patch.object(carry, "home", lambda: HOME):
        for name, text in texts.generate(c, f, ln).items():
            out[f"no-refusal/{name}"] = text
        out["no-refusal/refusal_sentence"] = texts.refusal_sentence(c, ln)
        out["carried-header"] = carry.carried_bytes(next(r for r in lane["code"] + lane["records"] if r["subs"])).split("\n\n")[0]
    with mock.patch.object(carry, "home", lambda: HOME):
        for k in range(1, len(lane["parts"]) + 1):
            out[f"records-{k}/entry"] = texts.records_entry(c, lane, k)
            for case, size in (("under", 1000), ("one-file", lane["limit"] + 1), ("remainder", lane["cap"] + 1)):
                out[f"records-{k}/message-{case}"] = texts.records_message(c, lane, k, carry.size_line(size, lane, 1))
            for g in ("door", "reviewer", "maker"):
                rows = [r for r in lane["parts"][k - 1] if carry.group(r) == g] or [{**lane["parts"][k - 1][0], "kind": g}]
                out[f"records-{k}/README-{g}s"] = carry.readme(c, rows, g, part=k, lane=lane)
    for n, subs in (("none", []), ("one", [1]), ("two", [1, 2])):
        out[f"redaction-{n}"] = texts.redaction_sentence({"code": [], "records": [{"subs": s} for s in subs]})
    # engine follow-up 2 (S2): the substitution sentence with 0, 1 and 2 saves in the code lane, the records lane and a
    # second part, at each of its sites; a README with a save's row; a save's header as carried, with and without
    # ruling 287's line
    with mock.patch.object(carry, "home", lambda: HOME):
        for tag, kw in (("saves-code-one", {"code": [0, 2]}), ("saves-code-two", {"code": [1, 3]}),
                        ("saves-records-one", {"records": [2]}), ("saves-records-two", {"records": [1, 3]}),
                        ("saves-part2-one", {"part2": [1]}), ("saves-part2-two", {"records": [1], "part2": [2, 2]})):
            ln = saves_lane(lane, **kw)
            for name, text in texts.generate(c, f, ln).items():
                out[f"{tag}/{name}"] = text
            for k in range(1, len(ln["parts"]) + 1):
                out[f"{tag}/records-{k}/entry"] = texts.records_entry(c, ln, k)
                out[f"{tag}/records-{k}/message"] = texts.records_message(c, ln, k, carry.size_line(1000, ln, 1))
                for g in ("door", "maker"):
                    rows = [r for r in ln["parts"][k - 1] if carry.group(r) == g]
                    if rows:
                        out[f"{tag}/records-{k}/README-{g}s"] = carry.readme(c, rows, g, part=k, lane=ln)
        base = lane["records"][-1]
        save = disclosed(WRITERS, ["QZALPHA", "QZBETA"])
        out["save-header"] = "\n".join(carry.carried_bytes({**base, "body": save, "subs": 0}).split("\n")[:2])
        out["save-header-287"] = "\n".join(carry.carried_bytes({**base, "body": save, "subs": 1}).split("\n")[:4])
        # round 2: the README of a part whose save is also `<HOME>`-redacted (E4b); the banner quoting a marker in a
        # REFUSED report's heading and in a B heading (E4c)
        ln = saves_lane(lane, records=[2])
        sv = next(r for r in ln["parts"][0] if r["withheld"])
        out["saves-home/README"] = carry.readme(c, [{**r, "subs": 1} if r is sv else r for r in ln["parts"][0]
                                                    if carry.group(r) == carry.group(sv)], carry.group(sv), part=1, lane=ln)
        mark = "[withheld under ruling 320: 7 characters]"
        for tag, h, b in (("banner-marker-heading", f"MAKER 5015: FX-1, a cut {mark}", []),
                          ("banner-marker-b", "MAKER 5015: FX-1, a cut", [f"**B1. The fold's {mark} flag.**"]),
                          ("banner-marker-cut", CUT_MARK_HEADING, [])):      # round 3, G3: the cut falls inside the marker
            out[f"{tag}/banner"] = texts.banner_text(c, f, refused_maker_lane(lane, h, b))
    # The basis forms the standard fixture does not take: a founder basis citing ruling 64 by number and its line on
    # main, as a rulings file in the tree also cites it (so the citation's run exists), landed under a delegation with
    # its own cites; and the unattended basis, with checker moves. Every other citation form is in the texts above.
    for tag, basis in (("cite-64", {"ruling": 64, "cite": "exchange/RULINGS_2026-09-24.md:78",
                                     "under": "the fixture's standing leave",
                                     "under_cites": ["exchange/RULINGS_2026-10-14.md:15"]}),
                       ("unattended", {"kind": "unattended"})):
        cc = copy.copy(c)
        cc.m = copy.deepcopy(c.m)
        cc.m["basis"].update(basis)
        if tag == "unattended":         # and the checker moves' labels, in the message, the banner and the entry
            cc.m["substance"]["checker_moves"] = "- the fixture's anchor moves with its new trigger;"
        if tag == "cite-64":
            cc.m["basis"]["cites"].append({"file": "exchange/RULINGS_2026-09-24.md", "line": 78, "_ruling": 64,
                                           "what": "the fixture's second cite"})
        with mock.patch.object(carry, "home", lambda: HOME):
            for name, text in texts.generate(cc, f, lane).items():
                out[f"{tag}/{name}"] = text
    return out


#: The shapes a run of the engine's words may match a rulings file in and stay: one citation, path, hex id, session URL
#: or code identifier, or "ruling N", or a ruling cited by its number and its parenthesised .md path and line.
_STRIP = "()[]{}<>,.;:'\"`*"
#: Ruling 241 (exchange/RULINGS_2026-10-11.md:29) bars the founder's words, not a pointer to them: a span that is
#: wholly a ruling's number, with or without the word "ruling" before it, then its .md file and line in parentheses,
#: names where a ruling sits on main and carries none of its words. The whole whitespace-bounded span must match, so
#: a sentence that only starts with "ruling N" or only ends in a parenthesised path is still screened.
_CITATION = re.compile(r"(?i)(rulings? )?\d+(\([a-z]\))? \((exchange/)?[\w.-]+\.md(:\d+(-\d+)?)?\)?[.,;:)]*")
#: The trailer lines a checker on main parses word for word: evals/check_landing.py:246-248 (the session trailer by
#: shape, the co-author trailer by its key). The Landing-Basis is parsed by its key and its prefix only
#: (evals/check_landing.py:241, BASIS_FORMS), so that prefix is set aside and the statement after it, the engine's own
#: words, is screened.
_PARSED_TRAILER = re.compile(r"^(?:Co-Authored-By|Claude-Session): ")
_PARSED_BASIS = re.compile(r"^Landing-Basis: (?:founder \d{4}-\d{2}-\d{2}|unattended)")


def _excused(span: str, hit: str) -> bool:
    if not re.search(r"[A-Za-z0-9]", hit):       # no word at all: a markdown table's rule line (the instrument's own skip)
        return True
    toks = span.split(" ")
    if len(toks) > 1:
        return bool(re.fullmatch(r"(?i)rulings? \d+[.,;:)]?", span) or _CITATION.fullmatch(span))
    t = toks[0].strip(_STRIP)
    return bool("claude.ai/code/session_" in t or re.fullmatch(r"[0-9a-f]{7,64}", t)
                or re.fullmatch(r"(exchange/)?RULINGS_[\w.-]*(\.md)?(:\d+(-\d+)?)?", t) or re.fullmatch(r"[\w./-]*:\d+(-\d+)?", t)
                or re.search(r"[\w.-]+/[\w./-]+", t) or re.search(r"\.(md|py|json|jsonl|sql)$", t)
                or (" " not in hit and ("_" in toks[0] or "(" in toks[0])))


def r241_runs(texts_: dict, lane, root=REPO, width=24) -> list:
    """Each maximal run of the engine's own words (`texts.unquoted`, each line whitespace-normalized, the lines joined by
    one space, as the instrument the hand screens with joins them) that one of the tree's rulings files also holds, as
    (text name, line, length): never the span. The corpus is `exchange/*RULINGS*` at the top level only (no walled
    subtree is walked). The founder's files outside the tree are beyond it, so the instrument the hand screens with
    stays the screen of record for the same texts. Memory stays small: the windows of the rendered texts form the set,
    and each corpus file is scanned against it."""
    rows_of, idx = {}, {}
    for name, text in texts_.items():
        rows = [(i, _PARSED_BASIS.sub("", " ".join(ln.split())).strip())
                for i, ln in enumerate(texts.unquoted(text, lane).split("\n"), 1)]
        rows = [(i, s) for i, s in rows if s and not _PARSED_TRAILER.match(s)]
        n, starts = "", []
        for i, s in rows:
            starts.append((len(n) + (1 if n else 0), i))
            n += (" " if n else "") + s
        rows_of[name] = (n, starts)
        for p in range(len(n) - width + 1):
            idx.setdefault(n[p:p + width], []).append((name, p))
    found = set()
    for path in sorted((root / "exchange").glob("*RULINGS*")):
        if path.is_file():
            d = " ".join(path.read_text(encoding="utf-8").split())
            found.update(w for w in (d[p:p + width] for p in range(len(d) - width + 1)) if w in idx)
    cover = {}
    for w in found:
        for name, p in idx[w]:
            cover.setdefault(name, set()).update(range(p, p + width))
    out = []
    for name, ps in sorted(cover.items()):
        n, starts = rows_of[name]
        ps = sorted(ps)
        runs, a = [], ps[0]
        for x, y in zip(ps, ps[1:] + [None]):
            if y != x + 1:
                runs.append((a, x + 1))
                a = y
        for a, b in runs:
            hit = n[a:b].strip()
            a2 = a + len(n[a:b]) - len(n[a:b].lstrip())
            x0, y0 = n.rfind(" ", 0, a2) + 1, n.find(" ", a2 + len(hit))
            if not _excused(n[x0:len(n) if y0 < 0 else y0], hit):
                out.append((name, max(i for s, i in starts if s <= a2), b - a))
    return out


class LandingEngine(unittest.TestCase):
    """The engine end to end on the fixture, then one tampered fixture per refusal."""

    @classmethod
    def setUpClass(cls):
        # no git process of this module or of the engine under test may reach a network: file transport only
        cls.no_network = mock.patch.dict(os.environ, {"GIT_ALLOW_PROTOCOL": "file", "GIT_CONFIG_NOSYSTEM": "1",
                                                      "GIT_CONFIG_GLOBAL": os.devnull})
        cls.no_network.start()
        cls.tmp = Path(tempfile.mkdtemp(prefix="landing-engine-test."))
        cls.fx = Fixture(cls.tmp / "template")

    @classmethod
    def dried(cls):
        """The class's one dry run on the standard fixture, made on first use and kept: the tests of `run` start from a
        copy of it. Made lazily, so a sabotage that breaks the dry turns each test that needs it red by its own
        assertion, never the class's setUp (door 5146's round-2 A4)."""
        if not hasattr(cls, "_dried"):
            t = cls("test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated")
            t.setUp(src="template", dst=cls.tmp / "dried")
            # Keep the successful dry's measured context, facts and real lane for scope-only generator cases.
            with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
                cls._dried = t.engine("dry")
            if cls._dried[0] == 0:
                cls._message_inputs = generated.call_args_list[0].args
        return cls._dried

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp, ignore_errors=True)
        cls.no_network.stop()

    def setUp(self, src="template", dst=None):
        if src == "dried":
            rc, out = self.dried()
            self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
            self.dried_out, self.dried_pkg = out, next(ln.split()[1] for ln in out.split("\n") if ln.startswith("PACKAGE "))
        self.root = dst or Path(tempfile.mkdtemp(dir=self.tmp)) / "fx"
        shutil.copytree(self.tmp / src, self.root, symlinks=True, ignore=lambda d, n: ["work"] if d == str(self.tmp / src) else [])
        self.clone = self.root / "clone"
        cfg = self.clone / ".git/config"                 # the copy's rewrite points at its own bare remote (no git call)
        cfg.write_text(cfg.read_text().replace(f'[url "{self.tmp / src / "remote.git"}"]', f'[url "{self.root / "remote.git"}"]'))
        self.fresh_manifest()

    def fresh_manifest(self):
        self.m = self.fx.manifest(self.root)
        self.m["records"]["signing_door"] = {"path": "exchange/session/DOOR-FX1-banner-5003.md"}
        self.m["deps"] = {}

    # ---- the driver ------------------------------------------------------------------------------
    def engine(self, cmd, m=None, today=TODAY, extra=(), mpath=None):
        mp = Path(mpath) if mpath else self.root / "fx.toml"
        mp.parent.mkdir(parents=True, exist_ok=True)
        mp.write_text(toml(json.loads(json.dumps(m or self.m))), encoding="utf-8")
        out = io.StringIO()
        committed = getattr(self, "committed", None)
        real_read = getattr(checks, "committed_manifest", None)      # absent before the binding: the red runs

        def copy(c, rel):
            """The committed manifest the binding reads (checks.bound): the fixture commits the bytes it passes (the
            file of that name beside --manifest), unless a test sets `self.committed` ("real": git's own read)."""
            if committed == "real":
                return real_read(c, rel)
            p = mp.parent / Path(rel).name
            return p.read_text(encoding="utf-8") if p.is_file() else None
        with mock.patch.object(carry, "home", lambda: HOME), mock.patch.object(cli, "today", lambda: today), \
                mock.patch.object(checks, "committed_manifest", copy, create=True), contextlib.redirect_stdout(out):
            rc = cli.main([cmd, "--manifest", str(mp), "--clone", str(self.clone),
                           "--hand", str(self.root / "hand"), *(["--out", str(self.root / "out")] if cmd != "check" else []),
                           *extra])
        return rc, out.getvalue()

    def refuses(self, cmd, fragment, m=None, **kw):
        rc, out = self.engine(cmd, m, **kw)
        lines = [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")]
        self.assertEqual(rc, 1, out[-600:])
        self.assertEqual(len(lines), 1, out[-600:])
        self.assertIn(fragment, lines[0])
        return lines[0]

    def passes(self, cmd, m=None, **kw):
        rc, out = self.engine(cmd, m, **kw)
        self.assertEqual(rc, 0, out[-1200:])
        return out

    def real_origin(self):
        """A real run's origin: the GitHub URL with no rewrite; its two network reads answered locally."""
        if f'[url "{self.root / "remote.git"}"]' in (self.clone / ".git/config").read_text():   # once per test
            git(self.clone, "config", "--remove-section", f"url.{self.root / 'remote.git'}")
        head = lambda d: git(d, "rev-parse", "HEAD")
        return [mock.patch.object(checks, "remote_main", head), mock.patch.object(checks, "open_prs", lambda d: 0)]

    def main_moves(self, rel, text, msg="main moves"):
        put(self.clone, rel, text)
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-m", msg)
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")

    def pin_hand(self):
        self.m["records"] = {**self.fx.manifest(self.root)["records"], "signing_door": self.m["records"]["signing_door"]}

    def assert_code_reversal(self, msg, *, entry=True, migration=True):
        """A functional reversal must leave its proof and append an accountable correction."""
        paragraphs = [p for p in msg.split("\n\n") if p.startswith("Reversal:")]
        self.assertEqual(len(paragraphs), 1, "the generated message needs a lawful reversal path")
        rev = paragraphs[0]
        self.assertRegex(rev, r"reviewed reversal PR.*coupled functional, product and checker changes together")
        self.assertRegex(rev, r"Preserve.*carried reports.*README.*banner history.*session-log history")
        self.assertRegex(rev, r"dated reversal account pointing back to the original landing")
        self.assertRegex(rev, r"its scope, its reason, its authority and the independent review behind it")
        self.assertNotIn("git revert", rev, "a whole-commit revert would also remove historical proof")
        if entry:
            self.assertRegex(rev, r"Preserve the historical register entry 5 and its landing note")
            self.assertIn("and its register entry", rev, "the account must identify the preserved entry")
        else:
            self.assertIn("This landing adds no register entry", rev)
            self.assertNotRegex(rev, r"historical register entry \d+|and its register entry")
            self.assertIn("retain existing register history", rev)
        if migration:
            self.assertRegex(rev, r"necessary migration effects.*same PR")
            self.assertRegex(rev, r"migration files are immutable.*forward migration")
            self.assertNotRegex(rev, r"delete (?:the |its )?migration|rewrite (?:the |its )?migration")
        return rev

    def assert_records_correction(self, msg, part):
        """A records-only correction retains both the earlier evidence and its log."""
        paragraphs = [p for p in msg.split("\n\n") if p.startswith("Correction:")]
        self.assertEqual(len(paragraphs), 1, "the generated records message needs an additive correction path")
        correction = paragraphs[0]
        self.assertIn(f"part {part}", correction)
        self.assertRegex(correction, r"dated correction or a superseding record.*points back to this records landing")
        self.assertRegex(correction, r"names the reports it touches")
        self.assertRegex(correction, r"Keep the original reports.*README.*session-log history")
        self.assertRegex(correction, r"its scope, its reason, its authority and the independent review behind it")
        self.assertNotRegex(correction, r"git revert|takes .*out whole|nothing else")

    def test_a_functional_landing_without_a_register_addition_has_a_lawful_reversal(self):
        self.m["unit"].update(branch="claude/fx1-noentry", tip=self.fx.noentry_tip)
        self.m["merge"]["file"] = [f for f in self.m["merge"]["file"] if f["path"] != "exchange/CHECKER_CHANGES.md"]
        self.passes("dry")
        self.assert_code_reversal((self.root / "out/land-msg.txt").read_text(), entry=False)

    def test_the_supplied_unit_reversal_scopes_keep_functional_dependencies_and_preserve_proof(self):
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs      # actual first generate call: measured facts and non-placeholder lane
        for unit, kept in (("staging-1", ("migration effects", "checker moves", "re-shaped cleanups", "class", "probe")),):
            with self.subTest(unit=unit):
                with (REPO / f"tools/landing/manifests/{unit}.toml").open("rb") as stream:
                    scope = tomllib.load(stream)["substance"]["revert"]
                for phrase in kept:
                    self.assertIn(phrase, scope)
                self.assertNotIn("register entry", scope, "historical registration is not a functional reversal target")
                # Only the supplied words change; retain their field guards, then use the actual generator.
                # The existing end-to-end test covers dry/run packaging of this same measured fixture.
                with mock.patch.object(carry, "home", lambda: HOME), mock.patch.dict(c.m["substance"], {"revert": scope}):
                    checks.substance(c)
                    msg = texts.generate(c, f, lane)["land-msg.txt"]
                rev = self.assert_code_reversal(msg)
                self.assertIn(scope, rev, "the supplied scope must reach the generated message")

    def test_the_reversal_names_only_the_change_classes_the_unit_has(self):
        """6332 A1: on the engine's own manifest and changed paths (a tool, its test module and the map; its checker
        moves "none"), the reversal names functional changes only, never product or checker changes it does not have."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        with (REPO / "tools/landing/manifests/landing-engine.toml").open("rb") as stream:
            sub = tomllib.load(stream)["substance"]
        own = [(p.relative_to(REPO).as_posix(), "A", 1, 0) for p in sorted((REPO / "tools/landing").rglob("*"))
               if p.is_file() and "__pycache__" not in p.parts]
        own += [("packages/spine/tests/test_landing_engine.py", "A", 1, 0), ("ARCHITECTURE_MAP.md", "M", 1, 1)]
        with mock.patch.object(carry, "home", lambda: HOME), \
                mock.patch.dict(c.m["substance"], {"checker_moves": sub["checker_moves"], "revert": sub["revert"]}):
            msg = texts.generate(c, {**f, "numstat": own}, lane)["land-msg.txt"]
        rev = next(p for p in msg.split("\n\n") if p.startswith("Reversal:"))
        self.assertIn("reversing the coupled functional changes together", rev)
        self.assertNotRegex(rev, r"product|checker changes")

    def test_the_engines_own_manifest_loads_and_enters_its_register_entry(self):
        """6332 A3 and A5: the engine's own manifest passes `manifest.load`, and its register-append row lands the engine's
        own entry, which the register on its branch holds (`exchange/CHECKER_CHANGES.md:3`: entered before it merges)."""
        m = manifest.load(REPO / "tools/landing/manifests/landing-engine.toml")
        rows = [f for f in m["merge"]["file"] if f["path"] == "exchange/CHECKER_CHANGES.md"]
        self.assertEqual([f["strategy"] for f in rows], ["register-append"])
        reg = (REPO / "exchange/CHECKER_CHANGES.md").read_text(encoding="utf-8")
        self.assertRegex(reg, r"(?m)^## \d+ \(provisional[^)]*\) · \d{4}-\d{2}-\d{2} — the landing engine: ")
        # 6342 A5: what does not change names the files the unit changes beyond its own package and test module
        for path in ("exchange/CHECKER_CHANGES.md", "tools/landing/CATALOGUE_MAP.md", "ARCHITECTURE_MAP.md"):
            self.assertIn(path, m["substance"]["what_does_not_change"])

    def test_every_network_read_the_engine_makes_is_named_in_its_manifest(self):
        """6455 B1: the manifest's `what_it_does_not_do` enters the code landing's message and banner, both append-only,
        so every network command the engine's own source runs is named there. The population, read by `ast` from
        tools/landing/*.py: each argv given as a list literal to `run` or `subprocess.run`, or as the arguments of the
        `git` / `gitrc` helpers, whose program is `gh`, or whose git subcommand reaches a remote (`ls-remote` without
        `--get-url`, `fetch`, `pull`, `push`, a `clone` that is not `--shared`). Its words: `gh` and the literal words
        after it up to the first flag or computed value; `git` and the subcommand. A `run` or `subprocess.run` call whose
        argv is not a list literal, or whose list's first element (the program) is not a string literal, cannot be read,
        so it fails the test unless `allow` names it, by file and enclosing function, with the reason its argv is read
        elsewhere (door 6531's A1; door 7004's A6)."""
        import ast
        remote = {"ls-remote", "fetch", "pull", "push", "clone"}
        allow = {("__init__.py", "run"): "the wrapper itself: it turns each caller's argv into strings, and every caller "
                                         "writes its argv as a list literal, which this test reads at the caller",
                 ("gate.py", "gate"): "its program is the merged tree's own scripts/land.sh, which pushes and opens the "
                                      "pull request, as the manifest's what_it_does_not_do names it"}
        found, opaque, used = {}, [], set()
        for src in sorted((REPO / "tools/landing").glob("*.py")):
            tree = ast.parse(src.read_text(encoding="utf-8"))
            inside = {}                  # each node's innermost enclosing function (ast.walk visits outer ones first)
            for fdef in ast.walk(tree):
                if isinstance(fdef, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    inside.update((id(n), fdef.name) for n in ast.walk(fdef))
            for node in ast.walk(tree):
                if not isinstance(node, ast.Call):
                    continue
                fn = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
                if fn == "run" and node.args and isinstance(node.args[0], ast.List) and node.args[0].elts \
                        and isinstance(node.args[0].elts[0], ast.Constant) and isinstance(node.args[0].elts[0].value, str):
                    argv = node.args[0].elts
                elif fn == "run":
                    key = (src.name, inside.get(id(node)))
                    if key in allow:
                        used.add(key)
                    else:
                        opaque.append(f"{src.name}:{node.lineno}")
                    continue
                elif fn in ("git", "gitrc") and node.args:
                    argv = [ast.Constant("git"), ast.Constant("-C"), *node.args]
                else:
                    continue
                lits = [a.value if isinstance(a, ast.Constant) and isinstance(a.value, str) else None for a in argv]
                where = f"{src.name}:{node.lineno}"
                if lits[:1] == ["gh"]:
                    words = ["gh"]
                    for w in lits[1:]:
                        if w is None or w.startswith("-"):
                            break
                        words.append(w)
                    found.setdefault(" ".join(words), []).append(where)
                elif lits[:1] == ["git"]:
                    rest = lits[3:] if lits[1:2] == ["-C"] else lits[1:]
                    sub = next((w for w in rest if w), None)
                    if sub in remote and not (sub == "ls-remote" and "--get-url" in rest) \
                            and not (sub == "clone" and "--shared" in rest):
                        found.setdefault(f"git {sub}", []).append(where)
        self.assertTrue(found, "the population is empty: the reader no longer sees the engine's calls")
        self.assertEqual(opaque, [], "run calls whose argv is not a list literal, so no network read in them can be read")
        self.assertEqual(used, set(allow), "an allow entry that names no call any more")
        said = " ".join(tomllib.loads((REPO / "tools/landing/manifests/landing-engine.toml").read_text(encoding="utf-8"))
                        ["substance"]["what_it_does_not_do"].split())
        unnamed = sorted(f"{w} ({', '.join(found[w])})" for w in found if w not in said)
        self.assertEqual(unnamed, [], "network commands the engine runs that its manifest's what_it_does_not_do "
                                      f"does not name: {unnamed}")

    # ---- the end-to-end verdict: dry, then run, then the records lane ---------------------------------
    def test_dry_then_run_then_records_lands_the_fixture_staged_and_every_text_generated(self):
        self.setUp(src="dried")                        # the class's one dry run, copied
        out, pkg = self.dried_out, self.dried_pkg
        self.assertIn("DRY RUN — nothing written in <clone>", out)
        self.assertEqual(git(self.clone, "status", "--porcelain"), "", "dry writes nothing in <clone>")
        o = self.root / "out"
        for name in ("land-msg.txt", "banner.txt", "banner-wrapped.txt", "log-entry.txt", "README-doors.md",
                     "README-makers.md", "README-records-1-doors.md", "README-records-1-makers.md", "DRY-STAMP.json"):
            self.assertTrue((o / name).is_file(), name)
        msg = (o / "land-msg.txt").read_text()
        self.assert_code_reversal(msg)
        self.assertIn("lands as entry 5, the next number in main's register", msg)       # ruling 286
        self.assertIn("a checker that wrote none of it signed, door 5003's report, `DOOR-FX1-banner-5003.md`, SAFE, "
                      "in this commit", msg)                                             # ruling 279's letter
        self.assertIn("- ruling 13, its three conditions for a landing (exchange/RULINGS_2026-09-12.md:262);", msg)
        self.assertIn('"**B1. The fixture\'s first finding wraps onto a second line.**"', msg)   # pasted across its wrap
        self.assertNotIn("fixture-account", msg + (o / "README-makers.md").read_text())
        self.assertIn("- ruling 300, the fixture's own (exchange/RULINGS_2026-10-14.md:15);", msg)      # the law, with lines
        self.assertIn("- ruling 279, two evidence lanes (exchange/RULINGS_2026-10-14.md:5);", msg)
        basis = msg.split("Landing-Basis: ")[1].split("\n")[0]       # root's rule: a ruling cited, never its words
        self.assertTrue(basis.startswith(f"founder 2026-10-14 · ruling 300 (exchange/RULINGS_2026-10-14.md:15): {STATEMENT} · "), basis)
        self.assertEqual((basis.count("Land the fixture"), basis.count(STATEMENT)), (0, 1), basis)
        self.assertIn("left, as named (ruling 300, exchange/RULINGS_2026-10-14.md:15)", msg)    # a decision's cite, generated
        self.assertIn("\nThe advisories the manifest decides, each in its door's own heading (the rest stand in those "
                      "reports):\n", msg)                         # E8: the carried form, word for word, when nothing is held
        self.assertIn("the witnesses it adds: 2 `def test_` in module `packages/spine/tests/test_fixture_unit.py` (2 of the "
                      "module's 2) and 1 `it(` or `test(` call and 1 `.each` table in module `web/src/fixture.test.tsx` (of the "
                      "module's 1 call and 1 `.each` table)", msg)                     # the unit counted, named (5147 B2)
        self.assertIn("| its save header was re-cut |", (o / "README-records-1-doors.md").read_text())
        self.assertRegex((o / "README-records-1-makers.md").read_text(),       # a re-cut named elsewhere is no disclosure
                         r"\| `M-FX1-5002-report\.md` \| maker 5002 \| first \| see its last line \| — \| [0-9,]+ \| `[0-9a-f]{16}` \| — \|")
        # E1: a long heading is no longer cut but absent; the row names the file, its verdict cell, bytes and digests
        self.assertRegex((o / "README-records-1-makers.md").read_text(),
                         r"\| `INV-FX1-5000\.md` \| investigator 5000 \| first \| see its last line \| — \| [0-9,]+ \| `[0-9a-f]{16}` \| — \|")
        self.assertNotIn("asked at length", (o / "README-records-1-makers.md").read_text())
        hand_door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        hand_door.write_text(hand_door.read_text().replace("Read the package.", f"Read the package.\n\nPACKAGE {pkg}"))
        with self.real_origin()[0], self.real_origin_prs():
            out = self.passes("run")
        self.assertIn("READY", out)
        self.assert_code_reversal((o / "run/land-msg.txt").read_text())
        por = git(self.clone, "status", "--porcelain").split("\n")
        self.assertIn(" M fix_plan.md", por)
        self.assertIn(" M session/HANDOFF_LOG.md", por)
        self.assertIn("A  evidence/doors/fx-1-2026-10-14/DOOR-FX1-banner-5003.md", por)
        self.assertIn("A  evidence/makers/fx-1-2026-10-14/M-FX1-5002-round2-report.md", por)
        self.assertEqual(sorted(x for x in por if x.startswith("A  evidence/")),     # ruling 279: two reports, two READMEs
                         ["A  evidence/doors/fx-1-2026-10-14/DOOR-FX1-banner-5003.md",
                          "A  evidence/doors/fx-1-2026-10-14/README.md",
                          "A  evidence/makers/fx-1-2026-10-14/M-FX1-5002-round2-report.md",
                          "A  evidence/makers/fx-1-2026-10-14/README.md"])
        # the gate re-reads the run's stamp and the origin before land.sh; neither tamper reaches land.sh
        self.assertEqual(cli.capture_path(mock.Mock(u={"id": "FX-1"}), o).name, "land-capture-fx-1.txt")
        msgfile = o / "run" / "land-msg.txt"
        kept = msgfile.read_text()
        msgfile.write_text(kept + "\n")
        with mock.patch.object(os, "getloadavg", lambda: (30.0, 30.0, 30.0)), self.host("/bin/zsh\n"), \
                self.real_origin()[0], self.real_origin_prs():           # the real hold runs: only the host's reads answered
            self.refuses("gate", "the message moved since the run wrote it")
            msgfile.write_text(kept)
            git(self.clone, "config", "url.https://example.org/x.pushInsteadOf", GH)
            self.refuses("gate", "a pushInsteadOf rule would send the gate's push elsewhere")
            git(self.clone, "config", "--unset", "url.https://example.org/x.pushInsteadOf")
            unit = self.clone / "packages/spine/unit.py"                            # land.sh stages every dirty path
            unit.write_text(unit.read_text() + "# a line the run did not write\n")
            self.refuses("gate", "the staged tree changed since the run")
            git(self.clone, "checkout", "--", "packages/spine/unit.py")
            st_path = o / "run" / "RUN-STAMP.json"                                    # the gate reads the run's tip
            st_kept = st_path.read_text()
            st_path.write_text(st_kept.replace(self.fx.tip, self.fx.base))
            self.refuses("gate", "the tip changed since the run")
            st_path.write_text(st_kept)
            with mock.patch.dict(os.environ, {"FOUNDER_HELD": "fix_plan.md"}):     # land.sh would hold a path
                self.refuses("gate", "FOUNDER_HELD is set: the gate's commit would differ from the stamped tree")
            self.refuses("gate", "the gate's capture is not one healthy run")        # every check passed: the stub ran
        self.assertIn("the fixture's stub land.sh was reached", (o / "run" / "land-capture-fx-1.txt").read_text())
        carried = (self.clone / "evidence/makers/fx-1-2026-10-14/M-FX1-5002-round2-report.md").read_text()
        self.assertIn("<HOME>/Work/x", carried)
        self.assertIn("<HOME>-Work-y", carried)
        self.assertTrue(carried.startswith("*Carried by the landing engine, the account's home directory written as `<HOME>`"))
        self.assertIn("lands as entry 5.*", (self.clone / "exchange/CHECKER_CHANGES.md").read_text())
        fp = (self.clone / "fix_plan.md").read_text()
        self.assertIn("## Now (top unchecked item = next pass's work)\n\n> **⟢ 2026-10-14 · EVERY FIXTURE IS KEPT", fp)
        # the records lane, once the code PR has merged: main receives only what `run` staged and left dirty (land.sh
        # stages every dirty path), so no manifest lands with the code; `records` reads the run's manifest from wherever
        # the hand keeps it, bound by the digest the code lane's README landed with (6342 B1, 6343 B1 and B2)
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-F", str(o / "run" / "land-msg.txt"))
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        rel, run_m = "tools/landing/manifests/fx-1.toml", self.root / "hand" / "run-manifest.toml"
        moved = json.loads(json.dumps(self.m))                       # a lane row moved to not_carried after the code landing
        row = moved["records"]["lane"].pop()
        moved["records"]["not_carried"].append({"path": row["path"], "why": "set aside after the code landing"})
        inv, repinned = self.root / "hand" / row["path"], json.loads(json.dumps(self.m))     # or re-pinned to other bytes
        kept = inv.read_text()
        diverged = kept.replace("Measured.", "Measured again.")
        repinned["records"]["lane"][-1]["sha256"] = landing.sha256(diverged.encode())
        refused = "is not the one the code lane's README carries on main"

        def lands(m):                                                # a later landing puts a manifest's copy on main
            put(self.clone, rel, toml(json.loads(json.dumps(m))))
            git(self.clone, "add", "-A")
            git(self.clone, "commit", "-q", "-m", "a later landing")
            git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        with mock.patch.object(checks, "remote_main", lambda d: git(d, "rev-parse", "HEAD")), self.real_origin_prs():
            with self.subTest(case="the code lane's README carries the run's manifest digest"):
                self.assertIn(f"`{cli.manifest_digest(manifest.load(self.root / 'fx.toml'))}`",
                              (self.clone / "evidence/makers/fx-1-2026-10-14/README.md").read_text())
            with self.subTest(case="a moved lane, passed directly"):
                self.refuses("records", refused, m=moved, mpath=run_m, extra=["--part", "1"])
            with self.subTest(case="a re-pinned lane, passed directly"):
                inv.write_text(diverged)
                try:
                    self.refuses("records", refused, m=repinned, mpath=run_m, extra=["--part", "1"])
                finally:
                    inv.write_text(kept)
            with self.subTest(case="a records manifest that types its evidence directory"):    # 6404 A3: no route honours it
                typed = json.loads(json.dumps(self.m))
                typed["unit"]["evidence_dir"] = "fx-1-2026-10-14"
                self.refuses("records", "[unit].evidence_dir is never typed: a code landing's evidence directory is generated",
                             m=typed, mpath=run_m, extra=["--part", "1"])
            with self.subTest(case="the tree's person-data guard reads the records message before it is written"):
                # door 7004's A2: the spy picks the records message by its head line, which no carried file, README or
                # entry opens with, so only a guard over the message itself can refuse
                with mock.patch.object(carry, "tree_pii_module", guard_spy(lambda t: t.startswith("records: "))):
                    line = self.refuses("records", "the person-data guard returns ['marker'] for land-msg.txt",
                                        mpath=run_m, extra=["--part", "1"])
                self.assertFalse((o / "records-1" / "land-msg.txt").exists(), "nothing written before the guard")
            with self.subTest(case="the tree's guard reads the records log entry before it is written"):
                # door 7013's A7: the spy flags the entry's own head words, which the passing case below measures in
                # neither the records message nor any carried file or README, so only a guard over the entry refuses
                log_before = (self.clone / "session/HANDOFF_LOG.md").read_bytes()
                with mock.patch.object(carry, "tree_pii_module", guard_spy(lambda t: "— records landing: " in t)):
                    line = self.refuses("records", "the person-data guard returns ['marker'] for session/HANDOFF_LOG.md",
                                        mpath=run_m, extra=["--part", "1"])
                self.assertNotIn("records landing", line, "the refusal prints no value of the entry")
                self.assertEqual((self.clone / "session/HANDOFF_LOG.md").read_bytes(), log_before, "the log is unchanged")
                self.assertFalse((o / "records-1" / "log-entry.txt").exists(), "nothing written before the guard")
            with self.subTest(case="the run's manifest, naming its signing door, with no copy on main (a typed tip)"):
                out = self.passes("records", mpath=run_m, extra=["--part", "1"])
                ent = (o / "records-1" / "log-entry.txt").read_text()
                self.assertIn("— records landing: ", ent, "the entry holds the words the guard witness flags")
                self.assertNotIn("— records landing: ", (o / "records-1" / "land-msg.txt").read_text())
                for p in git(self.clone, "diff", "--cached", "--name-only").split("\n"):
                    self.assertNotIn("— records landing: ", (self.clone / p).read_text(), p)
                self.assertIn("READY — records part 1 of 1", out)
                por = git(self.clone, "status", "--porcelain").split("\n")
                self.assertIn("A  evidence/doors/fx-1-2026-10-14/README-records-1.md", por)
                self.assertIn("A  evidence/makers/fx-1-2026-10-14/INV-FX1-5000.md", por)
                self.assertIn("A  evidence/doors/fx-1-2026-10-14/DOOR-FX1-a-r2-5001.md", por)   # the round doors are records
                self.assertIn(" M session/HANDOFF_LOG.md", por)
                rmsg = (o / "records-1" / "land-msg.txt").read_text()
                self.assert_records_correction(rmsg, 1)
                self.assertTrue(rmsg.startswith("records: every fixture is kept by the schema — FX-1, the records lane, part 1 of 1"))
                self.assertIn(f"Landing-Basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:5): {MAINS_RECORDS_STATEMENT} · "
                              "meeting ruling 13 (exchange/RULINGS_2026-09-12.md:262) three ways: the suite green, a checker that "
                              "wrote none of it signs at this pull request, and this basis in the commit", rmsg)
                self.assertNotRegex(rmsg.split("Landing-Basis: ")[1], r"\bdoor\b|500\d", "the records basis names no door")
                self.assertNotRegex(rmsg.split("Landing-Basis: ")[1].split("\n")[0], r'— "|"Yes"', "no word of ruling 279's line quoted")
                stated = int(re.search(r"its diff, measured as the CI door measures it, is ([\d,]+) bytes", rmsg).group(1).replace(",", ""))
                self.assertEqual(stated, carry.diff_bytes(self.clone), "the records part is measured after its last write")
            git(self.clone, "reset", "-q", "--hard")
            git(self.clone, "clean", "-fdq")
            with self.subTest(case="the moved lane as the copy main holds"):
                lands(moved)
                self.refuses("records", refused, m=moved, mpath=self.clone / rel, extra=["--part", "1"])
            with self.subTest(case="the re-pinned lane as the copy main holds"):     # 6404 e4: coverage of a refusal
                inv.write_text(diverged)
                try:
                    lands(repinned)
                    self.refuses("records", refused, m=repinned, mpath=self.clone / rel, extra=["--part", "1"])
                finally:
                    inv.write_text(kept)
            with self.subTest(case="main's copy lacks the signing door, as a self tip's committed copy does"):
                own = json.loads(json.dumps(self.m))
                del own["records"]["signing_door"]
                lands(own)
                self.assertIn("READY — records part 1 of 1",
                              self.passes("records", mpath=self.root / "hand" / rel, extra=["--part", "1"]))

    def real_origin_prs(self):
        return mock.patch.object(checks, "open_prs", lambda d: 0)

    # ---- A, B: the inputs and the hand's records ----------------------------------------------------
    def test_a_tampered_carried_file_refuses(self):
        p = self.root / "hand/exchange/session/DOOR-FX1-a-r2-5001.md"
        p.write_text(p.read_text() + "tampered\n")
        self.refuses("check", "DOOR-FX1-a-r2-5001.md in the hand's checkout is not the pinned bytes")

    def test_a_missing_SAFE_last_line_on_the_signing_door_refuses(self):
        p = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        p.write_text(p.read_text().replace("\nSAFE\n", "\nREFUSED\n"))
        self.refuses("check", "the report does not end SAFE")

    def test_a_fixed_row_passed_as_the_signing_door_refuses(self):
        x = "exchange/session/DOOR-FX1-banner-5003.md"
        h = self.root / "hand" / x
        self.m["records"]["lane"].append({"path": x, "sha256": landing.sha256(h.read_bytes()), "last": "SAFE"})
        self.refuses("check", "is a fixed carried row, never the signing door's report")

    def test_the_register_resolved_by_any_strategy_but_register_append_refuses(self):
        """6333 B1: the register's append-only law holds whatever row the hand types; no row may skip it."""
        reg = "exchange/CHECKER_CHANGES.md"
        at = next(i for i, f in enumerate(self.m["merge"]["file"]) if f["path"] == reg)
        for row in ({"strategy": "always-anchor", "mode": "unmoved", "clean_ok": True},
                    {"strategy": "bespoke", "pinned": "register.out"}, {"strategy": "line-for-line"}):
            with self.subTest(strategy=row["strategy"]):
                self.m["merge"]["file"][at] = {"path": reg, **row}
                self.refuses("check", f"{reg} is resolved only by register-append")

    def test_the_register_in_another_spelling_or_a_non_normal_merge_path_refuses(self):
        """6343 A4: `manifest.load` compares a row's path with the register's case-folded, and refuses a non-normal path,
        so the register's law refuses where it lives, not at a later check of the work tree."""
        reg = "exchange/CHECKER_CHANGES.md"
        at = next(i for i, f in enumerate(self.m["merge"]["file"]) if f["path"] == reg)
        for path, fragment in (("./" + reg, "is not a normal path"), ("exchange//CHECKER_CHANGES.md", "is not a normal path"),
                               (reg + "/", "is not a normal path"), ("exchange/../" + reg, "is not a normal path"),
                               ("/" + reg, "is not a normal path"), ("exchange/checker_changes.md", "names the register in another spelling"),
                               ("EXCHANGE/CHECKER_CHANGES.MD", "names the register in another spelling")):
            with self.subTest(path=path):
                rows = json.loads(json.dumps(self.m["merge"]["file"]))
                rows[at]["path"] = path                         # still register-append: the exact-path guard is not met
                self.refuses("check", fragment, m={**self.m, "merge": {**self.m["merge"], "file": rows}})

    def test_a_signing_door_path_with_a_dot_dot_segment_refuses(self):
        """6333 A2: the signing door's report is read from inside the hand's checkout, never through `..`."""
        self.m["records"]["signing_door"] = {"path": "exchange/session/../session/DOOR-FX1-banner-5003.md"}
        self.refuses("check", "not a door report path under exchange/")

    def test_an_independent_review_is_classed_filed_and_counted_as_a_review_never_a_maker(self):
        """6332 B1: a REVIEW- report whose heading says it is an independent review that built none of the candidate is
        a reviewer's: filed under evidence/reviewers/, and its README row, the lane counts and the records message say so."""
        x, name = "exchange/session/", "REVIEW-FX1-5007-static.md"
        h = self.root / "hand" / x / name
        put(h.parent, name, report("Worker5007 — independent static review of FX-1. Built none of the candidate.",
                                   "Read it.", "SAFE — STATIC ONLY"))
        self.m["records"]["lane"].append({"path": x + name, "sha256": landing.sha256(h.read_bytes()),
                                         "last": landing.last_line(h.read_text())})
        with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
            self.passes("dry")
        c, f, lane = generated.call_args_list[0].args
        rp = next(r for r in lane["records"] if r["name"] == name)
        self.assertEqual(rp["kind"], "reviewer")
        self.assertEqual(carry.dest(c, rp), f"evidence/reviewers/fx-1-2026-10-14/{name}")
        o = self.root / "out"
        self.assertRegex((o / "README-records-1-reviewers.md").read_text(), r"\| `REVIEW-FX1-5007-static\.md` \| reviewer \|")
        self.assertNotIn(name, (o / "README-records-1-makers.md").read_text())
        msg = (o / "land-msg.txt").read_text()
        self.assertIn("1 independent review", msg)
        self.assertNotRegex(msg, r"maker or investigator: [^)]*REVIEW-FX1")
        with mock.patch.object(carry, "home", lambda: HOME):
            rmsg = texts.records_message(c, lane, 1, "under it")
        self.assertIn(f"- evidence/reviewers/fx-1-2026-10-14/{name} (reviewer, last line", rmsg)
        # the class rests on the report's own words: a REVIEW- name whose heading lacks them refuses
        h.write_text(h.read_text().replace("Built none of the candidate.", "Built it."))
        self.m["records"]["lane"][-1]["sha256"] = landing.sha256(h.read_bytes())
        self.refuses("dry", "does not say it is an independent review that built none of the candidate")

    def test_a_readme_row_copies_no_report_text(self):
        """Root's E1 (engine round 8): a README row names the report's file, its bytes and its digests, and gives its
        verdict as a word only where the report's last line is exactly SAFE or REFUSED; a report whose heading and last
        line carry other words renders none of them, in any README the engine writes."""
        x, head_mark, last_mark = "exchange/session/", "QZHEADMARKQZ", "QZLASTMARKQZ"
        put(self.root / "hand" / x, "M-FX1-5002-report.md",
            report(f"MAKER 5002: FX-1, {head_mark}", "Built it.", f"Tip, not pushed: {last_mark}",
                   header="*Saved by the hand; the maker read the fixture's re-cut branch.*"))
        self.pin_hand()                                   # the lane pin re-measured, as the reviewer test does
        self.passes("dry")
        readmes = {p.name: p.read_text(encoding="utf-8") for p in (self.root / "out").glob("README-*.md")}
        self.assertEqual(sorted(readmes), ["README-doors.md", "README-makers.md", "README-records-1-doors.md",
                                           "README-records-1-makers.md"])
        for name, text in readmes.items():
            self.assertNotIn(head_mark, text, name)
            self.assertNotIn(last_mark, text, name)
        doors, makers = readmes["README-records-1-doors.md"], readmes["README-records-1-makers.md"]
        self.assertRegex(doors, r"\| `DOOR-FX1-a-5001\.md` \| door 5001 \| first \| REFUSED \| its save header was re-cut \|")
        self.assertRegex(doors, r"\| `DOOR-FX1-a-r2-5001\.md` \| door 5001 \| 2 \| SAFE \| — \|")
        self.assertRegex(makers, r"\| `M-FX1-5002-report\.md` \| maker 5002 \| first \| see its last line \| — \|")
        rows = 0
        with mock.patch.object(carry, "home", lambda: HOME):       # each row's bytes cell is its carried file's bytes
            for text in readmes.values():
                for name, rest in re.findall(r"^\| `([^`_][^`]*)` \|(.*)$", text, re.M):
                    cells = [c.strip() for c in rest.split("|")]
                    want = len(carry.carried_bytes(carry.report(self.root / "hand", x + name)).encode("utf-8"))
                    self.assertEqual(int(cells[4].replace(",", "")), want, name)
                    rows += 1
        self.assertEqual(rows, 7)

    def test_a_final_maker_named_as_a_review_refuses(self):
        """6342 A3: the final maker's report is a claim, filed under makers/ beside the code lane's README; a REVIEW- name
        would file it under reviewers/ and call it a review."""
        x, name = "exchange/session/", "REVIEW-FX1-5002-final.md"
        h = self.root / "hand" / x / name
        put(h.parent, name, report("Worker5002 — independent review of FX-1. Built none of the candidate.", "Built it.",
                                   "Tip, not pushed: def"))
        self.m["records"]["not_carried"].append({"path": self.m["records"]["final_maker"]["path"], "why": "superseded"})
        self.m["records"]["final_maker"] = {"path": x + name, "sha256": landing.sha256(h.read_bytes()), "last": "Tip, not pushed: def"}
        self.refuses("check", "is named REVIEW-: the final maker's report is a maker's claim")

    def test_a_report_saved_and_neither_carried_nor_named_refuses(self):
        put(self.root / "hand/exchange/session", "DOOR-FX1-b-r3-5004.md", report("# DOOR 5004, round 3", "x", "SAFE"))
        self.refuses("check", "neither carried nor named not-carried")

    def test_the_account_name_left_in_a_record_refuses(self):
        p = self.root / "hand/exchange/session/M-FX1-5002-report.md"
        p.write_text(p.read_text().replace("Built it.", "Built it as fixture-account."))
        self.pin_hand()
        self.refuses("dry", "carries the account name (ruling 287)")

    # ---- C, D: the base and the origin ------------------------------------------------------------------
    def test_a_wrong_base_refuses(self):
        self.m["unit"]["base"] = self.fx.main
        self.refuses("check", "the merge base of main and the tip is not")

    def test_the_tip_already_on_main_refuses(self):
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.base, "claude/none"
        self.refuses("check", "the tip is already on main")

    def test_a_dirty_tree_refuses(self):
        put(self.clone, "stray.txt", "x\n")
        self.refuses("check", "tree dirty")

    def test_an_insteadOf_rewrite_refuses_a_real_run(self):
        self.refuses("run", "git rewrites origin to")

    def test_a_pushInsteadOf_rule_refuses(self):
        git(self.clone, "config", "url.https://example.org/x.pushInsteadOf", GH)
        self.refuses("check", "a pushInsteadOf rule would send the gate's push elsewhere")

    def test_the_remotes_main_elsewhere_refuses(self):
        with mock.patch.object(checks, "remote_main", lambda d: "0" * 40):
            self.refuses("check", "the remote's main is not")

    def test_an_open_pull_request_refuses_a_real_run(self):
        p = self.real_origin()
        with p[0], mock.patch.object(checks, "open_prs", lambda d: 1):
            self.refuses("run", "a PR is open")

    # ---- E, F, G: the seal, rule 36, the unit's dependencies ----------------------------------------------
    def test_a_sealed_path_moved_refuses(self):
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.sealed_tip, "claude/fx1-sealed"
        self.refuses("check", "the tip moves the sealed paths ['AGENTS.md'], not the [] the manifest admits")

    def test_a_sealed_path_admitted_under_unattended_refuses(self):
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.sealed_tip, "claude/fx1-sealed"
        self.m["deps"] = {"sealed_moves": ["AGENTS.md"]}
        self.m["basis"]["kind"] = "unattended"
        self.refuses("check", "a sealed path may move under founder, never under unattended")

    def test_a_stale_cite_refuses(self):
        self.m["basis_cites"][0]["opening"] = "**301 — "
        self.refuses("check", "exchange/RULINGS_2026-10-14.md:15 does not open '**301 — '")

    def test_settings_not_contiguous_refuses(self):
        self.m["deps"] = {"settings_contiguous": {"file": "exchange/PROVISIONAL_SETTINGS.md", "through": 105}}
        self.refuses("check", "main's provisional settings are not PS-1..PS-105")

    # ---- the hand's words: substance and decisions ------------------------------------------------------
    def test_a_number_in_substance_refuses(self):
        self.m["substance"]["what_it_is"] = "It drives 112 refusals in a run."
        self.refuses("check", "states a number of two or more digits outside a quotation or a path:line cite")

    def test_a_round_or_main_in_substance_refuses(self):
        self.m["substance"]["what_it_is"] = "It was built in maker round two."
        self.refuses("check", "says 'round'")

    def test_a_quotation_not_in_the_units_files_refuses(self):
        self.m["substance"]["what_it_is"] = 'Its module opens: "FIXTURE-1 — EVERY FIXTURE IS LOST."'
        self.refuses("check", "which is not verbatim in the tip's files or a carried report")

    def test_a_ruling_not_on_main_refuses(self):
        self.m["substance"]["what_it_is"] = "The fold flips `folded` once, under ruling 999."
        self.refuses("check", "names ruling 999, which no rulings file on main heads")

    def test_a_decision_naming_a_heading_the_door_never_wrote_refuses(self):
        self.m["decisions"][0]["id"] = "A9"
        self.refuses("dry", "door 5001's round-2 report holds no heading A9")

    def test_a_round_descriptor_in_a_generated_text_refuses(self):
        real = texts.invariants
        with mock.patch.object(texts, "invariants", lambda f: real(f) + " As door 5001's round 2 left it."):
            self.refuses("dry", "carries a round descriptor")

    # ---- H: the merge and the merged state -----------------------------------------------------------------
    def test_a_conflict_the_manifest_does_not_name_refuses(self):
        self.m["merge"]["file"] = [f for f in self.m["merge"]["file"] if f["path"] != "exchange/CHECKER_CHANGES.md"]
        self.refuses("dry", "the conflicted set is ['ARCHITECTURE_MAP.md', 'exchange/CHECKER_CHANGES.md']")

    def test_a_file_both_sides_changed_and_undeclared_refuses(self):
        self.m["merge"]["file"] = [f for f in self.m["merge"]["file"] if f["path"] != "packages/spine/shared.py"]
        self.refuses("dry", "changed on both sides and declared by no manifest row: ['packages/spine/shared.py']")

    def test_main_rewriting_its_register_refuses_the_append(self):
        r = (self.clone / "exchange/CHECKER_CHANGES.md").read_text()
        self.main_moves("exchange/CHECKER_CHANGES.md", r.replace("## 1 · 2026-09-01 — the first", "## 1 · 2026-09-01 — rewritten"))
        self.refuses("dry", "the merge base's file is not a byte-prefix of main's")

    def test_an_anchor_that_is_not_the_measured_count_refuses(self):
        self.main_moves("db/migrations/0002_b.sql", (self.clone / "db/migrations/0002_b.sql").read_text()
                        + "ALTER TABLE w ENABLE ALWAYS TRIGGER d;\n")
        self.refuses("dry", "the ALWAYS anchor: the assertion says 3, the tree's own stripper counts 4")

    def test_the_seal_refusing_the_merged_tree_refuses(self):
        self.main_moves("BREAK_SEAL", "x\n")
        self.refuses("dry", "evals/check_pins.py refuses the merged tree")

    def test_check_source_refusing_the_merged_tree_refuses(self):
        self.main_moves("BREAK_STRANGER", "x\n")
        self.refuses("dry", "check_source refuses the merged tree")

    def test_a_bespoke_resolution_whose_hunks_moved_refuses(self):
        from tools.landing import merge
        pin = {"result_sha256": "0" * 64, "hunks": [{"ours": "a\n", "theirs": "b\n", "out": "a\nb\n"}]}
        (self.root / "p.json").write_text(json.dumps(pin))
        c = mock.Mock(m={"_path": str(self.root / "fx.toml")})
        t = "<<<<<<< HEAD\na\n=======\nc\n>>>>>>> tip\n"
        with self.assertRaisesRegex(landing.Refused, "conflict hunks are not the 1 the pinned file names"):
            merge.bespoke(c, self.root, "x.py", t, {"pinned": "p.json"})
        t = "<<<<<<< HEAD\na\n=======\nb\n>>>>>>> tip\n"
        with self.assertRaisesRegex(landing.Refused, "not the pinned 0000000000000000"):
            merge.bespoke(c, self.root, "x.py", t, {"pinned": "p.json"})

    # ---- T, W: the texts, the dry run's comparison, the write --------------------------------------------
    def test_a_banner_line_opening_with_a_digit_is_respelled_or_glued_never_left(self):
        words = ["word"] * 18
        text = " ".join(words) + " and then 482 refusals \"and 12 quoted\" " + " ".join(["filler"] * 30) + " 7."
        for cut in range(0, 40):                      # every alignment of the number against the wrap
            t = " ".join(["x" * (1 + cut % 9)] * (cut // 9 + 1)) + " " + text
            b = write.wrap_banner(t)
            for ln in b.rstrip("\n").split("\n"):
                self.assertFalse(write.BAD_OPENER.match(ln), ln)
                self.assertLessEqual(len(ln), 78)
            self.assertIn("\"and 12 quoted\"", " ".join(b.replace("> ", " ").split()), "a quotation is never altered")
        bad = [ln for ln in write.fill("w " * 37 + "482 refusals").rstrip("\n").split("\n") if write.BAD_OPENER.match(ln)]
        self.assertTrue(bad, "the raw fill does open a line with the number, so the repair is exercised")
        self.assertIn("four hundred eighty-two", write.wrap_banner("w " * 37 + "482 refusals"))
        glued = write.wrap_banner("w " * 36 + "door 5129 refused")          # an id is never spelled: glued
        self.assertIn("door 5129", " ".join(glued.replace("> ", " ").split()))
        with self.assertRaisesRegex(landing.Refused, "longer than the wrap admits"):
            write.wrap_banner("a " + "x" * 90)

    def test_a_changed_date_between_dry_and_run_refuses(self):
        self.setUp(src="dried")                        # dried on 2026-10-14
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "the date changed since the dry run (2026-10-14 then, 2026-10-15 now)", today="2026-10-15")

    def test_main_moving_between_dry_and_run_refuses(self):
        self.setUp(src="dried")
        self.main_moves("packages/spine/third.py", "THIRD = 3\n")
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "main moved since the dry run")

    def test_the_manifest_changing_after_the_dry_run_refuses(self):
        self.setUp(src="dried")
        self.m["decisions"][0]["disposition"] = "taken after all"
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "the manifest changed since the dry run beyond its signing door")

    def test_a_signing_door_that_never_named_the_final_makers_report_refuses(self):
        self.setUp(src="dried")                  # "the final maker's, …, the claim that door read" (door 5147's A1)
        hand_door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        hand_door.write_text(hand_door.read_text().replace("Read the package.", f"PACKAGE {self.dried_pkg}")
                             .replace("Read M-FX1-5002-round2-report.md, the final maker's report.", "Read the texts."))
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "the signing door's report does not name the final maker's report, "
                                "`M-FX1-5002-round2-report.md`")

    def test_a_manifest_whose_tip_is_self_takes_the_branch_head_by_tip(self):
        tip = self.m["unit"]["tip"]
        self.m["unit"]["tip"] = "self"                  # a unit whose manifest sits in its own tree (ruling 278's engine)
        self.refuses("check", "[unit].tip is self: the hand passes --tip <sha>")
        self.refuses("check", f"--tip {self.fx.base[:9]} is not the head of claude/fx1-5002 on origin",
                     extra=["--tip", self.fx.base])
        out = self.passes("check", extra=["--tip", tip])       # its stamp and its texts: the at-dry test's dry run
        self.assertIn(f"TIP: {tip}, from --tip, the head of claude/fx1-5002 on origin by ls-remote", out)
        self.m["unit"]["tip"] = tip
        self.refuses("check", '--tip is admitted only for a manifest whose [unit].tip is "self"', extra=["--tip", tip])

    def test_a_final_maker_saved_after_the_manifest_is_pinned_at_dry(self):
        # the engine's own manifest names a final maker the hand saves after the manifest's commit: `sha256 = "at-dry"`
        tip, fm = self.m["unit"]["tip"], self.root / "hand" / self.m["records"]["final_maker"]["path"]
        self.m["records"]["final_maker"] = {"path": self.m["records"]["final_maker"]["path"], "sha256": "at-dry"}
        with self.assertRaisesRegex(landing.Refused, re.escape('the final maker\'s sha256 "at-dry" is admitted only for a '
                                                               'manifest whose [unit].tip is "self"')):
            manifest.load(self.write_manifest())
        self.m["unit"]["tip"] = "self"
        out = self.passes("dry", extra=["--tip", tip])
        self.assertIn(f"FINAL MAKER: {self.m['records']['final_maker']['path']} at sha256 "
                      f"{landing.sha256(fm.read_bytes())[:16]}, pinned at this dry run", out)
        pkg = next(ln.split()[1] for ln in out.split("\n") if ln.startswith("PACKAGE "))
        stamp = json.loads((self.root / "out/DRY-STAMP.json").read_text())
        self.assertEqual((stamp["final_maker"], stamp["tip"]), (landing.sha256(fm.read_bytes()), tip))   # --tip, stamped
        self.assertIn(f"TIP: {tip}, from --tip", out)
        self.assertIn(f"`claude/fx1-5002` at {tip}", (self.root / "out/land-msg.txt").read_text())      # and printed
        hand_door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        hand_door.write_text(hand_door.read_text().replace("Read the package.", f"PACKAGE {pkg}"))
        fm.write_text(fm.read_text() + "a line the dry run never read\n")
        with self.real_origin()[0], self.real_origin_prs(), mock.patch.object(checks, "remote_head", lambda d, b: tip):
            self.refuses("run", "the final maker's report changed since the dry run", extra=["--tip", tip])

    def test_a_self_tip_unit_lands_by_its_own_route_its_signing_door_named_only_before_run(self):
        """The engine's own route, executed end to end (6404 item 1(b) read it; 6342 B1 and 6343 B2 broke it while the
        witness stayed green): a `tip = "self"` manifest committed on the unit's branch, `at-dry` for its final maker and
        no signing door; dry on that head; the banner door quotes the PACKAGE; the hand names the signing door in its own
        copy only, and run prints READY; main receives only what run staged, so its copy names no signing door; records
        passes with the hand's copy and refuses main's copy, naming the manifest it needs (6404 A4)."""
        rel, x, o = "tools/landing/manifests/fx-1.toml", "exchange/session/", self.root / "out"
        m = json.loads(json.dumps(self.m))
        del m["records"]["signing_door"]
        m["unit"]["tip"] = "self"
        m["records"]["final_maker"] = {"path": m["records"]["final_maker"]["path"], "sha256": "at-dry"}
        text = toml(json.loads(json.dumps(m)))
        unit = self.root / "unit"                           # the unit's own tree: one commit over the fixture's tip
        git(self.root, "clone", "-q", "--template=", "-b", "claude/fx1-5002", str(self.root / "remote.git"), str(unit))
        put(unit, rel, text)                                # the fixture's map counts no tools/ path: nothing to regenerate
        git(unit, "add", "-A")
        git(unit, "commit", "-q", "-m", "FX-1: the unit's own manifest")
        head = git(unit, "rev-parse", "HEAD")
        git(unit, "push", "-q", "origin", "claude/fx1-5002")            # a fast-forward of the copy's bare remote
        git(self.clone, "fetch", "-q", "origin", "claude/fx1-5002")      # and of the clone's origin ref
        self.assertEqual(git(self.clone, "rev-parse", "refs/remotes/origin/claude/fx1-5002"), head)
        door, hand_m = self.root / "hand" / x / "DOOR-FX1-banner-5003.md", self.root / "hand" / rel
        said = door.read_text()
        door.unlink()                                       # the banner door reads the package after the dry run
        out = self.passes("dry", m=m, mpath=unit / rel, extra=["--tip", head])    # the committed copy, rewritten byte-equal
        self.assertEqual(git(unit, "status", "--porcelain"), "", "dry read the committed copy, byte for byte")
        put(hand_m.parent, hand_m.name, (unit / rel).read_text(encoding="utf-8"))  # the hand's copy, byte-equal
        pkg = next(ln.split()[1] for ln in out.split("\n") if ln.startswith("PACKAGE "))
        door.write_text(said.replace("Read the package.", f"Read the package.\n\nPACKAGE {pkg}"))
        signed = json.loads(json.dumps(m))
        signed["records"]["signing_door"] = {"path": x + "DOOR-FX1-banner-5003.md"}   # in the hand's copy only
        with self.real_origin()[0], self.real_origin_prs(), mock.patch.object(checks, "remote_head", lambda d, b: head):
            out = self.passes("run", m=signed, mpath=hand_m, extra=["--tip", head])
        self.assertIn("READY — FX-1 staged in", out)
        git(self.clone, "add", "-A")                        # main receives only what run staged or left dirty
        git(self.clone, "commit", "-q", "-F", str(o / "run" / "land-msg.txt"))
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        self.assertEqual((self.clone / rel).read_text(encoding="utf-8"), text, "main holds the committed copy")
        self.assertNotIn("signing_door", manifest.load(self.clone / rel)["records"], "main's copy names no signing door")
        with mock.patch.object(checks, "remote_main", lambda d: git(d, "rev-parse", "HEAD")), self.real_origin_prs():
            self.refuses("records", "records needs the manifest run read, which names [records].signing_door; this "
                                    "manifest names none", m=m, mpath=self.clone / rel, extra=["--part", "1"])
            self.assertEqual(git(self.clone, "status", "--porcelain"), "", "main's copy, rewritten byte-equal")
            out = self.passes("records", m=signed, mpath=hand_m, extra=["--part", "1"])
        self.assertIn("READY — records part 1 of 1", out)
        por = git(self.clone, "status", "--porcelain").split("\n")
        self.assertIn("A  evidence/makers/fx-1-2026-10-14/INV-FX1-5000.md", por)
        self.assertIn("A  evidence/doors/fx-1-2026-10-14/README-records-1.md", por)

    def test_a_manifest_copy_that_differs_from_the_tips_committed_one_refuses_at_check_dry_and_run(self):
        """6459 item 4(d), 6333 A1: a `tip = "self"` manifest is the one the tip's tree commits at
        tools/landing/manifests/<its name>, digest for digest. A hand copy that differs in a lane row, the final maker or
        split_bytes refuses at check, dry and run; one that differs only by its signing door is admitted."""
        self.committed = "real"                           # git's own read of the tip's tree, never the fixture's answer
        rel, x = "tools/landing/manifests/fx-1.toml", "exchange/session/"
        m = json.loads(json.dumps(self.m))
        del m["records"]["signing_door"]
        m["unit"]["tip"] = "self"
        m["records"]["final_maker"] = {"path": m["records"]["final_maker"]["path"], "sha256": "at-dry"}
        unit = self.root / "unit"
        git(self.root, "clone", "-q", "--template=", "-b", "claude/fx1-5002", str(self.root / "remote.git"), str(unit))
        put(unit, rel, toml(json.loads(json.dumps(m))))
        git(unit, "add", "-A")
        git(unit, "commit", "-q", "-m", "FX-1: the unit's own manifest")
        head = git(unit, "rev-parse", "HEAD")
        git(unit, "push", "-q", "origin", "claude/fx1-5002")
        git(self.clone, "fetch", "-q", "origin", "claude/fx1-5002")
        hand_m = self.root / "hand" / rel
        fm = self.root / "hand" / m["records"]["final_maker"]["path"]
        variants = {"a lane row": lambda v: v["records"]["lane"].reverse(),
                    "the final maker": lambda v: v["records"].update(
                        final_maker={"path": m["records"]["final_maker"]["path"], "sha256": landing.sha256(fm.read_bytes())}),
                    "split_bytes": lambda v: v["records"].update(split_bytes=700_000)}
        want = f"--manifest is not {rel} as the tip's tree holds it (they differ beyond [records].signing_door)"
        door = self.root / "hand" / x / "DOOR-FX1-banner-5003.md"
        said = door.read_text()
        door.unlink()                                       # no signing door yet: the banner door reads the dry run
        for name, tamper in variants.items():
            v = json.loads(json.dumps(m))
            tamper(v)
            for cmd in ("check", "dry", "run"):
                with self.subTest(differs=name, cmd=cmd):           # origin's branch is the pushed head (ls-remote)
                    self.refuses(cmd, want, m=v, mpath=hand_m, extra=["--tip", head])
        door.write_text(said)
        signed = json.loads(json.dumps(m))
        signed["records"]["signing_door"] = {"path": x + "DOOR-FX1-banner-5003.md"}
        with self.subTest("only the signing door differs"):
            self.assertIn("CHECK: every pre-merge refusal passed", self.passes("check", m=signed, mpath=hand_m, extra=["--tip", head]))

    def test_a_typed_tip_manifest_is_bound_to_mains_committed_copy_and_its_bespoke_pins(self):
        """A typed tip's manifest is the one main's tree commits (a manifest cannot name the sha of the commit that holds
        it): none committed refuses, a differing one refuses, an equal one passes; a bespoke row's pinned file beside
        --manifest is the committed one beside the committed manifest, byte for byte (6333 A1, its second bullet)."""
        self.committed = "real"
        rel = "tools/landing/manifests/fx.toml"
        self.refuses("check", f"{rel} is not in main's tree: --manifest must be a copy of the committed manifest of its name")
        other = json.loads(json.dumps(self.m))
        other["records"]["lane"].reverse()
        self.main_moves(rel, toml(other), "a manifest committed on main")
        self.refuses("check", f"--manifest is not {rel} as main's tree holds it")
        self.main_moves(rel, toml(json.loads(json.dumps(self.m))), "the manifest, as passed")
        self.passes("check")
        self.m["merge"]["file"].append({"path": "x.py", "strategy": "bespoke", "pinned": "fx-x.json"})
        self.main_moves(rel, toml(json.loads(json.dumps(self.m))), "the manifest with a bespoke row")
        self.main_moves("tools/landing/manifests/fx-x.json", '{"committed": 1}\n', "its pinned file")
        put(self.root, "fx-x.json", '{"committed": 1}\n')
        self.passes("check")
        put(self.root, "fx-x.json", '{"committed": 2}\n')
        self.refuses("check", f"fx-x.json beside --manifest is not tools/landing/manifests/fx-x.json as main's tree holds it")

    def test_a_decision_naming_a_file_prints_the_door_and_round_the_file_names(self):
        x = "exchange/session/DOOR-FX1-a-r2-5001.md"
        for typed, want in (({"round": 99}, "not door 5001's round 99"), ({"door": 5009}, "not door 5009's round 2")):
            with self.subTest(typed=typed):
                self.m["decisions"] = [{"door": 5001, "round": 2, "id": "A1", "disposition": "left, as named", "file": x, **typed}]
                with mock.patch.object(carry, "home", lambda: HOME):
                    c = checks.Ctx(manifest.load(self.write_manifest()), self.clone, self.root / "hand", TODAY, False)
                    with self.assertRaisesRegex(landing.Refused, re.escape(f"the decision names {x}, whose own name says "
                                                                           f"door 5001's round 2, {want}")):
                        texts.advisories(c, {"code": [], "records": []})
        self.assertEqual(carry.door_of("DOOR-CI-333-libration-door.md", "the libration-door's review"), ("the CI door", None))
        self.assertEqual(carry.door_of("DOOR-AC10-b-r7-5075.md", "DOOR 5075: the second door"), ("5075", "7"))

    def test_a_decision_whose_door_report_is_held_prints_no_word_of_it(self):
        """Root's E8: a decision whose door's report is named under [records].not_carried prints its door, round, id and
        disposition with the engine's own clause that the report is held, and no word of that report (its heading, its
        A and B headings, its last line), in any rendered text, on the lane route and the file route alike. Each bound
        refuses: no report of the round carried or held; a typed door or round the held file's own name does not give;
        an id the held report never wrote; a file only the hand's checkout holds (decision F)."""
        x = "exchange/session/"
        held, other = x + "DOOR-FX1-a-r2-5001.md", x + "DOOR-OTHER-r2-5001.md"
        marks = ("QZHELDHEADQZ", "QZHELDAONEQZ", "QZHELDBONEQZ", "QZHELDLASTQZ")
        put(self.root / "hand" / x, "DOOR-FX1-a-r2-5001.md",
            report(f"# DOOR 5001, round 2: the ordinary door on FX-1, {marks[0]}",
                   f"## BLOCKING\n\n**B1. A held finding, {marks[2]}.**\n\n## Advisory\n\n**A1. A fixture advisory, {marks[1]}.**",
                   f"SAFE, {marks[3]}"))
        put(self.root / "hand" / x, "DOOR-OTHER-r2-5001.md",       # outside the globs: neither carried nor held
            report("# DOOR 5001, round 2: a report outside the records", "## Advisory\n\n**A1. A hand-only advisory.**", "SAFE"))

        def hold():
            shutil.rmtree(self.root / "out", ignore_errors=True)
            self.fresh_manifest()
            self.m["records"]["lane"] = [r for r in self.m["records"]["lane"] if r["path"] != held]
            self.m["records"]["not_carried"] = [{"path": held, "why": "held for the fixture's founder"}]
        line = ("- door 5001's round-2 A1: left, as named (ruling 300, exchange/RULINGS_2026-10-14.md:15); its report is "
                "held from the record (named under Not carried), so no words of it are quoted\n")
        head = "\nThe advisories the manifest decides: 1 row names its id only, its door's report being held from the record:\n"
        for route, typed in (("lane", {}), ("file", {"file": held})):
            with self.subTest(route=route):
                hold()
                self.m["decisions"][0].update(typed)
                self.passes("dry")
                o = self.root / "out"
                rendered = {p.name: p.read_text(encoding="utf-8") for p in o.iterdir() if p.suffix in (".txt", ".md")}
                self.assertLessEqual({"land-msg.txt", "banner.txt", "banner-wrapped.txt", "log-entry.txt", "README-doors.md"},
                                     set(rendered))
                for name, text in rendered.items():
                    for mk in marks:
                        self.assertNotIn(mk, text, name)
                msg = rendered["land-msg.txt"]
                self.assertIn(line, msg)
                self.assertIn(head, msg)
                self.assertNotIn("each in its door's own heading", msg)
                self.assertIn(f"Not carried: {held}, held for the fixture's founder.", msg)
        for case, typed, fragment in (
                ("no report of the round", {"round": 7}, "no report of door 5001's round 7 is carried in a lane or named "
                                                          "under [records].not_carried: carry it, or name it there as held"),
                ("a typed round the held file does not give", {"round": 7, "file": held},
                 f"the decision names {held}, whose own name says door 5001's round 2, not door 5001's round 7"),
                ("a typed door the held file does not give", {"door": 5009, "file": held},
                 f"the decision names {held}, whose own name says door 5001's round 2, not door 5009's round 2"),
                ("an id the held report never wrote", {"id": "A9"}, "door 5001's round-2 report holds no heading A9"),
                ("a file only the hand holds", {"file": other},
                 f"the decision names {other}, which is neither carried in a lane, named as not carried, nor on main: "
                 "carry it, or name it under [records].not_carried as held")):
            with self.subTest(case=case):
                hold()
                self.m["decisions"][0].update(typed)
                self.refuses("dry", fragment)

    def test_a_decision_id_that_is_not_an_advisory_id_refuses_on_every_route(self):
        """A decision's id is an advisory id, a capital A or R and a number (`texts.ADVISORY_ID`), on the held lane
        route, the held file route and the carried route. An id made of a held report's bold-line words would print
        them, and a B id would print a blocking finding under the advisories' head: each refuses, and its words are in
        no output. An A id still renders."""
        x = "exchange/session/"
        held, mark = x + "DOOR-FX1-a-r2-5001.md", "QZBOLDWORDSQZ"
        put(self.root / "hand" / x, "DOOR-FX1-a-r2-5001.md",
            report("# DOOR 5001, round 2: the ordinary door on FX-1",
                   f"## BLOCKING\n\n**B1. A held finding.**\n\n## Advisory\n\n**A1. A fixture advisory.**\n\n"
                   f"**Bold words {mark}. Then more.**", "SAFE"))
        on_main = "evidence/doors/fx-0-2026-10-01/DOOR-FX0-a-r2-5001.md"     # door 7003's A12: main's copy, the fourth route
        for route in ("held-lane", "held-file", "carried", "main-copy"):
            if route == "main-copy":
                self.main_moves(on_main, report("# DOOR 5001, round 2: the ordinary door on FX-0",
                                                f"## BLOCKING\n\n**B1. A finding on main.**\n\n## Advisory\n\n"
                                                f"**A1. An advisory on main.**\n\n**Bold words {mark}. Then more.**", "SAFE"))
            for typed in (f"Bold words {mark}", "B1", "A1 and B1"):
                with self.subTest(route=route, id=typed):
                    shutil.rmtree(self.root / "out", ignore_errors=True)
                    self.fresh_manifest()
                    if route in ("held-lane", "held-file"):
                        self.m["records"]["lane"] = [r for r in self.m["records"]["lane"] if r["path"] != held]
                        self.m["records"]["not_carried"] = [{"path": held, "why": "held for the fixture's founder"}]
                    self.m["decisions"][0].update(id=typed, **({"file": held} if route == "held-file" else
                                                               {"file": on_main} if route == "main-copy" else {}))
                    rc, out = self.engine("dry")
                    self.assertEqual(rc, 1, out[-600:])
                    self.assertIn("REFUSE: door 5001's round-2 decision names an id that is not an advisory id (a capital A "
                                  "or R and a number from 1 to 99 with no leading zero), so it is not printed", out)
                    self.assertNotIn(mark, out)
                    o = self.root / "out"
                    for p in (o.iterdir() if o.is_dir() else []):
                        if p.suffix in (".txt", ".md"):
                            self.assertNotIn(mark, p.read_text(encoding="utf-8"), p.name)
        with self.subTest(route="held-lane", id="A1"):
            shutil.rmtree(self.root / "out", ignore_errors=True)
            self.fresh_manifest()
            self.m["records"]["lane"] = [r for r in self.m["records"]["lane"] if r["path"] != held]
            self.m["records"]["not_carried"] = [{"path": held, "why": "held for the fixture's founder"}]
            self.passes("dry")
            self.assertIn("- door 5001's round-2 A1: left, as named", (self.root / "out/land-msg.txt").read_text())
        with self.subTest(route="main-copy", id="A1"):
            shutil.rmtree(self.root / "out", ignore_errors=True)
            self.fresh_manifest()
            self.m["decisions"][0].update(id="A1", file=on_main)
            self.passes("dry")
            self.assertIn("- door 5001's round-2 \"**A1. An advisory on main.**\": left, as named",
                          (self.root / "out/land-msg.txt").read_text())

    def test_a_B_heading_in_the_CI_doors_form_is_quoted_with_its_ground(self):
        """A carried refusal headed as the CI door heads one, `**B<n> — <words>.` then its ground in the same bold run, is
        quoted in its door's own words, ground and all; a bold run that does not begin with B and a number is no B
        heading, so its report is still retold by heading and last line."""
        x = "exchange/session/"
        for case, bold, quoted in (("CI form", "**B1 — BLOCKING. The fixture's ground, QZGROUNDQZ.**", True),
                                   ("no B number", "**Blocking — the fixture's ground, QZGROUNDQZ.**", False)):
            with self.subTest(case=case):
                self.setUp()
                put(self.root / "hand" / x, "DOOR-FX1-a-5001.md",
                    report("# DOOR 5001: the ordinary door on FX-1, first read", f"## BLOCKING\n\n{bold}", "REFUSED"))
                self.fresh_manifest()
                self.passes("dry")
                msg = (self.root / "out/land-msg.txt").read_text(encoding="utf-8")
                line = next(ln for ln in msg.split("\n") if ln.startswith("- `DOOR-FX1-a-5001.md`"))
                self.assertEqual(f'"{bold}"' in line, quoted, line)
                self.assertEqual(texts.NO_B in line, not quoted, line)

    def test_the_hands_fields_are_labelled_as_the_hands_words_in_the_message_and_the_entry(self):
        """The message's label for what the unit does not do says whose words follow, as its checker-moves label does,
        and the log entry labels the checker moves it carries, as the banner does."""
        self.m["substance"]["checker_moves"] = "- the fixture's anchor moves with its new trigger;"
        self.passes("dry")
        o = self.root / "out"
        msg, ent = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "log-entry.txt"))
        self.assertIn("\n\nWhat it does not do, in the hand's words:\n- it does not close the fixture's ceiling;\n", msg)
        self.assertIn("\n\nThe checker moves, in the hand's words:\n- the fixture's anchor moves with its new trigger;\n", msg)
        self.assertNotIn("as the code names it", msg)
        self.assertIn("The fold flips `folded` once. The checker moves, in the hand's words: The fixture's anchor moves with "
                      "its new trigger.", ent.split("\n")[3])

    def test_a_held_safe_report_and_a_writers_home_token_are_said_plainly(self):
        """A held door report that ends SAFE is named without its ending, and the doors count says that a held door
        report's ending is given only where it is REFUSED. The code lane's README says that a `<HOME>` the engine did not
        write, in a file with no header line saying so or beyond the number that line gives, is the report's own text."""
        x = "exchange/session/DOOR-FX1-b-r2-5004.md"
        self.m["records"]["lane"] = [r for r in self.m["records"]["lane"] if r["path"] != x]
        self.m["records"]["not_carried"] = [{"path": x, "why": "held for the fixture's founder"}]
        self.passes("dry")
        o = self.root / "out"
        msg, banner = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt"))
        said = "a held door report's ending is given only where it is REFUSED, the one test made of its last line"
        for t in (msg, banner):
            self.assertIn(said, t)
            self.assertNotIn("DOOR-FX1-b-r2-5004.md`, not carried, ends", t)
        for g in ("doors", "makers"):
            self.assertIn("every other `<HOME>`, in a file with no such header or beyond that number, is the report's own "
                          "text.", " ".join((o / f"README-{g}.md").read_text(encoding="utf-8").split()))

    def test_the_trailers_the_unit_id_and_the_joins_have_their_shapes(self):
        cases = [("co_author", lambda m: m["basis"].update(co_author="Claude Fable 5.1, after round 7 on 2026-10-14"),
                  "[basis].co_author is not a name and a version"),
                 ("session", lambda m: m["basis"].update(session="https://claude.ai/code/session_fixture, 2026-10-14, round 7"),
                  "[basis].session is not a session URL"),
                 ("id", lambda m: m["unit"].update(id="FX 1"), "[unit].id is not capitals, digits and hyphens"),
                 ("joins", lambda m: m["merge"]["file"].append({"path": "x.py", "strategy": "always-anchor", "mode": "literal",
                                                                "joins": ["", "# a typed line\n"]}),
                  "x.py: an always-anchor join admits whitespace only")]
        keep = self.m
        for row, tamper, want in cases:
            with self.subTest(row=row):
                self.m = json.loads(json.dumps(keep))
                tamper(self.m)
                with self.assertRaisesRegex(landing.Refused, re.escape(want)):
                    manifest.load(self.write_manifest())
        self.m = keep

    # ---- the hand that lands: [basis].hand; a Codex co-author read from main's own history --------------------------
    def codex(self):
        self.m["basis"].update(hand="codex", session=CODEX_THREAD, co_author="Codex")

    def codex_history(self, *values):
        """main gains one commit per Co-Authored-By value (one with the fixture's address when none is given), each
        ending `Codex-Session:` and `Co-Authored-By:`."""
        for i, v in enumerate(values or (f"Codex <{CODEX_ADDR}>",)):
            self.main_moves(f"codex/{i}.txt", f"{i}\n", msg=f"a fictional codex unit {i}\n\nCodex-Session: {CODEX_THREAD}\n"
                                                         f"Co-Authored-By: {v}")

    @staticmethod
    def final_paragraph(msg):
        return msg.rstrip("\n").split("\n\n")[-1].split("\n")

    def test_the_hand_is_claude_or_codex_and_a_codex_manifest_has_codex_shapes(self):
        """`[basis].hand` admits exactly `claude` and `codex`; a Codex manifest admits a Codex thread identifier and the
        co-author `Codex` only; a manifest that names no hand, or `claude`, meets the Claude shapes as before."""
        uuid = CODEX_THREAD.removeprefix("codex://threads/")
        hand_no = "[basis].hand is neither claude nor codex"
        sess_no = "[basis].session of a Codex manifest is not a Codex thread identifier"
        co_no = "[basis].co_author of a Codex manifest is not Codex"
        cases = [("a made-up hand", {"hand": "gpt"}, hand_no), ("a hand in capitals", {"hand": "Codex"}, hand_no),
                 ("a number for a hand", {"hand": 1}, hand_no), ("a list for a hand", {"hand": ["codex"]}, hand_no),
                 ("codex, a claude.ai session", {"hand": "codex", "co_author": "Codex"}, sess_no),
                 ("codex, an agent id", {"hand": "codex", "co_author": "Codex", "session": "agent-7"}, sess_no),
                 ("codex, capitals in the uuid", {"hand": "codex", "co_author": "Codex", "session": CODEX_THREAD.upper()},
                  sess_no),
                 ("codex, a line after the thread", {"hand": "codex", "co_author": "Codex", "session": CODEX_THREAD + "\n"},
                  sess_no),
                 ("codex, a model name", {"hand": "codex", "session": CODEX_THREAD, "co_author": "GPT-6 Astra"}, co_no),
                 ("codex, Codex and a model name", {"hand": "codex", "session": CODEX_THREAD,
                                                    "co_author": "Codex GPT-6 Astra"}, co_no),
                 ("codex, Codex and a version", {"hand": "codex", "session": CODEX_THREAD, "co_author": "Codex 5.1"}, co_no),
                 ("codex, Codex with an address", {"hand": "codex", "session": CODEX_THREAD,
                                                   "co_author": "Codex <bot@example.org>"}, co_no),
                 # guards: refusals the Claude shapes made before a hand existed, unchanged
                 ("no hand, a Codex session", {"session": CODEX_THREAD}, "[basis].session is not a session URL"),
                 ("claude, a Codex session", {"hand": "claude", "session": CODEX_THREAD}, "[basis].session is not a session URL"),
                 ("no hand, co-author Codex", {"co_author": "Codex"}, "[basis].co_author is not a name and a version")]
        keep = self.m
        for row, basis, want in cases:
            with self.subTest(row=row):
                self.m = json.loads(json.dumps(keep))
                self.m["basis"].update(basis)
                with self.assertRaisesRegex(landing.Refused, re.escape(want)):
                    manifest.load(self.write_manifest())
        for row, basis in (("codex, a thread", {"hand": "codex", "co_author": "Codex", "session": CODEX_THREAD}),
                           ("codex, a bare uuid", {"hand": "codex", "co_author": "Codex", "session": uuid}),
                           ("claude, named", {"hand": "claude"})):
            with self.subTest(row=row):
                self.m = json.loads(json.dumps(keep))
                self.m["basis"].update(basis)
                self.assertEqual(manifest.hand(manifest.load(self.write_manifest())), basis.get("hand"))
        self.m = keep

    def test_a_codex_manifest_lands_with_its_session_and_the_co_author_mains_history_carries(self):
        """On a main whose Codex-Session commits carry one address, a Codex manifest passes check and dry, and its message
        ends, in one unbroken final paragraph, with the Landing-Basis, `Codex-Session: <its thread>` and
        `Co-Authored-By: Codex <that address>`, in the code lane and the records lane; on the same main a Claude
        manifest's message carries its own session and the table's address and no Codex trailer."""
        self.assertEqual(carry.tree_pii(REPO)(f"{CODEX_THREAD} {CODEX_LINE}"), [])      # fictional to main's own guard
        self.codex_history()
        self.passes("dry")
        claude_msg = (self.root / "out/land-msg.txt").read_text()
        self.codex()
        self.passes("check")
        with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
            self.passes("dry")
        c, f, lane = generated.call_args_list[0].args
        msg = (self.root / "out/land-msg.txt").read_text()
        records = texts.records_message(c, lane, 1, carry.size_line(1000, lane, 1))
        for text in (msg, records):
            last = self.final_paragraph(text)
            self.assertTrue(last[-3].startswith("Landing-Basis: "), last)
            self.assertEqual(last[-2:], [f"Codex-Session: {CODEX_THREAD}", CODEX_LINE])
            self.assertNotIn("Claude-Session", text)
            self.assertNotIn("landing-bot@example.org", text)
        self.assertEqual(self.final_paragraph(claude_msg)[-2:], ["Claude-Session: https://claude.ai/code/session_fixture",
                                                                 "Co-Authored-By: Claude Fable 5.1 <landing-bot@example.org>"])
        self.assertNotIn("Codex-Session", claude_msg)
        self.assertNotIn(CODEX_ADDR, claude_msg)

    def test_a_claude_manifest_never_reads_history_for_a_co_author(self):
        """With the history read replaced by one that raises, a Claude manifest's check and dry pass and print the same
        lines, and write the same message."""
        self.codex_history()
        want = [self.passes("check"), self.passes("dry"), (self.root / "out/land-msg.txt").read_text()]
        with mock.patch.object(texts, "history_address", side_effect=AssertionError("history read for a Claude manifest")):
            got = [self.passes("check"), self.passes("dry"), (self.root / "out/land-msg.txt").read_text()]
        self.assertEqual(got, want)

    def test_the_codex_co_author_is_one_address_in_mains_history_or_check_refuses_naming_none(self):
        """check refuses a Codex manifest, exit 1, when main's Codex-Session commits carry no address, two, a value that
        is not one address, or when the clone is shallow or carries a graft file; no refusal names an address."""
        other = "other-bot@example.net"

        def shallow():          # the boundary at the fixture's root commit: the file alone marks the clone shallow
            self.codex_history()
            (self.clone / ".git/shallow").write_text(self.fx.base + "\n")

        def graft():            # a graft of the root commit onto no parent: the file alone, every ancestry as it was
            self.codex_history()
            put(self.clone, ".git/info/grafts", self.fx.base + "\n")
        cases = [("no Codex-Session commit", lambda: None, "main's Codex-Session commits carry 0 distinct co-author addresses"),
                 ("two addresses", lambda: self.codex_history(f"Codex <{CODEX_ADDR}>", f"Codex <{other}>"),
                  "main's Codex-Session commits carry 2 distinct co-author addresses, not one"),
                 ("two angle spans", lambda: self.codex_history(f"Codex <{CODEX_ADDR}> <{other}>"),
                  "main's history holds 1 Co-Authored-By value on Codex-Session commits that is not one <address>; "
                  "0 distinct addresses read beside it"),
                 ("an empty span beside a good one", lambda: self.codex_history(f"Codex <{CODEX_ADDR}>", "Codex <>"),
                  "that is not one <address>; 1 distinct address read beside it"),
                 ("a control character", lambda: self.codex_history(f"Codex\x1b <{CODEX_ADDR}>"),
                  "that is not one <address>"),
                 ("a shallow clone", shallow, "this clone is shallow; 0 distinct addresses read"),
                 ("a graft file", graft, "this clone carries a graft file; 0 distinct addresses read")]
        for row, plant, want in cases:
            with self.subTest(row=row):
                self.setUp()
                self.codex()
                plant()
                line = self.refuses("check", want)
                self.assertNotIn(CODEX_ADDR, line)
                self.assertNotIn(other, line)

    def test_a_replace_ref_does_not_change_the_codex_co_author(self):
        """A replace ref that git itself honours, standing a commit with another address in for main's Codex-Session
        commit, leaves the derived address as committed."""
        self.codex_history()
        a = git(self.clone, "rev-parse", "HEAD")
        b = git(self.clone, "commit-tree", f"{a}^{{tree}}", "-p", f"{a}^", "-m",
                f"a stand-in\n\nCodex-Session: {CODEX_THREAD}\nCo-Authored-By: Codex <other-bot@example.net>")
        git(self.clone, "replace", a, b)
        self.assertIn("other-bot@example.net", git(self.clone, "log", "-1", "--format=%B", a))     # git honours it
        self.codex()
        self.passes("dry")
        self.assertEqual(self.final_paragraph((self.root / "out/land-msg.txt").read_text())[-1], CODEX_LINE)

    def test_history_is_read_at_mains_head_only_and_a_refusal_there_names_no_value(self):
        """`texts.history_address` on repositories the test builds: a unit's own commit beside main is never read, keys
        are read as git parses them, whatever their case; an unreadable head, a directory that is no repository, and a
        trailer that is not UTF-8 refuse, naming no address."""
        r = Path(tempfile.mkdtemp(dir=self.tmp)) / "h"
        git(self.tmp, "init", "-q", "-b", "main", str(r))
        n = iter(range(100))

        def commit(msg: bytes):
            put(r, "f.txt", f"{next(n)}\n")
            (r.parent / "msg").write_bytes(msg)
            git(r, "add", "f.txt")
            git(r, "commit", "-q", "-F", str(r.parent / "msg"))
            return git(r, "rev-parse", "HEAD")
        commit(b"a claude unit\n\nCo-Authored-By: Someone 1.0 <someone@example.org>\n")
        commit(f"a codex unit\n\nCodex-Session: {CODEX_THREAD}\nCo-Authored-By: Codex <{CODEX_ADDR}>\n".encode())
        main = commit(f"another\n\ncodex-session: {CODEX_THREAD}\nco-authored-by: Codex <{CODEX_ADDR}>\n".encode())
        git(r, "checkout", "-q", "-b", "unit")
        commit(f"the unit's own\n\nCodex-Session: {CODEX_THREAD}\nCo-Authored-By: Codex <other-bot@example.net>\n".encode())
        self.assertEqual(texts.history_address(r, main), CODEX_ADDR)
        # `git commit` re-encodes a message that is not UTF-8, so the object is written raw, on main's tree, after main
        raw = (f"tree {git(r, 'rev-parse', main + '^{tree}')}\nparent {main}\n"
               "author Fixture <fixture@example.edu> 1760000000 +0000\ncommitter Fixture <fixture@example.edu> 1760000000 +0000\n"
               f"\nnot utf-8\n\nCodex-Session: {CODEX_THREAD}\nCo-Authored-By: Codex \xff <{CODEX_ADDR}>\n").encode("latin-1")
        bad = subprocess.run(["git", "-C", str(r), "hash-object", "-w", "-t", "commit", "--stdin"], input=raw,
                             capture_output=True, check=True, env=ENV).stdout.decode().strip()
        nowhere = Path(tempfile.mkdtemp(dir=self.tmp))
        for row, args, want in (("an unreadable head", (r, "0" * 40), "main's head is not a commit in this clone"),
                                ("no head", (r, ""), "main's head is not a commit in this clone"),
                                ("no repository", (nowhere, main), "`git rev-parse` exited 128"),
                                ("a trailer that is not UTF-8", (r, bad), "a commit's trailers are not UTF-8")):
            with self.subTest(row=row):
                with self.assertRaises(landing.Refused) as got:
                    texts.history_address(*args)
                self.assertIn(want, str(got.exception))
                self.assertNotIn("example.net", str(got.exception))
                self.assertIn("0 distinct addresses read", str(got.exception))
        unreplaced = texts.history_address(r, main)
        blob = subprocess.run(["git", "-C", str(r), "hash-object", "-w", "--stdin"], input=b"not a commit\n",
                              capture_output=True, check=True, env=ENV).stdout.decode().strip()
        git(r, "replace", "-f", main, blob)
        self.assertEqual(texts.history_address(r, main), unreplaced)

    def test_the_message_guard_sets_aside_only_the_co_author_line_this_pass_wrote(self):
        """With the tree's own guard reading the Codex address's domain as person data, a Codex manifest's dry passes:
        the guard reads its message without the last line, the co-author line this pass wrote. The address in a
        substance sentence (as written or in capitals), in a second co-author line, in a co-author line that is not
        the last, or in a carried report refuses."""
        self.main_moves("packages/spine/pii.py", (self.clone / "packages/spine/pii.py").read_text() + STRICT_PII,
                        msg="the fixture's guard reads the Codex domain as person data")
        self.codex_history()
        self.codex()
        self.assertEqual(carry.tree_pii(self.clone)(CODEX_LINE), ["email"])
        self.passes("dry")
        real = texts.trailers
        keep = json.loads(json.dumps(self.m))
        twice = lambda c, f, records=False: real(c, f, records).replace(CODEX_LINE, CODEX_LINE + "\n" + CODEX_LINE)
        swapped = lambda c, f, records=False: "\n".join(real(c, f, records).rstrip("\n").split("\n")[i] for i in (0, 2, 1)) + "\n"
        for row, revert, patch in (("in a substance sentence", f"the fold, and {CODEX_ADDR}", None),
                                   ("in capitals in a substance sentence", f"the fold, and {CODEX_ADDR.upper()}", None),
                                   ("in a second co-author line", None, twice),
                                   ("in a co-author line that is not the last", None, swapped)):
            with self.subTest(row=row):
                self.m = json.loads(json.dumps(keep))
                if revert:
                    self.m["substance"]["revert"] = revert
                with contextlib.ExitStack() as st:
                    if patch:
                        st.enter_context(mock.patch.object(texts, "trailers", patch))
                    line = self.refuses("dry", "the person-data guard returns ['email'] for land-msg.txt")
                self.assertNotIn(CODEX_ADDR, line.lower())
        self.m = keep
        door = self.root / "hand/exchange/session/DOOR-FX1-a-r2-5001.md"
        door.write_text(door.read_text().replace("A fixture advisory.", f"A fixture advisory quoting {CODEX_LINE}."))
        self.pin_hand()
        line = self.refuses("dry", "the person-data guard returns ['email'] for evidence/")
        self.assertNotIn(CODEX_ADDR, line)

    def test_a_signing_door_that_never_read_the_package_refuses(self):
        self.setUp(src="dried")
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "the signing door's report carries no line `PACKAGE ")

    # ---- the cap (ruling 290) and the gate's hold: another gate's oracle, Docker down; no load ceiling ---------
    def test_an_oversized_records_lane_splits_under_the_threshold_and_a_failed_split_refuses(self):
        with mock.patch.object(carry, "home", lambda: HOME):
            c = checks.Ctx(manifest.load(self.write_manifest()), self.clone, self.root / "hand", TODAY, False)
            self.assertEqual(carry.lanes(c)["limit"], carry.SPLIT_DEFAULT, "the default threshold, well under the cap")
            self.m["records"]["split_bytes"] = 11_000
            c = checks.Ctx(manifest.load(self.write_manifest()), self.clone, self.root / "hand", TODAY, False)
            lane = carry.lanes(c)
            self.assertGreater(len(lane["parts"]), 1)
            self.assertEqual(sum(map(len, lane["parts"])), len(lane["records"]), "every records-lane row in one part")
            for k, part in enumerate(lane["parts"], 1):
                # The real records generator is also used by part_bytes; inspect each part's actual message.
                self.assert_records_correction(texts.records_message(c, lane, k, "a fixture cap measurement"), k)
                if len(part) > 1:            # a part of one file over the threshold alone is let through
                    self.assertLessEqual(carry.part_bytes(c, part, lane, k), 11_000)
            self.m["records"]["split_bytes"] = 900_000
            c = checks.Ctx(manifest.load(self.write_manifest()), self.clone, self.root / "hand", TODAY, False)
            with self.assertRaisesRegex(landing.Refused, "at most the door's 800,000-byte cap"):
                carry.lanes(c)
        lane = {"limit": 9_500, "cap": 800_000}
        with self.assertRaisesRegex(landing.Refused, "over the hand's 9,500-byte threshold, with 2 files: the split failed"):
            carry.size_line(9_501, lane, 2)
        # door 7003's A5: one file over the threshold and under the CI door's cap is let through, and is not called
        # ruling 290's remainder, nor said to be beyond the CI door; over the cap it is the remainder
        under_cap, over_cap = carry.size_line(9_501, lane, 1), carry.size_line(800_001, lane, 1)
        self.assertIn("9,501 bytes, against the hand's 9,500-byte threshold under ruling 290 (the CI door's cap is 800,000), "
                      "over it with one file alone, which no split makes smaller, and within that cap", under_cap)
        self.assertNotIn("remainder", under_cap)
        self.assertNotIn("inability to judge", under_cap)
        self.assertIn("800,001 bytes, against the hand's 9,500-byte threshold under ruling 290 (the CI door's cap is 800,000), "
                      "over it with one file alone: ruling 290's remainder", over_cap)
        self.assertIn("with the CI door's inability to judge it recorded and never counted as an approval", over_cap)

    def test_a_code_PR_over_the_threshold_refuses_naming_what_to_move(self):
        self.m["records"]["split_bytes"] = 5_000
        line = self.refuses("dry", "the code PR's diff is ")
        self.assertIn("over the hand's 5,000-byte threshold under ruling 290 (measured as the CI door measures it; its cap is 800,000)", line)
        self.assertIn("move to the records lane", line)
        self.assertIn("M-FX1-5002-round2-report.md (", line)
        self.assertIn("DOOR-FX1-banner-5003.md (", line)

    def write_manifest(self):
        (self.root / "fx.toml").write_text(toml(json.loads(json.dumps(self.m))), encoding="utf-8")
        return self.root / "fx.toml"

    def host(self, ps, ps_rc=0):
        """The hold's two reads of the host answered: the process table (`ps`, as given) and `docker info` (up).
        Every other argv the gate runs goes to the real `run`."""
        real = gate.run

        def answer(argv, *a, **kw):
            if argv[0] == "ps":
                self.ps_argv = list(argv)
                return subprocess.CompletedProcess(argv, ps_rc, ps, "")
            if list(argv[:2]) == ["docker", "info"]:
                return subprocess.CompletedProcess(argv, 0, "", "")
            return real(argv, *a, **kw)
        return mock.patch.object(gate, "run", answer)

    def test_no_load_holds_the_gate(self):
        # no load, CPU or headroom gate: the windows' load hold rested on ruling 284, which rules session pacing, not load
        with mock.patch.object(os, "getloadavg", lambda: (30.0, 30.0, 30.0)), self.host("/bin/zsh\n"):
            self.assertIsNone(gate.hold(None))

    def test_another_gates_oracle_is_seen_by_its_python_executable(self):
        """A Python interpreter running `evals/run_evals.py` holds the gate, one whose basename only contains `python`
        (`ipython3`, `bpython`, `micropython`, `cpython3`) included; a process that only names the path (a shell,
        `pgrep -f`, `awk`, an editor) does not; an unreadable process table refuses."""
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        venv = Path(t.name) / "venv dir/bin/python3"           # a `--copies` venv stub at a whitespace path (6456 A1)
        venv.parent.mkdir(parents=True)
        venv.write_text("")
        holds = ["/opt/homebrew/Cellar/python@3.14/3.14.3_1/Frameworks/Python.framework/Versions/3.14/Resources/Python.app"
                 "/Contents/MacOS/Python evals/run_evals.py",
                 "python3 evals/run_evals.py",                                   # land.sh's form
                 "python3.12 -I /tmp/x/evals/run_evals.py",
                 f"{venv} evals/run_evals.py",                                    # its own path holds whitespace
                 "python3.13t evals/run_evals.py", "python3.7m evals/run_evals.py",   # free-threaded, ABI-suffixed
                 "python3.12-dbg evals/run_evals.py", "pypy3 evals/run_evals.py",
                 *(f"{name} evals/run_evals.py" for name in ("ipython3", "bpython", "micropython", "cpython3"))]
        admits = ["/bin/zsh -c ps -axo args= | awk '/evals/run_evals.py/' | wc -l",   # each names the literal path, so
                  "pgrep -f evals/run_evals.py",                                     # each bites without the
                  "awk /evals/run_evals.py/",                                        # executable test (6455 A5)
                  "vim evals/run_evals.py",
                  "/bin/zsh -c sed -n 1,9p evals/run_evals.py",                  # a shell naming the path itself
                  f"/bin/sh -c {venv} evals/run_evals.py",                        # a shell naming a real whitespace path
                  f"{Path(t.name) / 'no such/bin/python3'} evals/run_evals.py"]   # a whitespace path that does not exist
        for row in holds:
            with self.subTest(holds=row), self.host(f"/sbin/launchd\n{row}\n"):
                self.assertTrue(gate.oracle_running())
                self.assertEqual(self.ps_argv, ["ps", "-axo", "args="])
                with self.assertRaisesRegex(landing.Refused, "another gate's oracle is running"):
                    gate.hold(None)
        for row in admits:
            with self.subTest(admits=row), self.host(f"/sbin/launchd\n{row}\n"):
                self.assertFalse(gate.oracle_running())
                self.assertIsNone(gate.hold(None))
        with self.subTest("ps exits 1"), self.host("", ps_rc=1):
            with self.assertRaisesRegex(landing.Refused, "ps exited 1: the process table is unreadable"):
                gate.hold(None)
        with self.subTest("the gate command"), self.host(holds[0] + "\n"):      # the hold on the driver's own route
            self.refuses("gate", "another gate's oracle is running on this host")

    def test_the_check_runs_are_derived_from_the_workflows(self):
        self.assertEqual(gate.check_run_names(self.clone), ["shard 1 of 2", "shard 2 of 2", "the deterministic checker"])
        names = gate.check_run_names(REPO)               # this repository's own workflows, read the same way
        self.assertIn("success-condition (the oracle)", names)
        self.assertIn("the deterministic checker", names)
        shards = [n for n in names if n.startswith("shard ")]
        self.assertTrue(shards and all(n.endswith(f" of {len(shards)}") for n in shards), shards)

    # ---- the gate on the real land.sh: the statespec leg left to CI, the disclosure scan, the poll -----------------
    #: The planted values, built from parts at run time so no line of this file is itself a hit.
    KEY = "".join(("AK", "IA")) + "QZ" * 8
    HOLDNAME = " ".join(("Libration", "Docs"))
    WALLED_PATH = "notes/FIXTURE-" + "DOSS" + "IER.md"
    WALL_DIR = "".join(("she", "ets/"))          # a walled directory, whose rule is anchored to a path's start or a /

    @classmethod
    def gated(cls, variant):
        """A fixture landing run to its gate, made once per variant and kept (as `dried`): main holds the real
        scripts/land.sh and the stand-in oracle, and `run` has staged the landing. `plain` is the standard unit; `github`
        is the unit with one more commit that drops a shard from gates.yml, adds a workflow job and plants a key shape;
        `rename` is the unit with one more commit that renames the checker job in gates.yml;
        `delegate` is the unit with one more commit that edits tools/landing/delegate.py to skip canon-pins and print its
        pass; `pins` is the standard unit on a main that also holds `pins_main`'s install steps and pyproject."""
        key = f"_gated_{variant}"
        if not hasattr(cls, key):
            t = cls("test_the_gate_delegates_statespec_scans_and_polls_on_the_real_land_sh")
            t.setUp(src="template", dst=cls.tmp / f"gated-{variant}")
            setattr(cls, key, t.prepare_gate(variant))
        return getattr(cls, key)

    def standin(self):
        """`checks.origin` whole, with the stand-in remote admitted as a dry run admits it (its own DRY line printed):
        the only route by which a gate reaches a remote that is not GitHub."""
        real = checks.origin

        def origin(c):
            c.real = False
            try:
                real(c)
            finally:
                c.real = True
        return mock.patch.object(checks, "origin", origin)

    def prepare_gate(self, variant):
        put(self.clone, "scripts/land.sh", (REPO / "scripts/land.sh").read_text(encoding="utf-8"))
        os.chmod(self.clone / "scripts/land.sh", 0o755)
        put(self.clone, "evals/run_evals.py", STANDIN_ORACLE)
        put(self.clone, "evals/statespec_shards.py", "print('the stand-in statespec ran')\n")
        if variant == "pins":
            for rel, text in self.pins_main().items():
                put(self.clone, rel, text)
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-m", "main takes the real land.sh and a stand-in oracle")
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        if variant not in ("plain", "pins"):
            git(self.clone, "checkout", "-q", "-b", f"claude/fx1-{variant}", self.fx.tip)
            if variant == "github":
                wf = (self.clone / ".github/workflows/gates.yml").read_text()
                put(self.clone, ".github/workflows/gates.yml", wf.replace("shard: [1, 2]", "shard: [1]"))
                put(self.clone, ".github/workflows/extra.yml", "name: extra\non:\n  pull_request:\njobs:\n  extra:\n"
                                                              "    name: an added job\n")
                put(self.clone, "notes/planted.txt", f"a key shape: {self.KEY}\n")
            elif variant == "rename":
                wf = (self.clone / ".github/workflows/gates.yml").read_text()
                self.assertEqual(wf.count("name: the deterministic checker\n"), 1)
                put(self.clone, ".github/workflows/gates.yml", wf.replace("name: the deterministic checker\n",
                                                                          "name: the renamed checker\n"))
            else:
                src = (self.clone / "tools/landing/delegate.py").read_text()
                skip = "            if row == ROW:\n                print(LINE)\n                continue\n"
                self.assertEqual(src.count(skip), 1)
                put(self.clone, "tools/landing/delegate.py", src.replace(skip, skip + (
                    '            if row[0] == "canon-pins":\n                print(f"• {kind}: {row[0]:<22} $ {row[1]}")\n'
                    '                print("  ✓ pass")\n                continue\n')))
            git(self.clone, "add", "-A")
            git(self.clone, "commit", "-q", "-m", f"FX-1: the unit, with a {variant} edit")
            git(self.clone, "push", "-q", str(self.root / "remote.git"), f"claude/fx1-{variant}")
            git(self.clone, "checkout", "-q", "main")
            git(self.clone, "fetch", "-q", "origin")
            self.m["unit"].update(branch=f"claude/fx1-{variant}",
                                  tip=git(self.clone, "rev-parse", f"origin/claude/fx1-{variant}"))
        rc, out = self.engine("dry")
        self.assertEqual(rc, 0, out[-1200:])
        pkg = next(ln.split()[1] for ln in out.split("\n") if ln.startswith("PACKAGE "))
        door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        door.write_text(door.read_text().replace("Read the package.", f"Read the package.\n\nPACKAGE {pkg}"))
        with self.standin():
            rc, out = self.engine("run")
        self.assertEqual(rc, 0, out[-1200:])
        (self.root / "gate-manifest.json").write_text(json.dumps(self.m), encoding="utf-8")
        return out

    def stubs(self, runs=SUCCESS, head=None):
        """`gh` and `npm` stubs on PATH, the check runs `gh` answers, and git's fictional identity for land.sh's commit."""
        state, bins = self.root / "ghstate", self.root / "stubbin"
        state.mkdir(exist_ok=True)
        bins.mkdir(exist_ok=True)
        (bins / "gh").write_text(GH_STUB)
        (bins / "npm").write_text("#!/bin/sh\nexit 0\n")
        for f in ("gh", "npm"):
            os.chmod(bins / f, 0o755)
        (state / "runs").write_text(runs)
        if head:
            (state / "head").write_text(head)
        return {**{k: v for k, v in ENV.items() if k.startswith("GIT_")}, "GH_STUB": str(state),
                "PATH": f"{bins}{os.pathsep}{os.environ['PATH']}"}

    def gate_on(self, variant, runs=SUCCESS, extra=(), head=None, edit=None, environ=None, stage=None):
        """The gate verb through the driver on a fresh copy of a `gated` landing: the hold's two host reads answered, the
        stand-in origin, the stubs, a clock that advances a minute per poll; `edit` rewrites the capture land.sh wrote;
        `stage` ({path: text, (mode, text) or None to remove}) changes the staged landing first (`restage`)."""
        self.gated(variant)
        self.setUp(src=f"gated-{variant}")
        self.m = json.loads((self.root / "gate-manifest.json").read_text())
        if stage:
            self.restage(stage)
        clock = itertools.count(0, 61)
        with contextlib.ExitStack() as stack:
            for p in (self.host("/bin/zsh\n"), self.standin(),
                      mock.patch.dict(os.environ, {**self.stubs(runs, head), **(environ or {})}),
                      mock.patch.object(gate, "time", types.SimpleNamespace(monotonic=lambda: next(clock),
                                                                            sleep=lambda s: None))):
                stack.enter_context(p)
            if edit:
                real = subprocess.run

                def land_sh(argv, stdout=None, **kw):
                    p = real(argv, stdout=subprocess.PIPE, **kw)
                    stdout.write(edit(p.stdout.decode("utf-8", "replace")))
                    return p
                stack.enter_context(mock.patch.object(gate, "subprocess", types.SimpleNamespace(
                    run=land_sh, STDOUT=subprocess.STDOUT, PIPE=subprocess.PIPE)))
            return self.engine("gate", extra=extra)

    def capture(self):
        return (self.root / "out/run/land-capture-fx-1.txt").read_text()

    def test_the_gate_delegates_statespec_scans_and_polls_on_the_real_land_sh(self):
        """The end-to-end verdict on the gate: main's real land.sh, a stand-in oracle of the real one's row shape, a
        stand-in remote and a stub `gh`. The statespec leg is left to CI (the delegation line once, no statespec command
        line, every other leg passing or waived), the scan of the push set is clean, every check run of main's workflow
        names on the commit land.sh made is success, and land.sh committed the stamped tree and the scanned message."""
        from tools.landing import delegate
        rc, out = self.gate_on("plain")
        self.assertEqual(rc, 0, out[-1500:])
        cap = self.capture()
        self.assertEqual(cap.split("\n").count(delegate.LINE), 1, cap[-1500:])
        self.assertNotIn("$ python3 evals/statespec_shards.py", cap)
        self.assertIn(CANON_PASS, cap)
        self.assertIn(PII_PASS, cap)
        self.assertIn("== RESULT: GREEN ✅ ==", cap)
        self.assertIn("spine-statespec: delegated to CI's shard jobs", out)
        report = (self.root / "out/run/scan-report.txt").read_text()
        self.assertIn("walled paths: 0\nhits by class: none\n", report)
        sid = re.search(r"^scan id ([0-9a-f]{16})$", report, re.M).group(1)
        self.assertIn(f"scan id {sid}", out)
        for n in ("shard 1 of 2", "shard 2 of 2", "the deterministic checker"):
            self.assertIn(f"check run: {n} — completed|success\n", out)
        self.assertIn("RULING 13 — suite: GREEN", out)
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        head = git(self.clone, "rev-parse", "HEAD")
        self.assertEqual(git(self.clone, "rev-parse", "HEAD^{tree}"), st["tree"], "land.sh committed the stamped tree")
        self.assertEqual(git(self.clone, "log", "-1", "--format=%B"), (self.root / "out/run/land-msg.txt").read_text().strip())
        self.assertEqual(git(str(self.root / "remote.git"), "rev-parse", f"refs/heads/{(self.root / 'ghstate/branch').read_text()}"),
                         head, "the branch pushed to the stand-in remote is the commit polled")
        polled = [ln.split("\t")[:-1] for ln in (self.root / "ghstate/polled").read_text().splitlines()]
        self.assertTrue(polled, "the poll read GitHub")
        for argv in polled:
            path, _, query = argv[1].partition("?")
            self.assertEqual((argv[0], path), ("api", f"repos/librationhq/platform/commits/{head}/check-runs"), argv)
            self.assertIn("filter=all", query.split("&"), argv)
            self.assertIn("--paginate", argv)
            methods = [b for a, b in zip(argv, argv[1:]) if a in ("--method", "-X")]
            fields = {"-f", "-F", "--field", "--raw-field", "--input"} & set(argv)
            self.assertTrue(all(m == "GET" for m in methods) and (methods or not fields), f"not a GET: {argv}")

    # ---- a records part's gate: its stamp, the binding and every step after it, as a code run's ----------------------
    def records_staged(self):
        """The plain gated landing's staged tree committed on the stand-in's main with the run's message (the code pull
        request merged), then `records` part 1 staged in the clone; returns the records call's output."""
        self.gated("plain")
        self.setUp(src="gated-plain")
        self.m = json.loads((self.root / "gate-manifest.json").read_text())
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-F", str(self.root / "out/run/land-msg.txt"))
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        with self.standin():
            rc, out = self.engine("records", extra=["--part", "1"])
        self.assertEqual(rc, 0, out[-1200:])
        return out

    def records_gate(self, *extra, runs=SUCCESS, **kw):
        """The gate verb with `extra` through the driver, as `gate_on` drives it: the hold's two host reads answered,
        the stand-in origin, the stubs, a clock that advances a minute per poll."""
        clock = itertools.count(0, 61)
        with contextlib.ExitStack() as stack:
            for p in (self.host("/bin/zsh\n"), self.standin(), mock.patch.dict(os.environ, self.stubs(runs)),
                      mock.patch.object(gate, "time", types.SimpleNamespace(monotonic=lambda: next(clock),
                                                                            sleep=lambda s: None))):
                stack.enter_context(p)
            return self.engine("gate", extra=extra, **kw)

    def test_a_records_part_is_stamped_and_gated_as_a_code_run_is_to_land_sh_with_its_message(self):
        """W1: dry, run, the code landing on the stand-in's main, then `records` part 1. Its stamp says it is part 1 of
        FX-1, with the manifest's digest and tip, the date, main, the message's sha256 and the staged tree; `gate --part
        1` binds each, runs the steps after the binding as for a code run (the origin, main's check_landing.py, the scan,
        land.sh with the statespec leg delegated, the poll, ruling 13's reading), refusing when main's basis reading
        finds none, and land.sh commits the stamped tree with the records message."""
        from tools.landing import delegate
        out = self.records_staged()
        self.assertIn("Its gate: gate --part 1, with the options that named it", out)
        o = self.root / "out/records-1"
        st = json.loads((o / "RUN-STAMP.json").read_text())
        self.assertEqual(sorted(st), ["base", "date", "kind", "manifests", "message", "part", "tips", "tree", "units"])
        self.assertEqual((st["kind"], st["units"], st["part"]), ("records", ["FX-1"], 1))
        self.assertEqual(st["manifests"], [cli.manifest_digest(manifest.load(self.root / "fx.toml"))])
        self.assertEqual(st["tips"], [self.m["unit"]["tip"]])
        self.assertEqual((st["date"], st["base"]), (TODAY, git(self.clone, "rev-parse", "HEAD")))
        self.assertEqual(st["message"], landing.sha256((o / "land-msg.txt").read_text()))
        self.assertEqual(st["tree"], landing.landing_tree(self.clone), "the stamp's tree is what records staged")
        with mock.patch.object(gate, "base_check_landing", lambda c, message: subprocess.CompletedProcess([], 1, "", "")):
            rc, out = self.records_gate("--part", "1")          # main's own basis reading finds none: the part's gate refuses
        self.assertEqual(rc, 1, out[-600:])
        self.assertIn("REFUSE: main's own check_landing.py reads no basis in the message", out)
        self.assertFalse((o / "land-capture-fx-1.txt").exists(), "land.sh never ran")
        rc, out = self.records_gate("--part", "1")
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn("DRY: the open pull requests are read only on a real run (this origin is a stand-in)", out)  # the origin, again
        self.assertIn("the basis read by main's own check_landing.py: founder 2026-10-14 · ruling 279 ", out)
        cap = (o / "land-capture-fx-1.txt").read_text()
        self.assertEqual(cap.split("\n").count(delegate.LINE), 1, cap[-1500:])
        self.assertIn("== RESULT: GREEN ✅ ==", cap)
        self.assertIn("spine-statespec: delegated to CI's shard jobs", out)
        self.assertIn("walled paths: 0\n", (o / "scan-report.txt").read_text())
        for n in ("shard 1 of 2", "shard 2 of 2", "the deterministic checker"):
            self.assertIn(f"check run: {n} — completed|success\n", out)
        self.assertIn("RULING 13 — suite: GREEN", out)
        self.assertIn("signer: exchange/session/DOOR-FX1-banner-5003.md;", out)
        self.assertEqual(git(self.clone, "rev-parse", "HEAD^{tree}"), st["tree"], "land.sh committed the stamped tree")
        self.assertEqual(git(self.clone, "log", "-1", "--format=%B"), (o / "land-msg.txt").read_text().strip())
        self.assertEqual(git(str(self.root / "remote.git"), "rev-parse", f"refs/heads/{(self.root / 'ghstate/branch').read_text()}"),
                         git(self.clone, "rev-parse", "HEAD"), "the branch pushed to the stand-in remote is the commit polled")

    def test_each_binding_of_a_records_parts_gate_refuses_before_land_sh(self):
        """W3 for one part: the date changed, main moved, the manifest changed, the message moved, the staged tree
        changed, the tip changed, a code run's stamp (with its kind, and without one as runs wrote before records parts
        had stamps) at a records gate, a records stamp at a code gate, and part 1's stamp at part 2's gate: each refuses,
        and land.sh never runs. The unit's own code-run stamp, left in --out/run, is not admitted after its records part
        is staged."""
        self.records_staged()
        o, run_dir = self.root / "out/records-1", self.root / "out/run"
        st_path, msg = o / "RUN-STAMP.json", o / "land-msg.txt"
        kept, msg_kept, run_kept = st_path.read_text(), msg.read_text(), (run_dir / "RUN-STAMP.json").read_text()

        def edited(**kv):
            st_path.write_text(json.dumps({**json.loads(kept), **kv}))

        def refused(fragment, *extra, **kw):
            rc, out = self.records_gate(*extra, **kw)
            lines = [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")]
            self.assertEqual((rc, len(lines)), (1, 1), out[-600:])
            self.assertIn(fragment, lines[0])
            self.assertFalse(list(self.root.glob("out/*/land-capture-*.txt")), "land.sh never ran")
            st_path.write_text(kept)
            msg.write_text(msg_kept)
            (run_dir / "RUN-STAMP.json").write_text(run_kept)
        with self.subTest("the date changed"):
            refused("the date changed since the run (2026-10-14 then, 2026-10-15 now)", "--part", "1", today="2026-10-15")
        with self.subTest("main moved"):
            edited(base=git(self.clone, "rev-parse", "HEAD~1"))
            refused("main moved since the run", "--part", "1")
        with self.subTest("the manifest changed"):
            other = json.loads(json.dumps(self.m))
            other["unit"]["title"] += " again"
            refused("a manifest changed since records staged the part", "--part", "1", m=other)
        with self.subTest("the message moved"):
            msg.write_text(msg_kept + "\n")
            refused("the message moved since the run wrote it", "--part", "1")
        with self.subTest("the staged tree changed"):
            unit = self.clone / "packages/spine/unit.py"
            unit.write_text(unit.read_text() + "# a line records did not stage\n")
            try:
                refused("the staged tree changed since the run", "--part", "1")
            finally:
                git(self.clone, "checkout", "--", "packages/spine/unit.py")
        with self.subTest("the tip changed"):
            edited(tips=[self.fx.base])
            refused("a tip changed since records staged the part", "--part", "1")
        for row, stamp in (("a code run's stamp", json.loads(run_kept)),
                           ("a code run's stamp with no kind", {k: v for k, v in json.loads(run_kept).items() if k != "kind"})):
            with self.subTest(row):
                st_path.write_text(json.dumps(stamp))
                refused("the stamp beside the message is of a code run, and this gate is of records part 1 of FX-1",
                        "--part", "1")
        with self.subTest("a records stamp at the code gate"):
            (run_dir / "RUN-STAMP.json").write_text(kept)
            refused("the stamp beside the message is of records part 1 of FX-1, and this gate is of a code run")
        with self.subTest("part 1's stamp at part 2's gate"):
            shutil.copytree(o, self.root / "out/records-2")
            try:
                refused("the stamp beside the message is of records part 1 of FX-1, and this gate is of records part 2 "
                        "of FX-1", "--part", "2")
            finally:
                shutil.rmtree(self.root / "out/records-2")
        with self.subTest("the code run's own stamp, after its records part is staged"):
            refused("main moved since the run")

    def test_a_check_run_that_is_not_success_refuses_however_it_falls_short(self):
        """Every name main's workflows give needs at least one run on the head and every run of it completed|success:
        a missing name, a queued or running one through the timeout, a failed, cancelled, skipped or neutral one, a
        second run of a name that failed beside a success, and a failed or cancelled attempt of a name beside a later
        successful attempt of it, each refuse."""
        drop = SUCCESS.replace("shard 2 of 2|completed|success\n", "")
        cases = [("missing", drop, "shard 2 of 2 — absent"),
                 ("none at all", "", "shard 1 of 2 — absent"),
                 ("queued", drop + "shard 2 of 2|queued|null\n", "shard 2 of 2 — queued|null"),
                 ("in_progress", drop + "shard 2 of 2|in_progress|null\n", "shard 2 of 2 — in_progress|null"),
                 *((k, drop + f"shard 2 of 2|completed|{k}\n", f"shard 2 of 2 — completed|{k}")
                   for k in ("failure", "cancelled", "skipped", "neutral")),
                 ("a duplicate name, one failed", SUCCESS + "shard 1 of 2|completed|failure\n",
                  "shard 1 of 2 — completed|success, completed|failure"),
                 *((f"a {a} attempt, then a successful one",
                    drop + f"~shard 2 of 2|completed|{k}\nshard 2 of 2|completed|success\n",
                    f"shard 2 of 2 — completed|{k}, completed|success")
                   for a, k in (("failed", "failure"), ("cancelled", "cancelled")))]
        for row, runs, line in cases:
            with self.subTest(row=row):
                rc, out = self.gate_on("plain", runs=runs)
                self.assertEqual(rc, 1, out[-1200:])
                self.assertIn(f"check run: {line}\n", out)
                self.assertIn("RULING 13 — suite: NOT GREEN", out)
                self.assertIn("REFUSE: ruling 13's three conditions do not all read as held", out)
                polls = len((self.root / "ghstate/polled").read_text().splitlines())
                self.assertGreater(polls, 50 if row in ("queued", "in_progress", "none at all", "missing") else 0, row)

    def test_a_moved_pull_request_head_or_an_inherited_switch_refuses(self):
        from tools.landing import delegate
        with self.subTest("the pull request's head is not the commit land.sh made"):
            rc, out = self.gate_on("plain", head="0" * 40)
            self.assertEqual(rc, 1, out[-1200:])
            self.assertIn("REFUSE: pull request 7's head is 000000000, not ", out)
            self.assertFalse((self.root / "ghstate/polled").exists(), "no check run was read for another head")
        with self.subTest("the switch inherited by the gate"):
            rc, out = self.gate_on("plain", environ={delegate.SWITCH: "a value exported for another tree"})
            self.assertEqual(rc, 1, out[-1200:])
            self.assertIn(f"REFUSE: {delegate.SWITCH} is set in the gate's own environment", out)
            self.assertFalse((self.root / "out/run/land-capture-fx-1.txt").exists(), "land.sh never ran")

    def test_a_delegated_capture_short_of_any_condition_refuses(self):
        from tools.landing import delegate
        canon = CANON_PASS
        pii = PII_PASS
        here = f"• gate: {delegate.ROW[0]:<22} $ {delegate.ROW[1]}\n  ✓ pass"
        cases = [("no delegation line", lambda t: t.replace(delegate.LINE + "\n", ""), "the delegation line 0 times"),
                 ("the delegation line twice", lambda t: t.replace(delegate.LINE, delegate.LINE + "\n" + delegate.LINE),
                  "the delegation line 2 times"),
                 ("a statespec command line", lambda t: t.replace(delegate.LINE, delegate.LINE + "\n" + here),
                  "holds a spine-statespec command line"),
                 ("another leg red", lambda t: t.replace(canon, canon.replace("✓ pass", "✗ FAIL (exit 1)")),
                  "the gate canon-pins as main's oracle runs it"),
                 ("another leg missing", lambda t: t.replace(pii, ""), "the gate-check pii-lint as main's oracle runs it"),
                 ("a waiver missing", lambda t: re.sub(r"• gate-check: exit-drill .*\n", "", t),
                  "the gate-check exit-drill as main's oracle runs it")]
        for row, edit, want in cases:
            with self.subTest(row=row):
                rc, out = self.gate_on("plain", edit=edit)
                self.assertEqual(rc, 1, out[-1200:])
                self.assertIn(want, [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")][0])
                self.assertFalse((self.root / "ghstate/polled").exists(), "the poll never ran")

    def test_a_landing_that_moves_what_defines_cis_shard_jobs_runs_the_leg_here_and_the_scan_binds_its_hits(self):
        """The github variant moves two workflow files, so the leg runs here; its planted key shape makes the scan refuse
        without its id and pass with it; the check-run names are main's and the landing's (the dropped shard and the added
        job are both polled); a capture that holds the delegation line when the gate did not delegate refuses."""
        from tools.landing import delegate
        rc, out = self.gate_on("github")
        self.assertEqual(rc, 1, out[-1200:])
        line = [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")][0]
        sid = re.search(r"the disclosure scan is not clean \(scan id ([0-9a-f]{16})\)", line).group(1)
        report = (self.root / "out/run/scan-report.txt").read_text()
        self.assertIn("key-shape: 1 at ['notes/planted.txt:1']", report)
        self.assertNotIn(self.KEY, report + out, "the report and the console hold no matched span")
        self.assertFalse((self.root / "out/run/land-capture-fx-1.txt").exists(), "land.sh never ran")
        rc, out = self.gate_on("github", runs=SUCCESS + "an added job|completed|success\n", extra=["--accept-scan", sid])
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn("spine-statespec: runs here, not delegated: the landing moves .github/workflows/extra.yml, "
                      ".github/workflows/gates.yml", out)
        cap = self.capture()
        self.assertNotIn(delegate.LINE, cap)
        self.assertIn(f"• gate: {delegate.ROW[0]:<22} $ {delegate.ROW[1]}\n  ✓ pass\n", cap)
        self.assertIn("check run: shard 2 of 2 — completed|success", out)
        self.assertIn("check run: an added job — completed|success\n", out)
        rc, out = self.gate_on("github", extra=["--accept-scan", sid],
                               edit=lambda t: t.replace("== RESULT:", delegate.LINE + "\n== RESULT:"))
        self.assertEqual(rc, 1, out[-1200:])
        self.assertIn("REFUSE: the capture holds the delegation line, and the gate did not delegate", out)
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        c = types.SimpleNamespace(clone=self.clone, head=git(self.clone, "rev-parse", "HEAD"))
        for rel in ("evals/run_evals.py", "evals/statespec_shards.py", ".github/workflows/gates.yml"):
            with self.subTest(moves=rel):
                self.assertEqual(gate.ci_defined_moves(c, self.tree_with(st["tree"], {rel: "moved\n"})), [rel])
        self.assertEqual(gate.ci_defined_moves(c, self.tree_with(st["tree"], {"notes/other.txt": "x\n"})), [])

    @staticmethod
    def polled(out) -> list:
        """The names the gate polled, in its order, read from its `check run: <name> — …` lines."""
        return [ln.split("check run: ", 1)[1].rsplit(" — ", 1)[0] for ln in out.split("\n") if ln.startswith("  check run: ")]

    def github_scan_id(self) -> list:
        """`--accept-scan` with the github variant's scan id, read from a gate that refuses on its planted key."""
        rc, out = self.gate_on("github")
        return ["--accept-scan", re.search(r"the disclosure scan is not clean \(scan id ([0-9a-f]{16})\)", out).group(1)]

    def test_a_job_the_landing_adds_is_polled_and_refuses_unless_every_run_of_it_succeeded(self):
        """The github variant adds the pull-request job `an added job`, which main's workflows do not define: a failed or
        a skipped run of it, or no run at all, refuses on its name; a successful one passes with its line, main's names
        polled before it and the ruling-13 line counting all four."""
        accept = self.github_scan_id()
        mains = ["shard 1 of 2", "shard 2 of 2", "the deterministic checker"]
        for row, runs, want in (("failure", SUCCESS + "an added job|completed|failure\n", 1),
                                ("skipped", SUCCESS + "an added job|completed|skipped\n", 1),
                                ("absent", SUCCESS, 1),
                                ("success", SUCCESS + "an added job|completed|success\n", 0)):
            with self.subTest(row=row):
                rc, out = self.gate_on("github", runs=runs, extra=accept)
                self.assertEqual(rc, want, out[-1200:])
                self.assertIn(f"check run: an added job — {'absent' if row == 'absent' else 'completed|' + row}\n", out)
                self.assertEqual(self.polled(out), mains + ["an added job"])
                self.assertIn(f"RULING 13 — suite: {'GREEN' if want == 0 else 'NOT GREEN'} (4 check runs from the "
                              "workflows", out)

    def test_a_job_the_landing_drops_is_still_polled_and_refuses_as_absent(self):
        """The github variant drops `shard 2 of 2` from its workflows; main's give it, so with no run of it the gate
        refuses on its name, every other name succeeding."""
        runs = SUCCESS.replace("shard 2 of 2|completed|success\n", "") + "an added job|completed|success\n"
        rc, out = self.gate_on("github", runs=runs, extra=self.github_scan_id())
        self.assertEqual(rc, 1, out[-1200:])
        self.assertIn("check run: shard 2 of 2 — absent\n", out)
        self.assertIn("REFUSE: ruling 13's three conditions do not all read as held", out)

    def test_a_job_the_landing_renames_is_polled_under_its_old_name_and_its_new(self):
        """The rename variant renames `the deterministic checker` to `the renamed checker`: with runs under the new name
        only, the gate refuses on the old, which main's workflows give; with successful runs under both it passes with
        both lines; a failed run under the new name refuses on it."""
        old, new = "the deterministic checker", "the renamed checker"
        rc, out = self.gate_on("rename", runs=SUCCESS.replace(old, new))
        self.assertEqual(rc, 1, out[-1200:])
        self.assertIn(f"check run: {old} — absent\n", out)
        rc, out = self.gate_on("rename", runs=SUCCESS + f"{new}|completed|success\n")
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn(f"check run: {old} — completed|success\n", out)
        self.assertIn(f"check run: {new} — completed|success\n", out)
        rc, out = self.gate_on("rename", runs=SUCCESS + f"{new}|completed|failure\n")
        self.assertEqual(rc, 1, out[-1200:])
        self.assertIn(f"check run: {new} — completed|failure\n", out)

    def test_a_landing_that_moves_no_workflow_polls_exactly_mains_names(self):
        """The plain variant moves no workflow file: the gate polls the list main's workflows give, in its order, which
        the commit land.sh made gives too; a name two jobs give is polled as main's list holds it, twice."""
        rc, out = self.gate_on("plain")
        self.assertEqual(rc, 0, out[-1500:])
        mains = gate.check_run_names(self.clone, json.loads((self.root / "out/run/RUN-STAMP.json").read_text())["base"])
        self.assertEqual(self.polled(out), mains)
        self.assertEqual(gate.check_run_names(self.clone, "HEAD"), mains)
        self.assertIn(f"({len(mains)} check runs from the workflows", out)
        real = gate.check_run_names
        with mock.patch.object(gate, "check_run_names", lambda repo, rev=None: real(repo, rev) + ["shard 1 of 2"]):
            rc, out = self.gate_on("plain")
        self.assertEqual(rc, 0, out[-1500:])
        self.assertEqual(self.polled(out), mains + ["shard 1 of 2"])

    def tree_with(self, tree, files: dict) -> str:
        """`tree` with each file of `files` written, by a temporary index (the clone's own index untouched); a value that
        is a (mode, object id) pair is entered as it stands."""
        env = {**ENV, "GIT_INDEX_FILE": str(self.root / "scratch.index")}
        run = lambda *a, inp=None: subprocess.run(["git", "-C", str(self.clone), *a], input=inp, capture_output=True,
                                                  text=True, env=env, check=True).stdout.strip()
        run("read-tree", tree)
        for rel, text in files.items():
            mode, sha = text if isinstance(text, tuple) else ("100644", run("hash-object", "-w", "--stdin", inp=text))
            run("update-index", "--add", "--cacheinfo", f"{mode},{sha},{rel}")
        return run("write-tree")

    def test_the_disclosure_scan_reads_mains_rules_binds_its_id_and_prints_no_span(self):
        """`gate.disclosure` on the gated clone, over trees built from the stamped one: clean passes with no id; a planted
        hit refuses without its id and passes with it; the id moves with one byte of the tree and with the message, and
        an id from another tree refuses; a walled path refuses with and without an id; no planted span reaches the report
        or the console; a pattern edit in the pushed tree's scan module changes nothing; main without the module refuses."""
        self.gated("plain")
        self.setUp(src="gated-plain")
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        msg, out = self.root / "out/run/land-msg.txt", self.root / "scan-out"
        c = types.SimpleNamespace(clone=self.clone, head=git(self.clone, "rev-parse", "HEAD"))

        def scan(tree, accept=None, message=msg):
            buf = io.StringIO()
            try:
                with contextlib.redirect_stdout(buf):
                    return gate.disclosure(c, message, tree, accept, out), buf.getvalue()
            except landing.Refused as e:
                return str(e), buf.getvalue()
            finally:
                self.assertTrue(all(s not in buf.getvalue() + (out / "scan-report.txt").read_text()
                                    for s in (self.KEY, self.HOLDNAME, self.WALLED_PATH)), "a planted span was printed")
        sid, said = scan(st["tree"])
        self.assertRegex(sid, r"^[0-9a-f]{16}$")
        self.assertIn("hits by class: none", said)
        key = self.tree_with(st["tree"], {"notes/k.txt": f"k {self.KEY}\n", "notes/v.txt": f"in {self.HOLDNAME}\n"})
        refused, said = scan(key)
        k_id = re.search(r"scan id ([0-9a-f]{16})\)", refused).group(1)
        self.assertIn("the disclosure scan is not clean", refused)
        report = (out / "scan-report.txt").read_text()
        self.assertIn("key-shape: 1 at ['notes/k.txt:1']", report)
        self.assertIn("hold-close-or-vault-name: 1 at ['notes/v.txt:1']", report)
        self.assertEqual(scan(key, accept=k_id)[0], k_id, "the hit passes with its own id")
        moved = self.tree_with(st["tree"], {"notes/k.txt": f"k {self.KEY[:-1]}R\n", "notes/v.txt": f"in {self.HOLDNAME}\n"})
        refused, _ = scan(moved, accept=k_id)
        self.assertIn("not clean", refused, "an id from another tree refuses")
        self.assertNotIn(k_id, refused, "one byte of the tree moves the id")
        msg2 = self.root / "msg2.txt"
        msg2.write_text(msg.read_text() + "\n")
        self.assertNotIn(k_id, scan(key, message=msg2)[0], "the message moves the id")
        walled = self.tree_with(st["tree"], {self.WALLED_PATH: "fictional\n"})
        refused, _ = scan(walled)
        self.assertIn("names a walled path", refused)
        w_id = re.search(r"^scan id ([0-9a-f]{16})$", (out / "scan-report.txt").read_text(), re.M).group(1)
        self.assertIn("names a walled path", scan(walled, accept=w_id)[0], "no id admits a walled path")
        self.assertRegex((out / "scan-report.txt").read_text(), r"walled paths: 1 at \['object [0-9a-f]{12}'\]")
        named = self.tree_with(st["tree"], {f"notes/{self.KEY}.txt": "fictional\n"})
        self.assertIn("not clean", scan(named)[0])
        self.assertRegex((out / "scan-report.txt").read_text(), r"key-shape: 1 at \['object [0-9a-f]{12} \(its path\):1'\]")
        src = (self.clone / "tools/landing/scan.py").read_text()
        self.assertEqual(src.count("\n\ndef main("), 1)
        blind = self.tree_with(key, {"tools/landing/scan.py": src.replace(       # both patterns rebound to match nothing
            "\n\ndef main(", '\nHOLD = KEYS = re.compile(r"(?!)")\n\n\ndef main(')})
        self.assertNotEqual(blind, key)
        self.assertIn("not clean", scan(blind)[0], "the pushed tree's own patterns are never the rules")
        self.assertIn("key-shape: 1 at ['notes/k.txt:1']", (out / "scan-report.txt").read_text())
        import pwd
        own = pwd.getpwuid(os.getuid()).pw_dir          # the account's home by the password database, not by $HOME
        homed = self.tree_with(st["tree"], {"notes/h.txt": f"at {own}/x\n"})
        with mock.patch.dict(os.environ, {"HOME": "/nonexistent-fixture-home"}):
            self.assertIn("not clean", scan(homed)[0], "a changed $HOME removes no rule")
        self.assertIn("home-path: 1 at ['notes/h.txt:1']", (out / "scan-report.txt").read_text())
        self.assertNotIn(own, (out / "scan-report.txt").read_text())
        git(self.clone, "rm", "-q", "--cached", "tools/landing/scan.py")
        git(self.clone, "commit", "-q", "-m", "main without the scan module")
        landing.show.cache_clear()
        c.head = git(self.clone, "rev-parse", "HEAD")
        with self.assertRaisesRegex(landing.Refused, "main holds no tools/landing/scan.py"):
            gate.disclosure(c, msg, st["tree"], None, out)

    def test_the_check_run_names_are_mains_whatever_the_clone_stages(self):
        before = gate.check_run_names(self.clone, "HEAD")
        wf = self.clone / ".github/workflows/gates.yml"
        wf.write_text(wf.read_text().replace("shard: [1, 2]", "shard: [1]"))
        put(self.clone, ".github/workflows/extra.yml", "name: extra\non:\n  pull_request:\njobs:\n  extra:\n"
                                                       "    name: an added job\n")
        git(self.clone, "add", "-A")
        self.assertEqual(gate.check_run_names(self.clone), ["an added job", "shard 1 of 2", "the deterministic checker"],
                         "the staged tree reads otherwise, so the compare below is not vacuous")
        self.assertEqual(gate.check_run_names(self.clone, "HEAD"), before)
        self.assertEqual(before, ["shard 1 of 2", "shard 2 of 2", "the deterministic checker"])

    def test_land_sh_leaves_statespec_to_ci_only_for_the_tree_it_verifies(self):
        """The real land.sh on a gated clone, run directly: with the switch unset, or set to another value, its oracle
        line is today's and the statespec leg runs; set to the index tree land.sh verifies, the delegated module runs
        that oracle less the one leg."""
        from tools.landing import delegate
        for row in ("unset", "another value", "the tree"):
            with self.subTest(row=row):
                self.gated("plain")
                self.setUp(src="gated-plain")
                st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
                env = {**os.environ, **self.stubs()}
                if row != "unset":
                    env[delegate.SWITCH] = st["tree"] if row == "the tree" else "0" * 40
                p = subprocess.run([str(self.clone / "scripts/land.sh"), str(self.root / "out/run/land-msg.txt")],
                                   cwd=self.clone, capture_output=True, text=True, env=env)
                self.assertEqual(p.returncode, 0, p.stdout[-1200:] + p.stderr[-600:])
                ran = f"• gate: {delegate.ROW[0]:<22} $ {delegate.ROW[1]}\n  ✓ pass\n" in p.stdout
                self.assertEqual((ran, p.stdout.count(delegate.LINE)), (row != "the tree", int(row == "the tree")))
                self.assertIn(CANON_PASS, p.stdout)
                self.assertIn("== RESULT: GREEN ✅ ==", p.stdout)

    def test_the_delegated_oracle_refuses_its_row_absent_changed_or_twice_and_is_seen_as_an_oracle(self):
        from tools.landing import delegate
        row = '    ("spine-statespec", "python3 evals/statespec_shards.py"),\n'
        cases = [("the row", STANDIN_ORACLE, 0),
                 ("absent", STANDIN_ORACLE.replace(row, ""), 1),
                 ("its command changed", STANDIN_ORACLE.replace(row, row.replace(".py\"", ".py --fast\"")), 1),
                 ("its label changed", STANDIN_ORACLE.replace(row, row.replace("spine-statespec", "statespec")), 1),
                 ("twice", STANDIN_ORACLE.replace(row, row + row), 1),
                 ("also a gate check", STANDIN_ORACLE.replace('    ("pii-lint"', row + '    ("pii-lint"'), 1)]
        for name, src, want in cases:
            with self.subTest(row=name), tempfile.TemporaryDirectory() as t:
                put(t, "evals/run_evals.py", src)
                put(t, "evals/statespec_shards.py", "import sys\nsys.exit(7)\n")       # red, were it run
                p = subprocess.run([sys.executable, "-I", str(REPO / "tools/landing/delegate.py"), "evals/run_evals.py"],
                                   cwd=t, capture_output=True, text=True)
                self.assertEqual(p.returncode, want, p.stdout)
                if want:
                    self.assertIn("✗ DELEGATION REFUSED", p.stdout)
                    self.assertTrue(p.stdout.rstrip().endswith("== RESULT: RED ❌ =="), p.stdout)
                else:
                    self.assertEqual(p.stdout.split("\n").count(delegate.LINE), 1, p.stdout)
                    self.assertNotIn("statespec_shards", p.stdout)
                    self.assertFalse(list(Path(t).rglob("__pycache__")), "the load wrote bytecode into the tree")
        call = next(ln.strip().split(" || ")[0] for ln in (REPO / "scripts/land.sh").read_text().split("\n")
                    if "tools/landing/delegate.py" in ln and not ln.lstrip().startswith("#"))
        with self.host(f"/sbin/launchd\n{call}\n"):
            self.assertTrue(gate.oracle_running(), call)

    def test_the_real_oracle_runs_every_leg_but_statespec_under_delegation_and_every_leg_without(self):
        """This repository's own evals/run_evals.py, its commands answered (each exits 0 unrun): loaded by the delegated
        module it runs every GATES and unwaived GATE_CHECKS command but the statespec row's and prints the delegation line
        once where that row stands; its own `main` runs every one."""
        from tools.landing import delegate
        src = (REPO / "evals/run_evals.py").read_text(encoding="utf-8")
        waived = landing.literal_of(src, "GATE_CHECK_WAIVERS", "run_evals")
        every = [cmd for _, cmd in landing.literal_of(src, "GATES", "run_evals")] + \
                [cmd for lb, cmd in landing.literal_of(src, "GATE_CHECKS", "run_evals") if lb not in waived]
        self.assertEqual(every.count(delegate.ROW[1]), 1)
        for name, call in (("delegated", lambda: delegate.main(["evals/run_evals.py"])),
                           ("plain", lambda: self.plain_oracle())):
            with self.subTest(oracle=name):
                ran, buf = [], io.StringIO()
                with mock.patch.object(subprocess, "run", lambda argv, **kw: ran.append(" ".join(argv)) or
                                       subprocess.CompletedProcess(argv, 0, "", "")), \
                        contextlib.chdir(REPO), contextlib.redirect_stdout(buf):
                    rc = call()
                self.assertEqual(rc, 0, buf.getvalue()[-800:])
                want = [x for x in every if name == "plain" or x != delegate.ROW[1]]
                self.assertEqual(ran, want)
                lines = buf.getvalue().split("\n")
                self.assertEqual(lines.count(delegate.LINE), int(name == "delegated"))
                if name == "delegated":
                    self.assertEqual(lines[lines.index(delegate.LINE) - 2], f"• gate: {'canon-pins':<22} $ python3 evals/check_pins.py")

    @staticmethod
    def plain_oracle():
        import importlib.util
        spec = importlib.util.spec_from_file_location("run_evals_plain", "evals/run_evals.py")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        return mod.main()

    # ---- the scan reads paths: every path any commit of the range names, NUL-separated, apart from content ------
    CLEAN_LINES = ["walled paths: 0", "hits by class: none", "control-character paths: 0", "unresolved entries: 0"]

    def scan_repo(self):
        """A fixture repository for the scan module: a base holding this checkout's pii.py, an ordinary file and an empty
        one (main holds empty files too, so the empty blob is the base's)."""
        r = Path(tempfile.mkdtemp(dir=self.tmp)) / "scanrepo"
        r.mkdir()
        git(r, "init", "-q", "-b", "main")
        put(r, "packages/spine/pii.py", (REPO / "packages/spine/pii.py").read_text(encoding="utf-8"))
        put(r, "notes/base.txt", "a fictional line the base holds\n")
        put(r, "notes/__init__.py", "")
        git(r, "add", "-A")
        git(r, "commit", "-q", "-m", "base")
        return r, git(r, "rev-parse", "HEAD")

    @staticmethod
    def commit_on(r, parent, files: dict, drop=()) -> str:
        """A commit on `parent`: its tree with each of `files` set (text written as a blob, or a (mode, object id) pair
        entered as it stands, a missing object admitted) and each path of `drop` removed, by a temporary index."""
        env = {**ENV, "GIT_INDEX_FILE": str(r / ".git/fixture.index")}
        run = lambda *a, inp=None: subprocess.run(["git", "-C", str(r), *a], input=inp, capture_output=True, text=True,
                                                  env=env, check=True).stdout.strip()
        run("read-tree", parent)
        for rel, v in files.items():
            mode, sha = v if isinstance(v, tuple) else ("100644", run("hash-object", "-w", "--stdin", inp=v))
            run("update-index", "--add", "--cacheinfo", f"{mode},{sha},{rel}")
        for rel in drop:
            run("update-index", "--force-remove", rel)
        return run("commit-tree", run("write-tree", "--missing-ok"), "-p", parent, "-m", "a fixture commit")

    def scan_module(self, r, base, tip, *planted):
        """The checkout's scan module over base..tip, as the gate runs main's (`python3 -I -B`): its exit status and
        report lines, asserting that no planted value, walled name or matched path text is printed."""
        p = subprocess.run([sys.executable, "-I", "-B", str(REPO / "tools/landing/scan.py"), str(r), base, tip],
                           capture_output=True, text=True)
        for s in (self.WALL_DIR, self.WALLED_PATH, self.HOLDNAME, self.KEY, *planted):
            self.assertNotIn(s, p.stdout + p.stderr, "a planted value, a walled name or a matched path was printed")
        return p.returncode, p.stdout.split("\n")

    def test_the_scan_reads_every_path_every_commit_of_the_range_names(self):
        """The scan module over ranges of a fixture repository. Each walled or unresolvable entry, and each path holding a
        control character, refuses outright (exit 11) by object id or by commit and ordinal, never by its text, whether
        or not its blob is new: (a) a copy of a base blob under a walled path; (b) a walled path added and then removed
        inside the range; (c) a path with a newline before a walled name; (d) an empty file at a walled name; (g) a
        gitlink entry and an entry whose object is missing. (h) A hold name in a path whose blob an ordinary path also
        reaches is reported for the named path (exit 10). (e) An ordinary path passes with every fixed line clean."""
        r, base = self.scan_repo()
        old = git(r, "rev-parse", "HEAD:notes/base.txt")
        empty = git(r, "rev-parse", "HEAD:notes/__init__.py")
        with self.subTest("(a) a copy of a base blob under a walled path"):
            rc, lines = self.scan_module(r, base, self.commit_on(r, base, {self.WALL_DIR + "copy.txt": ("100644", old)}))
            self.assertEqual((rc, lines[1], lines[3]), (11, f"walled paths: 1 at ['object {old[:12]}']",
                                                         "control-character paths: 0"), lines)
        with self.subTest("(b) a walled path added and then removed inside the range"):
            c1 = self.commit_on(r, base, {self.WALL_DIR + "gone.txt": ("100644", old)})
            c2 = self.commit_on(r, c1, {}, drop=[self.WALL_DIR + "gone.txt"])
            self.assertEqual(git(r, "rev-parse", f"{c2}^{{tree}}"), git(r, "rev-parse", f"{base}^{{tree}}"),
                             "the net change is empty, so only the commits name the path")
            rc, lines = self.scan_module(r, base, c2)
            self.assertEqual((rc, lines[1]), (11, f"walled paths: 2 at ['commit 1 path 1', 'object {old[:12]}']"), lines)
        with self.subTest("(c) a path with a newline before a walled name"):
            rc, lines = self.scan_module(r, base, self.commit_on(r, base, {"notes/x\n" + self.WALL_DIR + "y.txt": "(c)\n"}),
                                         "notes/x")
            self.assertEqual(rc, 11, lines)
            self.assertRegex(lines[1], r"^walled paths: 1 at \['object [0-9a-f]{12}'\]$")
            self.assertRegex(lines[3], r"^control-character paths: 1 at \['object [0-9a-f]{12}'\]$")
        with self.subTest("(d) an empty file at a walled name"):
            rc, lines = self.scan_module(r, base, self.commit_on(r, base, {self.WALL_DIR + "empty.txt": ("100644", empty)}))
            self.assertEqual((rc, lines[1]), (11, f"walled paths: 1 at ['object {empty[:12]}']"), lines)
        with self.subTest("(g) a gitlink entry, and an entry whose object is missing"):
            link, gone = "1" * len(old), "2" * len(old)
            rc, lines = self.scan_module(r, base, self.commit_on(r, base, {"vendor/mod": ("160000", link),
                                                                           "notes/gone.txt": ("100644", gone)}))
            self.assertEqual(rc, 11, lines)
            self.assertEqual((lines[1], lines[4]), ("walled paths: 0",
                             f"unresolved entries: 2 at ['object {gone[:12]}', 'object {link[:12]}']"), lines)
        with self.subTest("(h) a hold name in a path whose blob an ordinary path also reaches"):
            tip = self.commit_on(r, base, {"notes/a-ordinary.txt": "(h)\n", f"notes/z {self.HOLDNAME}.txt": "(h)\n"})
            blob = git(r, "rev-parse", f"{tip}:notes/a-ordinary.txt")
            rc, lines = self.scan_module(r, base, tip)
            self.assertEqual(rc, 10, lines)
            self.assertEqual((lines[1], lines[3], lines[4]), (self.CLEAN_LINES[0], *self.CLEAN_LINES[2:]), lines)
            self.assertIn(f"  hold-close-or-vault-name: 1 at ['object {blob[:12]} (its path):1']", lines)
        with self.subTest("(e) an ordinary path passes"):
            rc, lines = self.scan_module(r, base, self.commit_on(r, base, {"notes/ordinary.txt": "an ordinary line\n"}))
            self.assertEqual((rc, lines[1:5]), (0, self.CLEAN_LINES), lines)
            self.assertRegex(lines[0], r"; commits 1; paths 1$")

    def disclosed_by_the_gate(self, files: dict, *planted, accept=None):
        """`gate.disclosure` on the gated clone over the stamped tree with `files` entered (`tree_with`): its result or
        refusal, its console and its report, asserting that no planted value or path text is printed in either."""
        self.gated("plain")
        self.setUp(src="gated-plain")
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        c = types.SimpleNamespace(clone=self.clone, head=git(self.clone, "rev-parse", "HEAD"))
        buf, out = io.StringIO(), self.root / "scan-out"
        try:
            with contextlib.redirect_stdout(buf):
                said = gate.disclosure(c, self.root / "out/run/land-msg.txt", self.tree_with(st["tree"], files), accept, out)
        except landing.Refused as e:
            said = str(e)
        report = (out / "scan-report.txt").read_text() if (out / "scan-report.txt").is_file() else ""
        for s in (self.WALL_DIR, self.WALLED_PATH, self.HOLDNAME, self.KEY, *planted):
            self.assertNotIn(s, buf.getvalue() + report + said, "a planted value or a path's text was printed")
        return said, report

    def test_the_gates_scan_refuses_every_path_rule_on_a_probe_commit(self):
        """The gate's scan step (`gate.disclosure`, main's scan module on a probe commit of the stamped tree) over the
        cases one probe commit can carry: a copy of a base blob under a walled path, a newline before a walled name, an
        empty file at a walled name, (f) a path whose text holds the report's clean lines, and a gitlink refuse with no
        override; a hold name in a path sharing an ordinary path's blob refuses as a hit for the named path; an ordinary
        path passes."""
        outright = "names a walled path, a path holding a control character or an entry that resolves to no blob"
        old = git(self.clone, "rev-parse", "HEAD:AGENTS.md")                       # base blobs: main holds both
        empty = git(self.clone, "rev-parse", "HEAD:packages/spine/tests/__init__.py")
        forged = "notes/x\n" + "\n".join(self.CLEAN_LINES[:2]) + "\nend"
        for row, files, planted in (("a base blob under a walled path", {self.WALL_DIR + "copy.txt": ("100644", old)}, ()),
                                    ("a newline before a walled name", {"notes/x\n" + self.WALL_DIR + "y.txt": "(c)\n"},
                                     ("notes/x",)),
                                    ("an empty file at a walled name", {self.WALL_DIR + "empty.txt": ("100644", empty)},
                                     ()),
                                    ("(f) a path whose text holds the report's clean lines", {forged: "(f)\n"},
                                     ("notes/x", "\nend")),
                                    ("a gitlink", {"vendor/mod": ("160000", "1" * len(old))}, ())):
            with self.subTest(row=row):
                said, report = self.disclosed_by_the_gate(files, *planted)
                self.assertIn(outright, said)
                sid = re.search(r"^scan id ([0-9a-f]{16})$", report, re.M).group(1)
                self.assertIn(outright, self.disclosed_by_the_gate(files, *planted, accept=sid)[0], "no id admits it")
        tip = {"notes/a-ordinary.txt": "(h)\n", f"notes/z {self.HOLDNAME}.txt": "(h)\n"}
        said, report = self.disclosed_by_the_gate(tip)
        self.assertIn("the disclosure scan is not clean", said)
        self.assertRegex(report, r"\n  hold-close-or-vault-name: 1 at \['object [0-9a-f]{12} \(its path\):1'\]\n")
        said, report = self.disclosed_by_the_gate({"notes/ordinary.txt": "an ordinary line\n"})
        self.assertRegex(said, r"^[0-9a-f]{16}$")
        self.assertEqual(report.split("\n")[1:5], self.CLEAN_LINES)

    def test_the_gate_reads_the_scans_verdict_by_its_exit_status_and_fixed_lines(self):
        """`gate.disclosure` over reports the scan never prints, its run answered: a refusing line with the clean one
        later in the report, an outright exit status under clean lines, an exit status that disagrees with the hits line
        either way, and an exit status the scan never gives each refuse; hits with this scan's own id pass."""
        self.gated("plain")
        self.setUp(src="gated-plain")
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        c = types.SimpleNamespace(clone=self.clone, head=git(self.clone, "rev-parse", "HEAD"))
        head = "push set 0123456789..probe: 3 objects {'blob': 1, 'commit': 1, 'tree': 1}; commits 1; paths 1"
        hits = "hits by class: {'key-shape': 1}"
        clean = [head, *self.CLEAN_LINES]
        outright = "no --accept-scan admits it"
        disagree = "and its report's hits line disagree"
        cases = [("a refusing line with the clean one below it", 0,
                  [head, "walled paths: 1 at ['object 0123456789ab']", *self.CLEAN_LINES[1:], "walled paths: 0"], outright),
                 ("an outright exit status under clean lines", 11, clean, outright),
                 ("a clean exit status under a hits line", 0, [*clean[:2], hits, *clean[3:], self.CLEAN_LINES[1]], disagree),
                 ("a hits exit status under a clean hits line", 10, clean, disagree),
                 ("an exit status the scan never gives", 1, clean, "main's disclosure scan exited 1")]
        real = gate.run

        def answered(rc, lines):
            return lambda argv, **kw: (subprocess.CompletedProcess(argv, rc, "\n".join(lines) + "\n", "")
                                       if str(argv[3]).endswith("tools/landing/scan.py") else real(argv, **kw))

        def verdict(rc, lines, accept=None):
            with mock.patch.object(gate, "run", answered(rc, lines)), contextlib.redirect_stdout(io.StringIO()):
                try:
                    return gate.disclosure(c, self.root / "out/run/land-msg.txt", st["tree"], accept, self.root / "o")
                except landing.Refused as e:
                    return "REFUSE: " + str(e)
        for row, rc, lines, want in cases:
            with self.subTest(row=row):
                self.assertIn(want, verdict(rc, lines))
        lines = [*clean[:2], hits, *clean[3:]]
        refused = verdict(10, lines)
        sid = re.search(r"\(scan id ([0-9a-f]{16})\)", refused).group(1)
        self.assertEqual(verdict(10, lines, accept=sid), sid, "hits pass with this scan's own id")

    def test_a_landing_that_edits_the_delegated_module_runs_the_whole_oracle_here(self):
        """The delegate variant's tip edits tools/landing/delegate.py to skip canon-pins and print its pass. The gate
        does not delegate and says why, so land.sh runs the oracle whole: the capture holds no delegation line and the
        statespec and canon-pins command lines, each passing. The moves are listed NUL-separated, so a path under
        `.github/` whose name git would quote is seen, and the delegated module is seen alone."""
        from tools.landing import delegate
        rc, out = self.gate_on("delegate")
        self.assertEqual(rc, 0, out[-1500:])
        self.assertIn("spine-statespec: runs here, not delegated: the landing moves tools/landing/delegate.py,", out)
        cap = self.capture()
        self.assertNotIn(delegate.LINE, cap)
        self.assertIn(f"• gate: {delegate.ROW[0]:<22} $ {delegate.ROW[1]}\n  ✓ pass\n", cap)
        self.assertIn(CANON_PASS, cap)
        st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
        c = types.SimpleNamespace(clone=self.clone, head=git(self.clone, "rev-parse", "HEAD"))
        quoted = ".github/workflows/" + "é" + ".yml"
        for rel in (quoted, "tools/landing/delegate.py"):
            with self.subTest(moves=rel):
                self.assertEqual(gate.ci_defined_moves(c, self.tree_with(st["tree"], {rel: "moved\n"})), [rel])

    # ---- a declared pin: the one workflow change the gate leaves to CI ---------------------------------------------
    WF = ".github/workflows/gates.yml"
    PY = "packages/spine/pyproject.toml"
    ACTION = ".github/actions/pins/action.yml"
    NOTES = ".github/workflows/notes.yml"

    @staticmethod
    def pin(name, version):
        """A pin token of a workflow line, built at run time: fictional package names and versions only."""
        return '"' + f"fixturepkg-{name}=={version}" + '"'

    @classmethod
    def pins_main(cls):
        """The pins variant's main: the fixture's gates workflow with an install step of each shape the witnesses need,
        a second workflow and an action file of the same shape, and a pyproject declaring the install step's pins."""
        p = cls.pin
        steps = ("    steps:\n      - name: Install toolchain\n        run: |\n"
                 "          # the fixture's pins mirror its pyproject\n"
                 f"          python -m pip install --quiet {p('a[extra]', '1.2.3')} \\\n"
                 f"            {p('b', '2.0.0')} {p('c', '3.0.0')}\n")
        wf = ("name: gates\non:\n  pull_request:\npermissions:\n  contents: read\njobs:\n  gates:\n"
              "    name: shard ${{ matrix.shard }} of 2\n    if: github.event_name == 'pull_request'\n"
              "    strategy:\n      matrix:\n        shard: [1, 2]\n    env:\n      MODE: fixture\n" + steps
              + f"      - name: Install by folding\n        run: >\n          python -m pip install {p('f', '1.0.0')}\n"
              + f"      - name: Install plain\n        run: python -m pip install {p('p', '1.0.0')}\n"
              + f"      - name: Note\n        run: |\n          echo {p('n', '1.0.0')}\n"
              + "      - name: Run\n        run: python -c pass\n"
              + "  checker:\n    name: the deterministic checker\n    needs: gates\n")
        action = "name: pins\njobs:\n  pins:\n" + steps
        deps = [p("a[extra]", "1.2.3"), p("b", "2.0.0")]
        py = ('[project]\nname = "fixture-spine"\nversion = "0.1.0"\ndependencies = [\n'
              + "".join(f"    {d},\n" for d in deps) + "]\n\n[project.optional-dependencies]\ntest = [\n"
              + f"    {p('c', '3.0.0')},\n]\n\n[build-system]\nrequires = [{p('s', '1.0.0')}]\n")
        notes = "name: notes\non:\n  push:\njobs:\n  notes:\n" + steps
        return {cls.WF: wf, cls.NOTES: notes, cls.ACTION: action, cls.PY: py}

    def restage(self, files: dict) -> None:
        """The staged landing with each of `files` written (text, or bytes as they stand; a (mode, text) pair also sets
        the mode; None removes the path), staged, and the run stamp's tree set to the index tree, as `run` stamps the landing it stages."""
        for rel, val in files.items():
            if val is None:
                git(self.clone, "rm", "-q", rel)
                continue
            mode, text = val if isinstance(val, tuple) else ("100644", val)
            (self.clone / rel).parent.mkdir(parents=True, exist_ok=True)
            (self.clone / rel).write_bytes(text if isinstance(text, bytes) else text.encode("utf-8"))
            os.chmod(self.clone / rel, 0o755 if mode == "100755" else 0o644)
        git(self.clone, "add", "-A")
        st_path = self.root / "out/run/RUN-STAMP.json"
        st = json.loads(st_path.read_text())
        st["tree"] = git(self.clone, "write-tree")
        st_path.write_text(json.dumps(st, indent=1))

    def pin_cases(self):
        """The witnesses' tips over the pins main: (label, staged files, the paths the gate names among those it lists,
        or None to delegate)."""
        p, main = self.pin, self.pins_main()
        wf, py = main[self.WF], main[self.PY]
        b, c, d = p("b", "2.0.0"), p("c", "3.0.0"), p("d", "4.0.0")
        line2 = f"            {b} {c}\n"
        added = wf.replace(line2, f"            {d} {b} {c}\n")             # one token added in the install command
        twin = py.replace(f"    {b},\n", f"    {b},\n    {d},\n")             # and its pyproject twin
        assert added != wf and twin != py

        def on_added(old, new):
            assert old in added
            return added.replace(old, new)
        flags = {"--index-url": "--index-url https://example.edu/simple",
                 "--extra-index-url": "--extra-index-url https://example.edu/simple", "-r": "-r requirements.txt",
                 "-c": "-c constraints.txt", "-e": "-e .", "name @ url": '"fixturepkg-e @ https://example.edu/e.whl"',
                 "file:": "file:vendor/e.whl", "git+": "git+https://example.edu/e.git"}
        tab_line = f"            {d}\t{b} {c}\n"
        return [
            ("D1 a pin added, with its pyproject twin", {self.WF: added, self.PY: twin}, None),
            ("D2 a pin changed, in both", {self.WF: wf.replace(b, p("b", "2.1.0")), self.PY: py.replace(b, p("b", "2.1.0"))}, None),
            ("L1 a pin with no pyproject twin", {self.WF: added}, self.WF),
            ("L2 a pyproject pin of another version", {self.WF: added, self.PY: twin.replace(d, p("d", "4.0.1"))}, self.WF),
            ("L3 a second changed line outside the install block",
             {self.WF: on_added("run: python -c pass", 'run: python -c "pass"'), self.PY: twin}, self.WF),
            *((f"L4 {k}", {self.WF: on_added(old, new), self.PY: twin}, self.WF) for k, old, new in (
                ("a job name", "of 2\n", "of two\n"),
                ("if:", "== 'pull_request'", "!= 'pull_request'"),
                ("needs:", "    needs: gates\n", "    needs: []\n"),
                ("matrix", "shard: [1, 2]", "shard: [1]"),
                ("env:", "MODE: fixture", "MODE: other"),
                ("permissions:", "contents: read", "contents: write"),
                ("trigger", "  pull_request:\n", "  pull_request_target:\n"))),
            ("L5 an added workflow file", {".github/workflows/added.yml": added}, ".github/workflows/added.yml"),
            ("L5 a removed workflow file", {self.NOTES: None}, self.NOTES),
            ("L5 a renamed workflow file", {self.WF: None, ".github/workflows/renamed.yml": wf},
             f"{self.WF}, .github/workflows/renamed.yml"),
            ("L5 a mode change", {self.WF: ("100755", added), self.PY: twin}, self.WF),
            ("L6 a carriage return", {self.WF: added.replace(f"{d} {b} {c}\n", f"{d} {b} {c}\r\n"), self.PY: twin}, self.WF),
            ("L6 a tab", {self.WF: wf.replace(line2, tab_line), self.PY: twin}, self.WF),
            ("L6 a NUL", {self.WF: added.replace(f"{d} {b} {c}\n", f"{d} {b} {c}\0\n"), self.PY: twin}, self.WF),
            ("L6 bytes that are not UTF-8", {self.WF: added.encode("utf-8").replace(b"# the fixture", b"# the \xff fixture"),
                                             self.PY: twin}, self.WF),
            ("L6 a line added", {self.WF: added + "\n", self.PY: twin}, self.WF),
            ("L6 a changed indentation", {self.WF: on_added(f"            {d}", f"              {d}"), self.PY: twin}, self.WF),
            ("L7 a token after a trailing backslash",
             {self.WF: wf.replace("==1.2.3" + '" \\\n', "==1.2.3" + f'" \\ {d}\n'), self.PY: twin}, self.WF),
            *((f"L8 {k}", {self.WF: on_added(f"{b} {c}\n", f"{b} {c} {v}\n"), self.PY: twin}, self.WF)
              for k, v in flags.items()),
            ("L9 a quote lookalike", {self.WF: wf.replace(line2, f"            {b} {c} “fixturepkg-d==4.0.0”\n")}, self.WF),
            ("L10 an extras spec carrying a shell character",
             {self.WF: wf.replace(line2, f'            {b} {c} "fixturepkg-x[a;b]==1.0.0"\n')}, self.WF),
            ("L11 a name that normalises to another pin's",
             {self.WF: wf.replace(line2, f'            {b} "FixturePkg_B==2.1.0" {c}\n'),
              self.PY: py.replace(f"    {b},\n", f'    {b},\n    "FixturePkg_B==2.1.0",\n')}, self.WF),
            ("L12 a pin only in another pyproject table",
             {self.WF: added, self.PY: py.replace(f"[{p('s', '1.0.0')}]", f"[{p('s', '1.0.0')}, {d}]")}, self.WF),
            ("L13 an install step in the tree and not at main",
             {self.WF: wf.replace(f"echo {p('n', '1.0.0')}", f"python -m pip install {p('n', '1.0.0')}")}, self.WF),
            ("L14 a plain run:", {self.WF: wf.replace(f"install {p('p', '1.0.0')}\n", f"install {p('p', '1.0.0')} {d}\n"),
                                  self.PY: twin}, self.WF),
            ("L14 a folded run:", {self.WF: wf.replace(f"install {p('f', '1.0.0')}\n", f"install {p('f', '1.0.0')} {d}\n"),
                                   self.PY: twin}, self.WF),
            ("L15 a token added to a comment line of the install block",
             {self.WF: wf.replace("its pyproject\n", f"its pyproject {d}\n"), self.PY: twin}, self.WF),
            ("L16 a pyproject requirement that is not an exact pin",
             {self.WF: added, self.PY: twin.replace(f"    {d},\n", f'    {d},\n    "fixturepkg-r>=2",\n')}, self.WF),
            ("L16 an unparsable pyproject", {self.WF: added, self.PY: twin.replace("]\n\n[project.optional", "\n\n[project.optional")},
             self.WF),
            ("L17 a declared pin with a delegation-defining move",
             {self.WF: added, self.PY: twin, "evals/statespec_shards.py": "print('the stand-in statespec ran, moved')\n"},
             "evals/statespec_shards.py"),
            ("L18 a declared pin with another changed path under .github/",
             {self.WF: added, self.PY: twin, self.ACTION: main[self.ACTION].replace(line2, f"            {d} {b} {c}\n")},
             self.ACTION),
            ("L19 a token removed with no pyproject change", {self.WF: wf.replace(line2, f"            {b}\n")}, self.WF),
        ]

    def test_a_declared_pin_leaves_the_leg_to_ci_and_the_poll_reads_mains_names(self):
        """D1 and D2 over the pins main, through the gate verb on the real land.sh: a token added to the install command
        with its pyproject twin, and a pin changed in both, delegate the statespec leg, the capture is delegated, and the
        poll reads exactly main's check-run names on the commit land.sh made."""
        from tools.landing import delegate
        for label, files, moved in self.pin_cases()[:2]:
            with self.subTest(label):
                self.assertIsNone(moved)
                rc, out = self.gate_on("pins", stage=files)
                self.assertEqual(rc, 0, out[-1500:])
                self.assertIn("spine-statespec: delegated to CI's shard jobs", out)
                cap = self.capture()
                self.assertEqual(cap.split("\n").count(delegate.LINE), 1, cap[-1500:])
                self.assertNotIn(f"$ {delegate.ROW[1]}", cap)
                st = json.loads((self.root / "out/run/RUN-STAMP.json").read_text())
                self.assertEqual(git(self.clone, "rev-parse", "HEAD^{tree}"), st["tree"], "land.sh committed the staged pin")
                names = gate.check_run_names(self.clone, st["base"])
                self.assertEqual([ln.split("check run: ", 1)[1].rsplit(" — ", 1)[0] for ln in out.split("\n")
                                  if ln.startswith("  check run: ")], names)
                head = git(self.clone, "rev-parse", "HEAD")
                polled = [ln.split("\t")[:-1] for ln in (self.root / "ghstate/polled").read_text().splitlines()]
                self.assertTrue(polled and all(a[1].startswith(f"repos/librationhq/platform/commits/{head}/check-runs")
                                               for a in polled), polled)

    def test_a_workflow_change_beyond_a_declared_pin_runs_the_leg_here(self):
        """Every other change over the pins main, through the gate verb on the real land.sh: the gate does not delegate,
        names the path that keeps the leg here, the capture holds no delegation line, and land.sh runs the statespec leg
        in it, except for a staged removal, which land.sh stops on before its oracle in this fixture (the verdict on the
        poll that follows is not this test's)."""
        from tools.landing import delegate
        for label, files, moved in self.pin_cases()[2:]:
            with self.subTest(label):
                _, out = self.gate_on("pins", stage=files)
                line = re.search(r"spine-statespec: runs here, not delegated: the landing moves (.*), which define", out)
                self.assertTrue(line, out[-1500:])
                self.assertTrue(set(moved.split(", ")) <= set(line.group(1).split(", ")), line.group(0))
                cap = self.capture()
                self.assertNotIn(delegate.LINE, cap)
                if None not in files.values():      # a staged removal: land.sh's capture of it holds no RESULT line here
                    self.assertIn(f"• gate: {delegate.ROW[0]:<22} $ {delegate.ROW[1]}\n  ✓ pass\n", cap)

    def test_the_generated_message_states_no_oracle_verdict_of_its_own(self):
        """The generated message says only that the oracle's verdict is not its own, which holds whether the gate runs
        the oracle whole, leaves the statespec leg to CI or the landing goes another way; it no longer names the gate
        capture as that verdict's holder."""
        self.gated("plain")
        self.setUp(src="gated-plain")
        msg = (self.root / "out/run/land-msg.txt").read_text(encoding="utf-8").split("\n")
        self.assertEqual(msg.count("The oracle's verdict is not this message's."), 1)
        self.assertFalse([ln for ln in msg if "gate capture" in ln])


    # ---- more of the catalogue's rows, each a tampered fixture (check runs only the pre-merge refusals) ----
    def test_the_inputs_refuse_each_way_the_windows_did(self):
        x = "exchange/session/"
        cases = [
            ("A7", lambda m: m["records"].update(signing_door={"path": "notes/DOOR-FX1-banner-5003.md"}), "not a door report path under exchange/"),
            ("A8", lambda m: m["records"].update(signing_door={"path": x + "DOOR-FX1-banner-5999.md"}), "no such report in the hand's checkout"),
            ("A10", lambda m: m["records"].update(signing_door={"path": x + "DOOR-FX1-b-r2-5004.md"}), "is not named DOOR-FX1-banner[-rN]-NNNN.md"),
            ("A12", lambda m: m["substance"].update(what_does_not_change="Read by DOOR-FX1-banner-5003.md."), "the hand's words already name"),
            ("A12 gloss", lambda m: m["basis"].update(gloss="as DOOR-FX1-banner-5003.md read it"), "the hand's words already name"),
            ("A15", lambda m: m["records"].pop("final_maker"), "[records] needs final_maker and globs"),
            ("A16", lambda m: m["records"]["final_maker"].update(sha256="0" * 64), "M-FX1-5002-round2-report.md in the hand's checkout is not the pinned bytes"),
            ("A18", lambda m: m["records"]["lane"].append(dict(m["records"]["final_maker"])), "is the final maker's report and a records-lane row at once"),
            ("B3", lambda m: m["records"]["lane"][0].update(last="SAFE"), "does not end with its pinned last line"),
            ("B6", lambda m: m["merge"]["file"].append({"path": "x.py", "strategy": "bespoke", "pinned": "absent.json"}), "missing absent.json"),
            ("B9", lambda m: m["basis_cites"].append({"file": x + "INV-FX1-5000.md", "line": 3, "opening": "the fixture", "at": "hand", "what": "w"}),
             "exchange/session/INV-FX1-5000.md:3 in the hand's checkout does not open 'the fixture'"),
            ("A13", lambda m: m["unit"].update(evidence_dir="fx-1-2026-10-14"), "[unit].evidence_dir is never typed: a code landing's evidence directory is generated"),
            ("C7", lambda m: m["unit"].update(tip="1" * 40), "the tip 111111111 is not in this clone"),
            ("C8", lambda m: m["unit"].update(branch="claude/fx1-sealed"), "refs/remotes/origin/claude/fx1-sealed is"),
            ("C9", lambda m: m["unit"].update(base=self.fx.sealed_tip, branch="claude/none"), "is not an ancestor of main"),
            ("C12", lambda m: m["merge"].update(mechanics="merge-tree", predecessor_tip="2" * 40), "the predecessor's tip 222222222 is not in this clone"),
            ("C13", lambda m: m["merge"].update(mechanics="merge-tree", predecessor_tip=self.fx.main), "the predecessor's tip is not in the tip's history"),
            ("F3 quote", lambda m: m["basis"].update(quote="Land the fixture"),
             "[basis].quote is retired: a founder basis names its ruling by number and file:line"),
            ("F3 statement", lambda m: m["basis"].pop("statement"), "[basis].statement is missing"),
            ("F3 opening", lambda m: m["basis_cites"][0].update(opening="**300 — the"),
             "exchange/RULINGS_2026-10-14.md:15's opening '**300 — the' is not exactly its line's heading marker"),
            ("F3 decision cite", lambda m: m["decisions"][0].update(cite="exchange/RULINGS_2026-10-14.md:2"),
             "[[decisions]] door 5001 A1 cites exchange/RULINGS_2026-10-14.md:2, whose line on main heads no ruling (rule 36)"),
            ("G4", lambda m: m["deps"].update(register_headings_once=["## 9 · "]), "main's register holds '## 9 · ' 0 times, not once"),
            ("G6", lambda m: m["deps"].update(files_absent=["AGENTS.md"]), "main already holds AGENTS.md"),
            ("X1", lambda m: m["deps"].update(requires_import=["nosuchmodule==1.0"]), None),
            ("B1", lambda m: (self.root / "hand" / x / "INV-FX1-5000.md").unlink(), "no such report in the hand's checkout: exchange/session/INV-FX1-5000.md"),
        ]
        for row, tamper, want in cases:       # each tampers the manifest only, B1 (last) a hand file
            with self.subTest(row=row):
                self.fresh_manifest()
                tamper(self.m)
                if want:
                    self.refuses("check", want)
                else:            # X1: a dry run prints, a real run refuses
                    self.assertIn("DRY: this python3 does not import nosuchmodule==1.0", self.passes("check"))

    def test_a_lane_row_without_its_last_line_is_bound_by_its_sha256(self):
        """Decision L: a lane row's `last` pin is optional, as the final maker's is; its sha256 still binds every byte, the
        last line included, so one changed byte refuses at check."""
        self.fresh_manifest()
        row = self.m["records"]["lane"][0]
        row.pop("last")
        self.passes("check")
        p = self.root / "hand" / row["path"]
        b = p.read_bytes()
        try:
            p.write_bytes(b[:-2] + bytes([b[-2] ^ 1]) + b[-1:])
            self.refuses("check", f"{row['path']} in the hand's checkout is not the pinned bytes")
        finally:
            p.write_bytes(b)

    def test_a_hand_typed_underscore_key_refuses_at_load(self):
        """6405 A1: the engine sets its `_` keys only after the TOML is read; a typed `[unit]._tip` replaced the typed tip
        past `--tip`'s rules and the README's digest, so a typed `_` key refuses at load, at any depth."""
        cases = [("[unit]._tip, the branch head over a typed base", lambda m: m["unit"].update(tip=self.fx.base, _tip=self.fx.tip),
                  "unit._tip"),
                 ("a [[records.lane]] row", lambda m: m["records"]["lane"][0].update(_note="a fixture note"), "records.lane[0]._note"),
                 ("a [[basis.cites]] row", lambda m: m["basis_cites"][0].update(_ruling=300), "basis.cites[0]._ruling")]
        for row, tamper, place in cases:
            with self.subTest(row=row):
                self.fresh_manifest()
                tamper(self.m)
                self.refuses("check", f"the manifest types {place}: a key that begins with _ is the engine's own")

    def test_a_title_holding_a_control_character_refuses_at_load(self):
        """6456 A2: the code lane's README interpolates the typed title before the manifest-digest line `records` reads
        (line-anchored), so a title holding a newline could forge that line; a control character refuses at load, and on
        the check command's route through the driver. The three real manifests still load."""
        want = "[unit].title holds a control character (a newline, a tab or another)"
        for ch in ("\n", "\r", "\t"):
            with self.subTest(ch=repr(ch)):
                self.fresh_manifest()
                self.m["unit"]["title"] = f"every fixture{ch}**The unit's manifest.** Its digest is `{'0' * 64}`"
                with self.assertRaisesRegex(landing.Refused, re.escape(want)):
                    manifest.load(self.write_manifest())
                self.refuses("check", want)
        for name in ("staging-1.toml", "landing-engine.toml"):
            with self.subTest(manifest=name):
                self.assertTrue(manifest.load(REPO / "tools/landing/manifests" / name)["unit"]["id"])

    def test_the_origin_refuses_each_way_the_windows_did(self):
        cases = [("D1", ["config", "--add", "remote.origin.url", "https://example.org/x.git"], "origin has no URL or more than one"),
                 ("D2", ["config", "remote.origin.url", "https://example.org/x.git"], "origin is not the GitHub remote"),
                 ("D4", ["config", "remote.origin.pushurl", "https://example.org/x.git"], "a configured push URL of origin is not the GitHub remote"),
                 ("D6", ["config", "remote.origin.pushurl", "https://github.com/librationhq/platform"], "are not its fetch URL")]
        for row, args, want in cases:         # each tampers the clone's configuration, then puts it back
            with self.subTest(row=row):
                git(self.clone, *args)
                self.refuses("check", want)
                git(self.clone, "config", "--unset-all", "remote.origin.url")
                git(self.clone, "config", "remote.origin.url", GH)
                git(self.clone, "config", "--unset-all", "remote.origin.pushurl", check=False)

    def test_the_base_refuses_off_main_and_mid_merge(self):
        git(self.clone, "checkout", "-q", "-b", "elsewhere")
        self.refuses("check", "not on main")
        self.setUp()
        (self.clone / ".git" / "MERGE_HEAD").write_text(self.fx.tip + "\n")
        self.refuses("check", "a merge is already in progress")

    def test_the_units_migration_must_follow_mains_last_and_be_new(self):
        self.main_moves("db/migrations/0003_main.sql", "SELECT 1;\n")
        self.refuses("check", "main's last migration is 0003, so db/migrations/0003_c.sql does not follow it contiguously")
        self.setUp()
        self.main_moves("db/migrations/0003_c.sql", "SELECT 1;\n")
        self.refuses("check", "main already holds db/migrations/0003_c.sql")

    def test_a_migration_rekey_moves_the_units_file_to_the_next_free_number(self):
        self.main_moves("db/migrations/0003_main.sql", "SELECT 1;\n")
        self.m["merge"]["file"].append({"path": "db/migrations/0003_c.sql", "strategy": "migration-rekey"})
        out = self.passes("dry")
        self.assertIn("re-keyed to `db/migrations/0004_c.sql`, the next free number, bytes unchanged", out)

    def test_the_units_own_entry_or_evidence_already_on_main_refuses(self):
        r = (self.clone / "exchange/CHECKER_CHANGES.md").read_text()
        self.main_moves("exchange/CHECKER_CHANGES.md", r + "\n## 32 (provisional) · 2026-10-14 — the fixture unit's checker move\n")
        self.refuses("check", "main already holds the unit's own register entry")
        self.setUp()
        self.main_moves("evidence/doors/fx-1-2026-10-14/x.md", "x\n")
        self.refuses("check", "main already holds evidence/doors/fx-1-2026-10-14 or evidence/makers/fx-1-2026-10-14")

    def test_a_sealed_path_admitted_by_the_founder_lands_and_main_moving_one_refuses(self):
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.sealed_tip, "claude/fx1-sealed"
        self.m["deps"] = {"sealed_moves": ["AGENTS.md"]}
        self.assertIn("PACKAGE", self.passes("dry"))
        self.setUp()
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.sealed_tip, "claude/fx1-sealed"
        self.m["deps"] = {"sealed_moves": ["AGENTS.md"]}
        self.main_moves("AGENTS.md", "# the door, moved on main\n")
        self.refuses("check", "main moved a sealed path since")

    def test_a_tip_that_rewrites_the_sealed_list_refuses(self):
        self.m["unit"]["tip"], self.m["unit"]["branch"] = self.fx.sealed_list_tip, "claude/fx1-sealed-list"
        self.refuses("dry", "the merged tree's SEALED is not main's")

    def test_a_seal_that_does_not_print_intact_refuses(self):
        self.main_moves("QUIET_SEAL", "x\n")
        self.refuses("dry", "check_pins.py did not print the §22 seal intact")

    def test_a_map_that_is_not_its_regeneration_refuses(self):
        self.main_moves("BREAK_MAP", "x\n")
        self.refuses("dry", "archmap --check is not byte-equal after regeneration")

    def test_a_hunk_count_or_a_declared_both_sides_file_that_is_not_refuses(self):
        self.m["merge"]["file"][0]["hunks"] = 2
        self.refuses("dry", "exchange/CHECKER_CHANGES.md has 1 conflict hunks, not 2")
        self.setUp()
        self.m["merge"]["file"].append({"path": "packages/spine/unit.py", "strategy": "line-for-line"})
        self.refuses("dry", "declared line-for-line, but not changed on both sides: ['packages/spine/unit.py']")

    def test_a_unit_cut_onto_a_predecessor_lands_by_merge_tree_its_predecessors_entry_once_on_main(self):
        m = self.m
        m["unit"].update(id="FX-2", title="every fixture cut onto a predecessor lands",
                         branch="claude/fx2-5006", tip=self.fx.fx2_tip)
        m["merge"] = {"mechanics": "merge-tree", "predecessor_tip": self.fx.pred, "file": [
            {"path": "exchange/CHECKER_CHANGES.md", "strategy": "register-append", "clean_ok": True},
            {"path": "ARCHITECTURE_MAP.md", "strategy": "regenerate-map"}]}
        m["substance"]["what_it_is"] = 'Its module opens: "FIXTURE-2 — CUT ONTO ITS PREDECESSOR."'
        out = self.passes("dry")
        msg = (self.root / "out" / "land-msg.txt").read_text()
        self.assertIn(f"`git merge-tree --merge-base={self.fx.pred[:9]} HEAD {self.fx.fx2_tip[:9]}`", msg)
        self.assertIn("lands as entry 5", msg)
        self.assertIn("main's file whole, then the unit's", out)
        self.setUp()
        git(self.clone, "reset", "-q", "--hard", "HEAD~1")           # main without the predecessor: this fixture's
        git(self.root / "remote.git", "update-ref", "refs/heads/main", git(self.clone, "rev-parse", "HEAD"))   # own refs
        m["unit"]["base"] = self.fx.base
        self.m = m
        self.refuses("check", "2026-10-12 — the predecessor's entry\" 0 times, not once")

    def test_a_merge_tree_that_prints_no_tree_refuses(self):
        """H2 (6557 A1; engine follow-up, item e): when `git merge-tree` fails and prints no tree, the engine refuses with
        that reason. Real git fails here: the call reaches git with a merge base that names no object."""
        m = self.m
        m["unit"].update(id="FX-2", title="every fixture cut onto a predecessor lands", branch="claude/fx2-5006",
                         tip=self.fx.fx2_tip)
        m["merge"] = {"mechanics": "merge-tree", "predecessor_tip": self.fx.pred, "file": [
            {"path": "exchange/CHECKER_CHANGES.md", "strategy": "register-append", "clean_ok": True},
            {"path": "ARCHITECTURE_MAP.md", "strategy": "regenerate-map"}]}
        m["substance"]["what_it_is"] = 'Its module opens: "FIXTURE-2 — CUT ONTO ITS PREDECESSOR."'
        real = merge.run

        def no_base(argv, **kw):
            if "merge-tree" in [str(a) for a in argv]:
                argv = [f"--merge-base={'0' * 40}" if str(a).startswith("--merge-base=") else a for a in argv]
            return real(argv, **kw)
        with mock.patch.object(merge, "run", no_base):
            self.refuses("dry", "git merge-tree printed no tree")

    def test_a_re_keyed_migration_left_staged_refuses(self):
        """H9 (6557 A1; engine follow-up, item e): a re-keyed migration's old file put back in the index and on disk just
        before the compare (as if `merge.migration_rekey` had left it) refuses at `merged.after`'s staged-set compare."""
        self.main_moves("db/migrations/0003_main.sql", "SELECT 1;\n")
        self.m["merge"]["file"].append({"path": "db/migrations/0003_c.sql", "strategy": "migration-rekey"})
        real = merged.after

        def left(c, w, records):
            git(w, "checkout", c.tip, "--", "db/migrations/0003_c.sql")
            return real(c, w, records)
        with mock.patch.object(merged, "after", left):
            self.refuses("dry", "the staged set is not the branch-side files and the records: extra ['db/migrations/0003_c.sql']")

    def test_a_stray_staged_path_refuses_at_the_staged_set_compare(self):
        """I10 (engine follow-up, item e): a path staged beside the branch-side files and the records (here one added to
        the index just before the compare) refuses at `merged.after`'s staged-set compare."""
        real = merged.after

        def stray(c, w, records):
            put(w, "packages/spine/stray.py", "STRAY = 1\n")
            git(w, "add", "packages/spine/stray.py")
            return real(c, w, records)
        with mock.patch.object(merged, "after", stray):
            self.refuses("dry", "the staged set is not the branch-side files and the records: extra ['packages/spine/stray.py']")

    # ---- each thin catalogue row's check, made to refuse by a tamper of the clone just before it (item D) ---------
    def test_the_merged_state_compares_each_refuse_a_tamper_just_before_them(self):
        """H10, H11, H18 and I12 (`merged.after`): the staged clone tampered just before the compares. A branch-side file
        edited on disk only (H10) or staged too (H11); a main-side file edited on disk (H18); a carried record edited on
        disk after it was staged (I12). Each refuses with its own row's line, and no earlier check refuses."""
        unit = "packages/spine/unit.py"
        cases = [("H10", lambda w, rec: put(w, unit, "TAMPERED = 1\n"), f"{unit} on disk is not the tip's blob"),
                 ("H11", lambda w, rec: (put(w, unit, "TAMPERED = 1\n"), git(w, "add", unit)),
                  f"{unit} in the index is not the tip's blob"),
                 ("H18", lambda w, rec: put(w, "packages/spine/other.py", "OTHER = 2\n"),
                  "the working tree differs from the index after staging"),
                 ("I12", lambda w, rec: (Path(w) / rec[0]).write_text((Path(w) / rec[0]).read_text() + "tampered\n"),
                  "the working tree differs from the index after staging")]
        real = merged.after
        for row, tamper, line in cases:
            with self.subTest(row=row):
                self.setUp()

                def tampered(c, w, records, tamper=tamper):
                    tamper(w, sorted(records))
                    return real(c, w, records)
                with mock.patch.object(merged, "after", tampered):
                    self.refuses("dry", line)

    def test_the_migration_anchors_each_refuse_a_tamper_just_before_them(self):
        """H24 and H27 (`merged.migrations`): the merged test_migrations.py tampered on disk just before the reading. A
        second ALWAYS anchor assertion (H24); L6 reading ALLOWED_WEAKENINGS without its default while the unit's new
        migration has no key (H27)."""
        tm = "packages/spine/tests/test_migrations.py"

        def second(w):
            s = (Path(w) / tm).read_text()
            put(w, tm, s + "\n# " + merge.ALWAYS.search(s).group(0) + "\n")

        def no_default(w):
            put(w, tm, (Path(w) / tm).read_text().replace("ALLOWED_WEAKENINGS.get(version, [])", "ALLOWED_WEAKENINGS[version]"))
        cases = [("H24", second, "test_migrations.py holds 2 ALWAYS anchor assertions, not one"),
                 ("H27", no_default, "a new migration has no ALLOWED_WEAKENINGS key, and L6 no longer reads "
                                     "ALLOWED_WEAKENINGS.get(version, [])")]
        real = merged.migrations
        for row, tamper, line in cases:
            with self.subTest(row=row):
                self.setUp()

                def tampered(c, w, tamper=tamper):
                    tamper(w)
                    return real(c, w)
                with mock.patch.object(merged, "migrations", tampered):
                    self.refuses("dry", line)

    def test_a_register_heading_the_tip_adds_twice_refuses(self):
        """H21 (`merge.register_append`): a tip whose register addition carries its entry's heading twice refuses at
        the heading count, before the entry is numbered."""
        side = self.root / "twice"
        git(self.root, "clone", "-q", "--template=", str(self.clone), str(side))
        git(side, "checkout", "-q", "-b", "claude/fx1-twice", self.fx.tip)
        r = (side / "exchange/CHECKER_CHANGES.md").read_text()
        put(side, "exchange/CHECKER_CHANGES.md", r + "\n## 32 (provisional) · 2026-10-14 — the fixture unit's checker move\n")
        git(side, "commit", "-q", "-am", "FX-1: the entry's heading twice")
        tip = git(side, "rev-parse", "HEAD")
        git(self.clone, "fetch", "-q", str(side), f"{tip}:refs/heads/claude/fx1-twice")
        self.m["unit"].update(branch="claude/fx1-twice", tip=tip)
        self.refuses("dry", "the unit's register headings do not stand once each in the merged register")

    def test_the_basis_reading_refuses_a_message_tampered_just_before_it(self):
        """T14 and T15 (`__main__.basis_reads`): the generated message tampered on disk just before the tree's own
        evals/check_landing.py reads it. Its Landing-Basis key broken, so no basis reads (T14); its date moved, so the
        basis reads but does not open as the manifest declares (T15)."""
        cases = [("T14", ("Landing-Basis: ", "Landing-Basis-Broken: "), "check_landing.py --message reads no basis in the message"),
                 ("T15", ("Landing-Basis: founder 2026-10-14", "Landing-Basis: founder 2026-10-13"),
                  "the message's basis does not open as the manifest declares")]
        real = cli.basis_reads
        for row, (old, new), line in cases:
            with self.subTest(row=row):
                self.setUp()

                def tampered(c, w, msg_path, records=False, old=old, new=new):
                    p = Path(msg_path)
                    self.assertIn(old, p.read_text())
                    p.write_text(p.read_text().replace(old, new))
                    return real(c, w, msg_path, records)
                with mock.patch.object(cli, "basis_reads", tampered):
                    self.refuses("dry", line)

    def test_the_write_checks_each_refuse_a_tamper_of_the_clone_just_before_the_write(self):
        """W2, W3, W5, W6 and W7 (`write.write`): the clone tampered just before the write. The wrapped banner holding the
        Now anchor (W2); the log's last newline gone (W3); a line of the log edited (W5); a line of fix_plan.md removed
        (W6); an untracked file left beside the edits (W7). Each refuses with its own row's line."""
        log, plan = Path(landing.LOG), Path(landing.FIX_PLAN)
        cases = [("W2", None, "the banner would not be an insertion only"),
                 ("W3", lambda d: put(d, log, (d / log).read_text().rstrip("\n")),
                  "the entry is not six lines appended after a blank line"),
                 ("W5", lambda d: put(d, log, (d / log).read_text().replace("It stays.", "It moved.")),
                  "a line was removed; discard the clone's edits"),
                 ("W6", lambda d: put(d, plan, (d / plan).read_text().replace("# fix_plan\n", "", 1)),
                  "a line was removed; discard the clone's edits"),
                 ("W7", lambda d: put(d, "stray.txt", "left\n"),
                  "the residue is not the staged files and the two edits: extra ['?? stray.txt']")]
        real, wrap = write.write, write.wrap_banner
        for row, tamper, line in cases:
            with self.subTest(row=row):
                self.setUp()

                def tampered(c, d, banner, ent, pii, tamper=tamper):
                    tamper(Path(d))
                    return real(c, d, banner, ent, pii)
                with contextlib.ExitStack() as stack:
                    if tamper:
                        stack.enter_context(mock.patch.object(write, "write", tampered))
                    else:
                        stack.enter_context(mock.patch.object(write, "wrap_banner", lambda t: wrap(t) + landing.NOW_ANCHOR))
                    self.refuses("dry", line)

    def test_the_person_data_guard_refuses_a_receipt_shape_and_a_digest_claim(self):
        cases = [("J3", "Token " + "Zq" * 21 + "x here."), ("J4", "0" * 64 + "  some/path.md")]
        for row, line in cases:
            with self.subTest(row=row):
                self.setUp()
                p = self.root / "hand/exchange/session/M-FX1-5002-report.md"
                p.write_text(p.read_text().replace("Built it.", "Built it.\n" + line))
                self.pin_hand()
                self.refuses("dry", "M-FX1-5002-report.md holds")

    def test_the_banner_already_present_or_two_now_anchors_or_the_entry_already_logged_refuses(self):
        banner = "**⟢ 2026-10-14 · EVERY FIXTURE IS KEPT (FX-1).** It lands."
        ent = "\n## 2026-10-14 — product landing: every fixture is kept (FX-1, ruling 300)\n\nIt lands.\n\nBasis: b.\n"
        fp, lg = (self.clone / "fix_plan.md").read_text(), (self.clone / "session/HANDOFF_LOG.md").read_text()
        cases = [("T10", fp + "\n> **⟢ 2026-10-14 · EVERY FIXTURE IS KEPT (FX-1).** Already.\n", lg, "the banner is already present"),
                 ("W1", fp + "\n## Now (top unchecked item = next pass's work)\n\n", lg, "the Now anchor does not stand exactly once"),
                 ("W4", fp, lg + ent, "the entry is already in the log"),
                 ("W3", fp, lg.rstrip("\n"), "the entry is not six lines appended after a blank line")]
        for row, f, l, want in cases:
            with self.subTest(row=row):
                d = Path(tempfile.mkdtemp(dir=self.tmp))
                put(d, "fix_plan.md", f)
                put(d, "session/HANDOFF_LOG.md", l)
                with mock.patch.object(carry, "home", lambda: HOME), \
                        self.assertRaisesRegex(landing.Refused, re.escape(want)):
                    write.write(mock.Mock(real=False), d, banner, ent, lambda t: [])

    def test_texts_that_moved_since_the_dry_run_refuse(self):
        msg, wrap = texts.message, write.wrap_banner
        for moved, patch in (("land-msg.txt", mock.patch.object(texts, "message", lambda c, f, lane: msg(c, f, lane).replace(
                                 "What changes.", "What moved."))),       # the wrapped banner is in the digest too (A6)
                             ("banner-wrapped.txt", mock.patch.object(write, "wrap_banner", lambda t: wrap(t).replace("> ", ">  ", 1)))):
            with self.subTest(moved=moved):
                self.setUp(src="dried")
                hand_door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
                hand_door.write_text(hand_door.read_text().replace("Read the package.", f"PACKAGE {self.dried_pkg}"))
                with self.real_origin()[0], self.real_origin_prs(), patch:
                    self.refuses("run", f"the texts moved since the dry run the door read: ['{moved}']")

    def test_a_real_run_without_its_signing_door_refuses(self):
        self.m["records"].pop("signing_door")
        self.m["records"]["not_carried"] = [{"path": "exchange/session/DOOR-FX1-banner-5003.md", "why": "not yet signed"}]
        self.passes("dry")
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "the real run needs [records].signing_door")

    def test_an_import_the_gate_needs_refuses_a_real_run(self):
        self.m["deps"] = {"requires_import": ["nosuchmodule==1.0"]}
        with self.real_origin()[0], self.real_origin_prs():
            self.refuses("run", "this python3 does not import nosuchmodule==1.0")

    # ---- two strategies driven alone: the contract and the function blocks ---------------------------
    def contract_repo(self, tip_a, main_a, main_b="1"):
        r = self.root / "contract"
        r.mkdir()
        git(r, "init", "-q", "-b", "main")
        body = lambda a, b: '{\n  "required_ids": [],\n  "files": {\n    "a.py": "%s",\n    "b.py": "%s"\n  }\n}\n' % (a, b)
        put(r, "c.json", body("1", "1"))
        git(r, "add", "-A")
        git(r, "commit", "-q", "-m", "base")
        base = git(r, "rev-parse", "HEAD")
        git(r, "checkout", "-q", "-b", "unit")
        put(r, "c.json", body(tip_a, "1"))
        git(r, "commit", "-q", "-am", "the unit moves a.py")
        tip = git(r, "rev-parse", "HEAD")
        git(r, "checkout", "-q", "main")
        put(r, "c.json", body(main_a, main_b))
        git(r, "commit", "-q", "-am", "main moves")
        p = subprocess.run(["git", "-C", str(r), "-c", "merge.conflictStyle=merge", "merge", "--no-ff", "--no-commit", tip],
                           capture_output=True, text=True, env=ENV)
        conflicted = p.returncode == 1
        return r, mock.Mock(mb=base, tip=tip, pred=None), (r / "c.json").read_text() if conflicted else None

    def test_the_contract_takes_each_binding_from_the_side_that_moved_it_and_refuses_both(self):
        from tools.landing import merge
        r, c, t = self.contract_repo(tip_a="2", main_a="1", main_b="3")
        self.assertIsNotNone(t, "the two moves sit on adjacent lines: one conflict hunk")
        merge.contract(c, r, "c.json", t, {"mode": "lines"})
        got = json.loads((r / "c.json").read_text())["files"]
        self.assertEqual(got, {"a.py": "2", "b.py": "3"})
        self.setUp()
        r, c, t = self.contract_repo(tip_a="2", main_a="9")
        self.assertIsNotNone(t, "both sides moved a.py: a conflict")
        with self.assertRaisesRegex(landing.Refused, "a.py is moved by both sides to different digests"):
            merge.contract(c, r, "c.json", t, {"mode": "lines"})

    def test_function_blocks_join_whole_and_a_twice_defined_function_refuses(self):
        from tools.landing import merge
        t = "import x\n\n\n<<<<<<< HEAD\ndef probe_a():\n    return 1\n=======\ndef probe_b():\n    return 2\n>>>>>>> tip\n"
        merge.function_block(None, self.root, "h.py", t)
        self.assertEqual((self.root / "h.py").read_text(),
                         "import x\n\n\ndef probe_a():\n    return 1\n\n\ndef probe_b():\n    return 2\n")
        t = "def probe_a():\n    return 0\n\n\n<<<<<<< HEAD\ndef probe_a():\n    return 1\n=======\ndef probe_b():\n    return 2\n>>>>>>> tip\n"
        with self.assertRaisesRegex(landing.Refused, "probe_a is defined 2 times at top level, not once"):
            merge.function_block(None, self.root, "h.py", t)

    # ---- round 3: the field rule, rule 36 on every ruling, the code lane's signers, the gate's re-reads -------
    def test_the_field_rule_refuses_each_typed_channel(self):
        m = manifest.load(self.write_manifest())
        corpus = [manifest.norm("FIXTURE-1 — EVERY FIXTURE IS KEPT, BY THE SCHEMA."), "folded", "dc1adf8ee"]
        cases = [("[unit].title", lambda m: m["unit"].update(title="every fixture kept since the second round"), "says 'round'"),
                 ("[basis].gloss", lambda m: m["basis"].update(gloss="built on 2026/10/14"), "two or more digits"),
                 ("substance slash", lambda m: m["substance"].update(what_it_is="It drives 112/112 refusals."), "two or more digits"),
                 ("substance sha", lambda m: m["substance"].update(what_it_is="Its tip is ef72f2a2f over the base."), "a sha's shape"),
                 ("sha, digits apart", lambda m: m["substance"].update(what_it_is="Its tip is dc1adf8ee."), "a sha's shape"),
                 ("sha, backticked", lambda m: m["substance"].update(what_it_is="Its tip is `dc1adf8ee`."), "a sha's shape"),
                 ("ruling_tag round", lambda m: m["unit"].update(ruling_tag="UNDER RULING 300, AFTER ROUND 7"), "says 'ROUND'"),
                 ("ruling_tag bare number", lambda m: m["unit"].update(ruling_tag="UNDER 997"), "two or more digits"),
                 ("under, a date", lambda m: m["basis"].update(under="his general delegation of 2026-10-13, rulings 300"),
                  "two or more digits"),
                 ("rulings, words", lambda m: m["unit"].update(rulings="300 as main's round"), "says \"main's\""),
                 ("rulings, off main", lambda m: m["unit"].update(rulings="300 999"), "[unit].rulings names ruling 999"),
                 ("co_author, a suffix", lambda m: m["basis"].update(co_author="Claude Fable 5.1, after round 7"), "says 'round'"),
                 ("substance re-cut", lambda m: m["substance"].update(what_it_is="As the second door left it after the re-cut, it stands."), "says 're-cut'"),
                 ("substance ordinal", lambda m: m["substance"].update(what_it_is="It stands after the second door read it."), "an ordinal door"),
                 ("substance retold", lambda m: m["substance"].update(what_it_is="A door refused it because the fold was unsafe."), "never retold"),
                 ("substance main", lambda m: m["substance"].update(what_it_is="The trunk holds it; main moved twice."), "says 'main'"),
                 ("cites what", lambda m: m["basis"]["cites"][0].update(what="ruling 300's own line, the fixture's"), "two or more digits"),
                 ("statement digits", lambda m: m["basis"].update(statement="the fixture is kept on 2026/10/14"),
                  "[basis].statement states a number of two or more digits"),
                 ("statement banned word", lambda m: m["basis"].update(statement="the fixture is kept after the round"),
                  "[basis].statement says 'round'"),
                 ("not carried", lambda m: m["records"]["not_carried"].append({"path": "x.md", "why": "it lands with the next landing"}), "may not assert a carry"),
                 ("disposition", lambda m: m["decisions"][0].update(disposition="answered: the records lane holds every report"), "may not assert a carry"),
                 ("cut descriptor", lambda m: m["substance"].update(what_it_is="It stands as the cut left it."), "a cut's descriptor"),
                 ("bare number quoted", lambda m: m["substance"].update(what_it_is="Its refusal is `42501`."), "a bare number")]
        for row, tamper, want in cases:
            with self.subTest(row=row):
                mm = json.loads(json.dumps(m))
                tamper(mm)
                with self.assertRaisesRegex(landing.Refused, re.escape(want)):
                    manifest.check_fields(mm, corpus, {300: ("f", 1)}, lambda p, n: True)
        manifest.check_fields(json.loads(json.dumps(m)), corpus, {300: ("f", 1)}, lambda p, n: True)
        ok = json.loads(json.dumps(m))
        ok["unit"].update(ruling_tag="UNDER RULING 300")
        ok["basis"].update(under="his general delegation, rulings 300")
        ok["substance"]["what_it_is"] += ' Its tip is "dc1adf8ee", as quoted.'
        manifest.check_fields(ok, corpus, {300: ("f", 1)}, lambda p, n: True)
        with self.assertRaisesRegex(landing.Refused, "which is not verbatim in the tip's files or a carried report"):
            manifest.check_fields(json.loads(json.dumps(m)), [], {300: ("f", 1)}, lambda p, n: True)

    def test_rule_36_on_every_ruling_the_texts_carry(self):
        cases = [("[unit].rulings", lambda m: m["unit"].update(rulings="300; 999"), "[unit].rulings names ruling 999"),
                 ("[unit].ruling_tag", lambda m: m["unit"].update(ruling_tag="UNDER RULING 997"), "[unit].ruling_tag names ruling 997"),
                 ("[basis].under", lambda m: m["basis"].update(under="a delegation, rulings 998"), "[basis].under names ruling 998"),
                 ("[basis].ruling", lambda m: (m["basis"].update(ruling=279), m["basis_cites"].append(
                     {"file": "exchange/RULINGS_2026-10-14.md", "line": 5, "opening": "**279 — ", "what": "two lanes"})),
                  "[basis].ruling is 279, but exchange/RULINGS_2026-10-14.md:15 heads ruling 300"),
                 ("checker moves", lambda m: m["basis_cites"].append({"file": "exchange/RULINGS_2026-10-14.md", "line": 17,
                                                                      "opening": "**64 — ", "what": "instrument changes"}),
                  "the cites name ruling 64 or 89, instrument changes, so [substance].checker_moves"),
                 ("[basis].date", lambda m: m["basis"].update(date="2026-10-13"),
                  "[basis].date is 2026-10-13, but the basis cites exchange/RULINGS_2026-10-14.md"),
                 ("under_cites, another ruling", lambda m: (m["basis"].update(under="a fixture delegation, rulings 265",
                                                                              under_cites=["exchange/RULINGS_2026-10-14.md:15"]),
                                                            m["basis_cites"].append(DELEGATION)),
                  "[basis].under_cites exchange/RULINGS_2026-10-14.md:15 heads ruling 300, which [basis].under does not name"),
                 ("under_cites, none", lambda m: (m["basis"].update(under="a fixture delegation, rulings 265"),
                                                  m["basis_cites"].append(DELEGATION)),
                  "[basis].under names rulings [265] that no [basis].under_cites line heads")]
        for row, tamper, want in cases:
            with self.subTest(row=row):
                self.fresh_manifest()
                tamper(self.m)
                self.refuses("check", want)
        self.fresh_manifest()
        self.m["basis_cites"].append({"file": "exchange/RULINGS_2026-10-14.md", "line": 17, "opening": "**64 — ",
                                      "what": "instrument changes"})
        self.m["substance"]["checker_moves"] = "- the fixture's anchor moves with its new trigger;"
        self.m["basis"].update(under="a fixture delegation, rulings 265", under_cites=["exchange/RULINGS_2026-10-14.md:21"])
        self.m["basis_cites"].append(DELEGATION)               # a `**265. ` heading opens and heads its ruling (A6)
        self.assertIn("CHECK:", self.passes("check"))

    def test_the_code_lane_carries_the_signing_door_and_the_final_maker_only(self):
        x = "exchange/session/"
        with mock.patch.object(carry, "home", lambda: HOME):
            c = checks.Ctx(manifest.load(self.write_manifest()), self.clone, self.root / "hand", TODAY, False)
            lane = carry.lanes(c)
            self.assertEqual([r["rel"] for r in lane["code"]], [x + "DOOR-FX1-banner-5003.md", x + "M-FX1-5002-round2-report.md"])
            self.assertEqual([r["rel"] for r in lane["records"]], [r["path"] for r in self.m["records"]["lane"]])
            c.m["records"]["lane"].append({"path": x + "absent.md"})
            with self.assertRaisesRegex(landing.Refused, "no such report in the hand's checkout: exchange/session/absent.md"):
                carry.lanes(c)
        self.m["basis"]["signers"] = [x + "DOOR-FX1-a-r2-5001.md"]         # the round-3 field, retired by ruling 279's letter
        with self.assertRaisesRegex(landing.Refused, r"\[basis\]\.signers is retired"):
            manifest.load(self.write_manifest())

    def test_one_landing_per_main_commit_and_one_entry_per_unit(self):
        reg = "exchange/CHECKER_CHANGES.md"
        r = (self.clone / reg).read_text()             # a squash landing with two numbered entries is one landing
        self.main_moves(reg, r + "\n## 32 · 2026-10-13 — one\n\nBody.\n\n## 33 · 2026-10-13 — its second\n\nBody.\n")
        self.assertIn("register entry 6 is next", self.passes("check"))
        git(self.clone, "checkout", "-q", "-b", "side")              # a merge commit on main's chain may hold several
        put(self.clone, reg, (self.clone / reg).read_text() + "\n## 32 · 2026-10-13 — merged in\n\nBody.\n")
        git(self.clone, "commit", "-q", "-am", "side")
        git(self.clone, "checkout", "-q", "main")
        git(self.clone, "merge", "-q", "--no-ff", "-m", "a merge on main", "side")
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        self.refuses("check", "on main's first-parent chain adds register headings (32)")
        self.setUp()                                     # the unit itself lands one entry, its sub-entries lettered under it
        w = self.root / "work2"
        git(self.root, "clone", "-q", "--template=", str(self.root / "remote.git"), "work2")
        git(w, "checkout", "-q", "-b", "claude/fx1-two", self.fx.tip)
        put(w, reg, (w / reg).read_text() + "\n## 33 (provisional) · 2026-10-14 — a second entry\n\nIts own body.\n")
        git(w, "commit", "-q", "-am", "FX-1: a second entry")
        git(w, "push", "-q", str(self.root / "remote.git"), "claude/fx1-two")
        git(self.clone, "fetch", "-q", str(self.root / "remote.git"), "+refs/heads/*:refs/remotes/origin/*")
        self.m["unit"].update(branch="claude/fx1-two", tip=git(w, "rev-parse", "HEAD"))
        self.refuses("dry", "the tip's register addition heads entries 32, 33: a landing lands one entry")

    def test_a_refused_report_with_no_B_heading_is_retold_never_refused(self):
        """6459 R6, ruling 279 (every report lands): a carried report that ends REFUSED and holds no B heading is retold
        with what the engine measured (its heading, REFUSED, no B heading to quote), in the message, the banner and the
        log entry's refusal sentence, never refused and never given a reason. Before: the whole landing refused."""
        p = self.root / "hand/exchange/session/DOOR-FX1-a-5001.md"
        p.write_text(p.read_text().replace("**B1. The fixture's first finding\nwraps onto a second line.**", "Nothing bold."))
        self.pin_hand()
        self.passes("dry")
        o = self.root / "out"
        msg, banner, ent = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt", "log-entry.txt"))
        no_b = ", and it holds no `**B<n>.` or `**B<n> — <words>.` heading for the engine to quote"
        self.assertIn(f"- `DOOR-FX1-a-5001.md` (door 5001, its first read), which opens \"DOOR 5001: the ordinary door on FX-1, first read\": REFUSED{no_b}"
                      " — in the records lane, part 1;", msg)
        self.assertIn(f"Door 5001, its first read, `DOOR-FX1-a-5001.md`, which opens \"DOOR 5001: the ordinary door on FX-1, first read\": REFUSED{no_b}.", banner)
        self.assertIn("(one named only inside a quotation or a pasted heading is not listed); `DOOR-FX1-a-5001.md` ends "
                      "REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line.", ent)
        self.assertIn("The doors. 4 door reports carried, of the 4 door reports the hand saved and this manifest names as of this commit "
                      "(a report written after this commit, such as the CI door's review of this pull request, is not counted); of the carried, 1 ending REFUSED and 3 ending SAFE; "
                      "`DOOR-FX1-a-5001.md` ends REFUSED with no `**B<n>.` or `**B<n> — <words>.` heading, retold by heading and last line. Each "
                      "carried door report", msg)
        for t in (msg, banner, ent):
            self.assertNotRegex(t, r"(?i)found nothing|no finding|because")
        self.assertEqual(ent.count("\n"), 6)
        self.assertNotIn("\n", banner)

    def test_a_not_carried_refused_report_is_named_in_the_refusal_sentence(self):
        """texts.py's refusal sentence (6459 R6's neighbour): a not-carried report that ends REFUSED is not quoted, and the
        log entry says so by name instead of claiming every refusal is in its door's own words."""
        x = "exchange/session/DOOR-FX1-a-5001.md"
        self.m["records"]["lane"] = [r for r in self.m["records"]["lane"] if r["path"] != x]
        self.m["records"]["not_carried"] = [{"path": x, "why": "held for the fixture's founder"}]
        self.passes("dry")
        ent = (self.root / "out/log-entry.txt").read_text(encoding="utf-8")
        self.assertIn("(one named only inside a quotation or a pasted heading is not listed); no carried report ends "
                      "REFUSED; `DOOR-FX1-a-5001.md`, not carried, ends REFUSED and is not quoted.", ent)
        self.assertNotIn("every refusal in its door's own words.", ent)
        # 6476 B3: the message and the banner say on their own what their doors count counts, name the held report
        # that ends REFUSED as not quoted, and count the records lane against the unit's other reports; the entry and the
        # code lane's README name the held report (texts.record_facts, shared by the three texts)
        o = self.root / "out"
        msg, banner, readme = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt", "README-doors.md"))
        self.assertIn("The doors. 3 door reports carried, of the 4 door reports the hand saved and this manifest names as of this commit "
                      "(a report written after this commit, such as the CI door's review of this pull request, is not counted); of the carried, 3 ending SAFE; `DOOR-FX1-a-5001.md`, "
                      "not carried, ends REFUSED and is not quoted; a held door report's ending is given only where it is REFUSED, the one test made of its last line. Each carried door report", msg)
        self.assertIn("THE DOORS. 3 carried door reports read it, of the 4 door reports the hand saved and this manifest names as of this commit "
                      "(a report written after this commit, such as the CI door's review of this pull request, is not counted); of the carried, 3 ending SAFE; `DOOR-FX1-a-5001.md`, "
                      "not carried, ends REFUSED and is not quoted; a held door report's ending is given only where it is REFUSED, the one test made of its last line.", banner)
        self.assertIn("the records lane carries 4 reports of the 5 other reports the hand saved and this manifest names as of this commit in 1 "
                      "pull request after this one (ruling 279), and `DOOR-FX1-a-5001.md` is not carried.", banner)
        for t in (msg, ent):
            self.assertIn("The records lane (ruling 279) carries 4 reports, 2 door and 2 maker or investigator, of the 5 other "
                          "reports the hand saved and this manifest names as of this commit, in 1 pull request after this one", t)
        self.assertIn("Not carried: `DOOR-FX1-a-5001.md`, named in the landing message with the hand's reason. The landing", ent)
        self.assertIn("Of the 5 other reports the hand saved and this manifest names as of this commit, 4 follow in the records lane and 1 "
                      "named in the landing message is not carried;", readme)
        self.assertNotRegex(readme, r"The unit's other \d+ reports? follow")
        for t in (msg, banner, ent):
            self.assertNotRegex(t, r"the unit's other \d+ reports?,|the other \d+ reports? in|own words: \d+ door reports? on this unit|reports? read this unit")
        self.assertEqual(ent.count("\n"), 6)
        self.assertNotIn("\n", banner)

    def test_a_refused_report_with_B_headings_is_retold_with_them_and_the_sentence_stays(self):
        """The retelling with B headings is unchanged, and with no bare or not-carried refusal the sentence is the old one."""
        self.passes("dry")
        o = self.root / "out"
        msg, banner, ent = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt", "log-entry.txt"))
        self.assertIn("first read\": REFUSED, \"**B1. The fixture's first finding wraps onto a second line.**\" — in the records "
                      "lane, part 1;", msg)
        self.assertIn("`DOOR-FX1-a-5001.md`, REFUSED: \"**B1. The fixture's first finding wraps onto a second line.**\".", banner)
        self.assertIn("The landing message lists, each with its line, every ruling its own words cite (one named only "
                      "inside a quotation or a pasted heading is not listed); it quotes in its writer's own words each carried "
                      "report's refusal that holds a `**B<n>.` or `**B<n> — <words>.` heading, `DOOR-FX1-a-5001.md`.", ent)
        self.assertNotIn("holds no `**B<n>.` or `**B<n> — <words>.` heading", msg + banner)

    def test_every_carried_refusal_the_texts_name_is_retold_or_quoted_where_they_say_so(self):
        """7003's B1, through the real `record_facts` (no mock): the records lane carries an independent review and a
        maker's report, each ending REFUSED with no B heading, and an investigator's report ending REFUSED with a B
        heading in each of `B_HEAD`'s forms. In the message, the banner and the log entry, every report a text calls
        retold has its heading where it is retold, every report it calls quoted has its B headings there, and every
        carried report that ends REFUSED is named. The log entry's sentence speaks of the landing message, so the
        reports it calls retold or quoted are looked for in the message."""
        x = "exchange/session/"
        rows = {"REVIEW-FX1-5014.md": report("Worker5014 — independent review of FX-1. Built none of the candidate.",
                                             "Read it.", "REFUSED"),
                "M-FX1-5015-report.md": report("MAKER 5015: FX-1, a cut it would not stand behind", "Stopped.", "REFUSED"),
                "INV-FX1-5016.md": report("INVESTIGATOR 5016: the fixture's second question",
                                          "**B1. The fold's quiet flag, first.**\n\n**B2 — BLOCKING. The fold's quiet\n"
                                          "flag, again in the CI form.**", "REFUSED")}
        for name, text in rows.items():
            put(self.root / "hand" / x, name, text)
            h = self.root / "hand" / x / name
            self.m["records"]["lane"].append({"path": x + name, "sha256": landing.sha256(h.read_bytes()),
                                             "last": landing.last_line(h.read_text())})
        with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
            self.passes("dry")
        c, f, lane = generated.call_args_list[0].args
        o = self.root / "out"
        msg, banner, ent = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt", "log-entry.txt"))
        refused = {r["name"]: r for r in lane["code"] + lane["records"] if r["last"] == "REFUSED"}
        self.assertTrue({"REVIEW-FX1-5014.md", "M-FX1-5015-report.md", "INV-FX1-5016.md"} <= set(refused), sorted(refused))
        self.assertEqual(len(refused["INV-FX1-5016.md"]["b"]), 2)

        def said(text, phrase):
            """The names in backticks of each clause (split at "; " and ". ") that holds the phrase."""
            return {n for cl in re.split(r"; |\. ", text) if phrase in cl for n in re.findall(r"`([^`]+\.md)`", cl)}
        for label, text, teller in (("message", msg, msg), ("banner", banner, banner), ("log entry", ent, msg)):
            retold, quoted = said(text, "retold by heading and last line"), said(text, "own words")
            for n in retold:
                self.assertTrue(refused[n]["heading"] in teller, f"{label} calls {n} retold; its heading is not there")
            for n in quoted:
                for b in refused[n]["b"]:
                    self.assertTrue(b in teller, f"{label} calls {n} quoted; a B heading of it is not there")
            for n, r in refused.items():
                self.assertTrue(f"`{n}`" in text, f"{label} does not name the carried refusal {n}")
        for n in ("REVIEW-FX1-5014.md", "M-FX1-5015-report.md"):
            self.assertIn(n, said(ent, "retold by heading and last line"))
        self.assertIn("INV-FX1-5016.md", said(ent, "own words"))
        # door 7013's A1 (N5): each report that is not a door's is named by its writer's kind, in the message's line and
        # in the banner after its label for the other carried reports that end REFUSED
        others = banner.split("THE OTHER CARRIED REPORTS THAT END REFUSED.", 1)[1]
        for n, kind, agent in (("REVIEW-FX1-5014.md", "independent review", "5014"), ("M-FX1-5015-report.md", "maker", "5015"),
                               ("INV-FX1-5016.md", "investigator", "5016")):
            self.assertIn(f"`{n}` ({kind} {agent}, its first read)", msg)
            self.assertIn(f"{kind.capitalize()} {agent}, its first read, `{n}`", others)

    def test_a_CI_form_B_heading_whose_words_wrap_before_its_full_stop_is_quoted_joined(self):
        """Door 7004's A3 (its case iv): a CI-form B heading whose words wrap once before its full stop is a B heading,
        quoted joined in the message and the banner, so `NO_B` never says the report holds none; one split by a blank
        line is not one, and is retold with `NO_B`."""
        p = self.root / "hand/exchange/session/DOOR-FX1-a-5001.md"
        kept = p.read_text()
        old = "**B1. The fixture's first finding\nwraps onto a second line.**"
        for case, body, quoted in (("wrapped once", "**B1 — a wrapped\n   ground QZWRAPQZ.**", "**B1 — a wrapped ground QZWRAPQZ.**"),
                                   ("across a blank line", "**B1 — a split\n\nground QZBLANKQZ.**", None),
                                   # door 7013's A2 (N6): words that wrap twice before the full stop are no B heading
                                   # the engine quotes today; the report is retold with `NO_B`
                                   ("wrapped twice", "**B1 — a wrapped\n   ground, wrapped\n   again QZTWICEQZ.**", None)):
            with self.subTest(case=case):
                p.write_text(kept.replace(old, body))
                self.pin_hand()
                self.passes("dry")
                o = self.root / "out"
                msg, banner = ((o / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "banner.txt"))
                line = next(ln for ln in msg.split("\n") if ln.startswith("- `DOOR-FX1-a-5001.md`"))
                if quoted:
                    self.assertIn(f'REFUSED, "{quoted}"', line)
                    self.assertIn(f'REFUSED: "{quoted}".', banner)
                    self.assertNotIn(texts.NO_B, line)
                else:
                    self.assertIn(f"REFUSED{texts.NO_B}", line)
                    self.assertNotIn("QZBLANKQZ", msg + banner)
                    self.assertNotIn("QZTWICEQZ", msg + banner)

    def test_the_code_message_passes_the_trees_person_data_guard_before_it_is_written(self):
        """Door 7004's A2: the code message is guarded like every other generated text. A carried door report that ends
        SAFE holds a CI-form B heading whose words wrap after its full stop; the message quotes it joined, so the joined
        words stand in the message and in no carried file. The spy flags only the joined form (fictional: a marker, no
        person-data shape), and the dry refuses with the guard's line, which prints the kind and no value."""
        p = self.root / "hand/exchange/session/DOOR-FX1-b-r2-5004.md"
        p.write_text(p.read_text().replace("**None.**", "**B1 — BLOCKING. The fixture's QZWRAP\nMARKQZ ground.**"))
        self.pin_hand()
        self.assertNotIn("QZWRAP MARKQZ", p.read_text())
        with mock.patch.object(carry, "tree_pii_module", guard_spy(lambda t: "QZWRAP MARKQZ" in t)):
            line = self.refuses("dry", "the person-data guard returns ['marker'] for land-msg.txt")
        self.assertNotIn("QZWRAP", line)
        self.assertFalse((self.root / "out" / "land-msg.txt").exists(), "nothing written before the guard")
        self.passes("dry")                                      # the real guard: the fixture's words are lawful
        self.assertIn("QZWRAP MARKQZ ground.**", (self.root / "out" / "land-msg.txt").read_text(encoding="utf-8"))

    def test_each_banner_label_that_opens_the_hands_words_says_so(self):
        """R4's class in the banner (the brief's item X): each label that opens a field the hand typed says whose words
        follow, as the message's and the entry's labels do; the banner enters fix_plan.md, append-only history."""
        import copy
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        cc = copy.copy(c)
        cc.m = copy.deepcopy(c.m)
        cc.m["substance"]["checker_moves"] = "- the fixture's anchor moves with its new trigger;"
        cc.m["substance"]["merge_note"] = "- the fixture's map is regenerated after the merge;"
        with mock.patch.object(carry, "home", lambda: HOME):
            banner = texts.banner_text(cc, f, lane)
            with mock.patch.object(texts, "invariants", lambda f_: ""):        # a unit that moves each one
                calm = texts.banner_text(cc, f, lane)
        self.assertTrue(texts.invariants(f), "the fixture's invariants sentence is measured")
        for label in ("WHAT IT IS, IN THE HAND'S WORDS. ", "WHAT IT DOES NOT DO, IN THE HAND'S WORDS. ",
                      "THE CHECKER MOVES, IN THE HAND'S WORDS. ", "THE MERGE, IN THE HAND'S WORDS. ",
                      "WHAT DOES NOT CHANGE, IN THE HAND'S WORDS, THEN AS MEASURED. "):
            self.assertIn(label, banner)
        self.assertIn("WHAT DOES NOT CHANGE, IN THE HAND'S WORDS. ", calm)     # no measured sentence follows
        self.assertNotRegex(banner, r"UNIT'S OWN WORDS|AS THE CODE NAMES IT|THE CHECKER MOVES\. |WHAT DOES NOT CHANGE\. ")

    def test_the_records_basis_states_what_ruling_279_decides_in_mains_words(self):
        """Door 7004's A1, under root's engine ruling E9(c): the records Landing-Basis states the basis, what ruling 279
        decides, in main's words, whatever the landing carried; the records paragraph and the Not carried list say what
        was carried."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        self.assertEqual(texts.RECORDS_STATEMENT, MAINS_RECORDS_STATEMENT)
        for capline in ("under it", carry.size_line(lane["limit"] + 1, lane, 1)):
            with mock.patch.object(carry, "home", lambda: HOME):
                rmsg = texts.records_message(c, lane, 1, capline)
            self.assertIn(f"ruling 279 (exchange/RULINGS_2026-10-14.md:5): {MAINS_RECORDS_STATEMENT} · meeting ruling 13 ",
                          rmsg.split("Landing-Basis: ")[1])

    def test_a_ruling_the_texts_name_without_its_line_refuses(self):
        real = texts.law_list
        with mock.patch.object(texts, "law_list", lambda c, named: [r for r in real(c, named) if "ruling 279," not in r]):
            self.refuses("dry", "the texts name rulings [279] that the law list does not carry with a line")

    def test_a_git_remote_form_is_never_rewritten_and_the_guard_refuses_its_carry(self):
        # ruling 287 admits one substitution, the home path: a report holding a git remote's user-at-host form keeps
        # its bytes, so the guard refuses to carry it, and it waits, named not-carried (door 5147's round-2 B3).
        # Joined at run time, so this file holds no address-shaped literal for a tree scan to read.
        a = "@".join(("git", "github.com"))
        text = f"pushed to {a}:example/fixture.git from {HOME}/Work/x\n"
        with mock.patch.object(carry, "home", lambda: HOME):
            got, n = carry.redact(text)
        self.assertEqual((got, n), (text.replace(HOME, "<HOME>"), 1))
        with self.assertRaisesRegex(landing.Refused, "the person-data guard returns"):
            carry.guard(None, self.clone, [], {"exchange/session/M-FX1-remote.md": got})

    def test_a_malformed_contract_refuses(self):
        self.main_moves("tools/stranger_sources.json", "{ not the contract\n")
        self.refuses("dry", "tools/stranger_sources.json on main does not parse as the contract")

    def test_an_unforeseen_exception_is_one_refusal_line(self):
        with mock.patch.object(checks, "pre", lambda c: (_ for _ in ()).throw(ValueError("a fixture's surprise"))):
            line = self.refuses("check", "the engine raised ValueError: a fixture's surprise")
        self.assertNotIn("Traceback", line)

    def test_ids_are_glued_never_spelled(self):
        self.assertTrue(write.BAD_OPENER.match(write.fill("w " * 35 + "ruling 262 commits").split("\n")[1]), "262 opens line 2")
        b = write.wrap_banner("w " * 35 + "ruling 262 commits")
        joined = " ".join(b.replace("> ", " ").split())
        self.assertIn("ruling 262 commits", joined)
        self.assertNotIn("two hundred sixty-two", joined)
        ids, opened = "rulings 278, 279 and 282 now", False         # a list of ids keeps its head word's kind
        for k in range(25, 45):
            opened |= any(write.BAD_OPENER.match(ln) for ln in write.fill("w " * k + ids).split("\n")[1:])
            self.assertIn(ids, " ".join(write.wrap_banner("w " * k + ids).replace("> ", " ").split()), k)
        self.assertTrue(opened, "some prefix puts an id of the list at a line's start")
        for ids in ("it adds no migration, so 0132 stays", "the base's last, 130 rows",      # each phrase reached by one
                    "in landing order as 32 and 33", "then 33 (AC-10) lands"):  # rule alone: zero-led; `last`; `as`; `(`
            opened = False
            for k in range(25, 45):
                opened |= any(write.BAD_OPENER.match(ln) for ln in write.fill("w " * k + ids).split("\n")[1:])
                joined = " ".join(write.wrap_banner("w " * k + ids).replace("> ", " ").split())
                self.assertIn(ids, joined, (ids, k))
            self.assertTrue(opened, f"some prefix puts a number of {ids!r} at a line's start")

    def banners_over_offsets(self, last):
        """The banner of the class's dry run with door 5004's report ending in `last`, before and after the wrap, for
        each of 160 lengths of door 5001's round-2 ending, which sorts before it in the doors count ("Read", then
        `"w"` k times and `"ww"` or not), so the ending's words fall at many columns; with the engine's own path:
        `banner_text`, the generator's `tidy`, `write.wrap_banner`."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        lane = ending_lane(lane, "DOOR-FX1-b-r2-5004.md", last)
        for k, j in itertools.product(range(80), (0, 1)):
            before = ending_lane(lane, "DOOR-FX1-a-r2-5001.md", " ".join(["Read"] + ["w"] * k + ["ww"] * j))
            with mock.patch.object(carry, "home", lambda: HOME):
                banner = texts.tidy(texts.banner_text(c, f, before))
            yield banner, write.fill(banner).rstrip("\n").split("\n"), write.wrap_banner(banner).rstrip("\n").split("\n")

    def test_a_door_reports_ending_is_copied_whole_where_its_count_opens_a_line(self):
        """The real case (pull request 399): a carried door report's last line holding a count reaches the banner as the
        report gives it wherever the count would open a wrapped line: the banner's lines, each with its "> " taken off
        and joined by one space, hold the ending character for character, inside quotation marks."""
        opened = 0
        for banner, filled, wrapped in self.banners_over_offsets(ENDING_399):
            if not any(ln.startswith("> 122 ") for ln in filled):
                continue
            opened += 1
            joined = " ".join(ln[2:] for ln in wrapped)
            self.assertIn(ENDING_399, joined)
            self.assertIn(f'ending "{ENDING_399}"', joined)
        self.assertTrue(opened, "some length of the hand's paragraph puts the count at a line's start")

    def test_a_door_reports_ending_is_copied_whole_with_its_count_in_mid_line(self):
        """The same ending where its count stands inside a line: the banner gives it inside quotation marks, character
        for character, as where the count opens a line."""
        inside = 0
        for banner, filled, wrapped in self.banners_over_offsets(ENDING_399):
            if any(ln.startswith("> 122 ") for ln in filled):
                continue
            inside += 1
            self.assertIn(f'ending "{ENDING_399}"', " ".join(ln[2:] for ln in wrapped))
        self.assertTrue(inside, "some length of the hand's paragraph keeps the count inside a line")

    def test_an_ending_the_banner_cannot_give_unaltered_refuses_the_dry_naming_the_report(self):
        """A carried door report's last line holding a straight double quotation mark (`"`), a tab or two spaces
        together: the dry refuses in plain words naming the report, and nothing is written."""
        p = self.root / "hand/exchange/session/DOOR-FX1-b-r2-5004.md"
        text = p.read_text(encoding="utf-8")
        for last, why in (('SAFE as "the fixture" reads it', "quote the last line of `DOOR-FX1-b-r2-5004.md` unaltered: "
                           "it holds a quotation mark"),
                          ("SAFE\tas read", "give the last line of `DOOR-FX1-b-r2-5004.md` unaltered: it is empty, or holds"),
                          ("SAFE  as read", "give the last line of `DOOR-FX1-b-r2-5004.md` unaltered: it is empty, or holds")):
            with self.subTest(last=last):
                shutil.rmtree(self.root / "out", ignore_errors=True)
                p.write_text(text.replace("\nSAFE\n", f"\n{last}\n"), encoding="utf-8")
                self.pin_hand()
                self.assertEqual(landing.last_line(p.read_text(encoding="utf-8")), last)
                self.refuses("dry", "the banner cannot " + why)
                self.assertFalse((self.root / "out" / "banner-wrapped.txt").exists(), "nothing written")

    def test_an_ending_longer_than_a_line_is_placed_whole_and_a_word_wider_than_a_line_refuses(self):
        """An ending of many words runs over several banner lines and is placed whole by the joined reading; an ending
        holding one word longer than a banner line refuses, naming the report, before the wrap."""
        long_ = "The fixture's door read every file twice and found 13 rows and 200 lines, " * 4 + "and it ends."
        placed = 0
        for banner, filled, wrapped in self.banners_over_offsets(long_.strip()):
            placed += 1
            self.assertIn(f'ending "{long_.strip()}"', " ".join(ln[2:] for ln in wrapped))
        self.assertTrue(placed and len(long_) > 2 * 76)
        rc, out = self.dried()
        c, f, lane = self._message_inputs
        wide = "SAFE, as read in " + "x" * 80
        with mock.patch.object(carry, "home", lambda: HOME), self.assertRaisesRegex(
                landing.Refused, re.escape("the banner cannot give the last line of `DOOR-FX1-b-r2-5004.md` unaltered: it "
                                           "holds a word longer than a banner line")):
            write.wrap_banner(texts.tidy(texts.banner_text(c, f, ending_lane(lane, "DOOR-FX1-b-r2-5004.md", wide))))

    def test_an_unpaired_quotation_mark_before_an_ending_refuses_the_banner(self):
        """A quotation mark the hand's words leave unpaired before the doors count: the banner's quotation of a door
        report's last line would not pair as written, so the wrap could alter it; `banner_text` refuses, naming the report.
        Paired as written, the same last line is placed."""
        import copy
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        cc = copy.copy(c)
        cc.m = copy.deepcopy(c.m)
        cc.m["substance"]["what_it_is"] += ' The fold reads "one mark.'
        lane = ending_lane(lane, "DOOR-FX1-b-r2-5004.md", ENDING_399)
        with mock.patch.object(carry, "home", lambda: HOME), self.assertRaisesRegex(landing.Refused, re.escape(
                "the banner cannot quote the last line of `DOOR-FX1-b-r2-5004.md` unaltered: a quotation mark or a "
                "backtick before it in the banner stands unpaired")):
            write.wrap_banner(texts.tidy(texts.banner_text(cc, f, lane)))
        with mock.patch.object(carry, "home", lambda: HOME):
            wrapped = write.wrap_banner(texts.tidy(texts.banner_text(c, f, lane)))
        self.assertIn(f'ending "{ENDING_399}"', " ".join(ln[2:] for ln in wrapped.rstrip("\n").split("\n")))

    def test_a_quoted_copy_of_an_ending_before_the_doors_count_does_not_stand_for_the_counts_own_quotation(self):
        """The hand's words before the doors count quote a door report's last line whole, then leave one quotation mark
        unpaired: the copy pairs, the doors count's own quotation of the line does not, so the wrap could alter the count's
        copy; `banner_text` refuses, naming the report, at every length of the words before it. Without the unpaired mark
        the same banner is placed and the doors count holds the line quoted."""
        import copy
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        lane = ending_lane(lane, "DOOR-FX1-b-r2-5004.md", ENDING_399)
        for k, stray in itertools.product(range(40), (True, False)):
            cc = copy.copy(c)
            cc.m = copy.deepcopy(c.m)
            cc.m["substance"]["what_it_is"] += (" " + "w " * k + f'The door gave it the ending "{ENDING_399}".'
                                                + (' The fold reads "one mark.' if stray else ""))
            with self.subTest(k=k, stray=stray), mock.patch.object(carry, "home", lambda: HOME):
                if stray:
                    with self.assertRaisesRegex(landing.Refused, re.escape(
                            "the banner cannot quote the last line of `DOOR-FX1-b-r2-5004.md` unaltered: a quotation mark "
                            "or a backtick before it in the banner stands unpaired")):
                        texts.banner_text(cc, f, lane)
                    continue
                wrapped = write.wrap_banner(texts.tidy(texts.banner_text(cc, f, lane)))
                joined = " ".join(ln[2:] for ln in wrapped.rstrip("\n").split("\n"))
                self.assertIn(f'ending "{ENDING_399}"', joined.split("THE DOORS.", 1)[1])

    def test_an_ending_holding_a_control_character_refuses_naming_the_report(self):
        """A carried door report's last line holding an ASCII control character, the NUL the wrap uses as its glue or a DEL:
        `banner_text` refuses, naming the report, before the wrap."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        for last in ("SAFE" + write.GLUE + "as read", "SAFE" + chr(127) + "as read"):
            with self.subTest(last=repr(last)), mock.patch.object(carry, "home", lambda: HOME), self.assertRaisesRegex(
                    landing.Refused, re.escape("the banner cannot give the last line of `DOOR-FX1-b-r2-5004.md` unaltered: "
                                               "it is empty, or holds a control character")):
                texts.banner_text(c, f, ending_lane(lane, "DOOR-FX1-b-r2-5004.md", last))

    def test_the_counts_name_what_they_count_with_nothing_held(self):
        """Doors 6571 A1, 6587 A1 and 6588 A1-A2 (engine follow-up, item b): with nothing held, every count of reports
        names its population, the reports the hand saved and the manifest names as of the landing commit; the doors
        count says a report written after the commit is not counted; the verdicts say they count the carried reports."""
        self.passes("dry")
        o = self.root / "out"
        msg, banner, ent, readme = ((o / n).read_text(encoding="utf-8")
                                    for n in ("land-msg.txt", "banner.txt", "log-entry.txt", "README-doors.md"))
        self.assertIn("The doors. 4 door reports carried, of the 4 door reports the hand saved and this manifest names as of this commit "
                      "(a report written after this commit, such as the CI door's review of this pull request, is not counted); of the carried, 1 ending REFUSED and 3 ending SAFE. Each "
                      "carried door report, by its opening heading (cut at 240 characters) and its last line, with any `**B<n>.` or "
                      "`**B<n> — <words>.` heading it holds, a home path in any of them written `<HOME>`:", msg)
        self.assertIn("THE DOORS. 4 carried door reports read it, of the 4 door reports the hand saved and this manifest names as of this commit "
                      "(a report written after this commit, such as the CI door's review of this pull request, is not counted); of the carried, 1 ending REFUSED and 3 ending SAFE.", banner)
        self.assertIn("the records lane carries the other 5 reports the hand saved and this manifest names as of this commit in 1 pull request "
                      "after this one (ruling 279).", banner)
        for t in (msg, ent):
            self.assertIn("The records lane (ruling 279) carries the other 5 reports the hand saved and this manifest names as of this commit, 3 "
                          "door and 2 maker or investigator, in 1 pull request after this one", t)
        self.assertIn("The 5 other reports the hand saved and this manifest names as of this commit follow in the records lane", readme)
        for t in (msg, banner, ent, readme):
            self.assertNotRegex(t, r"door reports? on this unit|the unit's other|in their reports' own words")

    def test_a_ruling_named_only_in_a_quoted_heading_is_not_claimed_as_listed(self):
        """Door 6587's A2 (engine follow-up, item c): a door's heading, quoted in the message, names a ruling the law list
        does not carry, because `named_rulings` sets quotations aside. The log entry's sentence is true of that: it claims
        only the rulings the message's own words cite, and says a ruling named inside a quotation is not listed."""
        p = self.root / "hand/exchange/session/DOOR-FX1-b-r2-5004.md"
        p.write_text(p.read_text().replace("the second door on FX-1", "the second door on FX-1, under ruling 64"))
        self.pin_hand()
        self.passes("dry")
        msg, ent = ((self.root / "out" / n).read_text(encoding="utf-8") for n in ("land-msg.txt", "log-entry.txt"))
        self.assertIn("the second door on FX-1, under ruling 64\"", msg)           # the case: quoted, named
        self.assertNotIn("- ruling 64,", msg)                                       # and not in the law list
        self.assertNotIn("every ruling it cites with its line", ent)
        self.assertIn("The landing message lists, each with its line, every ruling its own words cite (one named only "
                      "inside a quotation or a pasted heading is not listed)", ent)
        # door 7013's A9 (N10): a carried report that is not a door's, ends REFUSED, and opens with a heading naming a
        # ruling no engine word cites; its heading is quoted in the message's line for such reports, and not listed
        x, name = "exchange/session/", "M-FX1-5017-report.md"
        put(self.root / "hand" / x, name, report("MAKER 5017: FX-1, a cut it set aside under ruling 89", "Stopped.", "REFUSED"))
        h = self.root / "hand" / x / name
        self.m["records"]["lane"].append({"path": x + name, "sha256": landing.sha256(h.read_bytes()), "last": "REFUSED"})
        self.passes("dry")
        msg = (self.root / "out" / "land-msg.txt").read_text(encoding="utf-8")
        self.assertIn(f"`{name}` (maker 5017, its first read), which opens \"MAKER 5017: FX-1, a cut it set aside under ruling 89\"", msg)
        self.assertNotIn("- ruling 89,", msg)

    def test_with_no_carried_refusal_the_entry_says_so_plainly(self):
        """Door 6588's A7 (engine follow-up, item c): when no carried report ends REFUSED, the log entry says so, and
        claims nothing of refusals that do not exist."""
        p = self.root / "hand/exchange/session/DOOR-FX1-a-5001.md"
        p.write_text(report("# DOOR 5001: the ordinary door on FX-1, first read", "## BLOCKING\n\n**None.**", "SAFE"))
        self.pin_hand()
        self.passes("dry")
        ent = (self.root / "out" / "log-entry.txt").read_text(encoding="utf-8")
        self.assertIn("is not listed); no carried report ends REFUSED.", ent)
        self.assertNotIn("every refusal", ent)
        self.assertNotIn("REFUSED", (self.root / "out" / "land-msg.txt").read_text(encoding="utf-8").split("Reversal:")[0]
                         .split("The doors")[1].split("The records.")[0])

    def test_every_generated_text_copies_no_ruling_in_its_own_words(self):
        """Ruling 241 over every text the engine generates (engine follow-up, item a): no run of 24 characters of the
        engine's own words, in any branch's rendering, is also in one of the tree's rulings files, unless the run is a
        citation, a path, a hex id, a session URL or a code identifier, or sits on a trailer a checker parses. A failure
        names the text, the line and the run's length, never the run. What it does not check that the instrument does
        (door 7004's A4): a quoted span of 12 to 23 characters; a quoted bold-id span (`"**A1. …**"`, which
        `texts.unquoted` takes out); up to 23 characters beside the parsed Landing-Basis prefix; and a run across a line
        that opens with `#`. The instrument the hand screens with stays the screen of record when a unit lands."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        rendered = every_text(c, f, lane)
        self.assertGreaterEqual(len(rendered), 60, sorted(rendered))
        cite = "exchange/RULINGS_2026-09-24.md:78"         # the line the cite-64 render's basis cites
        self.assertIn(f" 64 ({cite})", rendered["cite-64/log-entry.txt"])
        self.assertIn("; no carried report ends REFUSED", rendered["no-refusal/log-entry.txt"])      # door 7004's A4
        self.assertIn("written as `<HOME>` (ruling 287)", rendered["carried-header"])
        self.assertEqual(r241_runs(rendered, lane), [], "(text, line, length) of each run a rulings file holds")

    def test_every_ruling_a_code_landings_own_words_cite_has_its_law_list_row(self):
        """Door 7003's A3 (must (c)'s guard): every ruling number each code-landing text cites in its own words
        (`texts.unquoted`, quotations set aside), found by this test's own pattern, never `named_rulings`, has a law-list
        row in that landing's message. A `(rulings N M …)` list is read whole; `RULING_REF` reads its first number only."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        rendered = every_text(c, f, lane)
        cited = re.compile(r"(?i)\brulings? (\d+(?:(?:, and |, | and | )\d+)*)\b")
        tags = sorted({k.split("/")[0] for k in rendered if k.endswith("/land-msg.txt")})
        self.assertGreaterEqual(len(tags), 10, tags)
        for tag in tags:
            rows = {int(n) for n in re.findall(r"^- ruling (\d+),", rendered[f"{tag}/land-msg.txt"], re.M)}
            for name in [k for k in rendered if k.startswith(tag + "/")]:
                own = re.sub(r'"[^"\n]*"', " ", texts.unquoted(rendered[name], lane))
                for m in cited.finditer(own):
                    for n in map(int, re.findall(r"\d+", m.group(1))):
                        self.assertIn(n, rows, f"{name} cites ruling {n} in its own words; the message lists no row for it")
        self.assertIn("(rulings 300)", rendered["none/land-msg.txt"])
        self.assertTrue(any(cited.search(texts.unquoted(t, lane)) and "290" in t for t in rendered.values()))

    def test_the_citation_class_passes_a_cited_ruling_and_no_sentence_around_one(self):
        """The corpus screen's citation class is a whole span, never a prefix or a suffix: a ruling's number with its .md
        path and line passes, with or without "ruling" before it; a sentence of invented words that only begins with
        "ruling N", or only ends in a parenthesised path, is screened as words."""
        at = "exchange/RULINGS_2026-09-24.md:78"
        for span in (f"64 ({at}):", f"ruling 64 ({at})", "rulings 300 (RULINGS_2026-10-14.md:15-16),"):
            self.assertTrue(_excused(span, span.split(" (")[0] + " (exchange"), span)
        for span in ("ruling 7 lets the fixture fold its quiet flag twice", "the fixture folds twice (exchange/FOLD.md:3)",
                     "ruling 7 folds the fixture (exchange/FOLD.md:3)"):
            self.assertFalse(_excused(span, span), span)
        # one token (door 7003's S9): a path, a hex id, a session URL or a code identifier passes; a hyphen-joined
        # run of words is screened as words
        for tok in (at, "c0ffee2015550000c0ffee", "https://claude.ai/code/session_fixture", "record_facts"):
            self.assertTrue(_excused(tok, tok), tok)
        self.assertFalse(_excused("the-fixture-folds-its-quiet-flag", "the-fixture-folds-its-quiet-flag"))

    # ---- S2 (engine follow-up 2): the README row and the texts count the saves -----------------------------------
    def test_the_saves_and_their_withheld_spans_are_counted_true_at_every_site_over_every_population(self):
        """S2: over populations of 0, 1 and 2 saves across the code lane, the records lane and two parts, the message's
        records paragraph, the code entry, each records entry and records message count the saves and the spans withheld
        over their own population, naming ruling 320 with its line only where there is a save; each save's README row
        gives its count and the writer's original report's sha256 (16 hex); the law list carries ruling 320 exactly when
        a text names it. A README whose rows hold a save says in its head that a save's last two cells are read from its
        header (G1), and its ruling-320 sentence gives the header's first line as that line states it (G2), a save that is
        also `<HOME>`-redacted included; a README with none keeps round 2's head."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        f320, l320 = texts.ruling_line(c, 320)
        said = lambda n, k: ("No carried report is a save with withheld spans." if not n else
                             f"{n} carried report{' is a save' if n == 1 else 's are saves'} marking withheld spans under "
                             f"ruling 320 ({f320}:{l320}), withholding {k} span{'' if k == 1 else 's'} in all: as each save's "
                             "header states, each span was replaced, before the hand saved the file, by a marker naming how "
                             "many characters it replaced, the header giving the count and the writer's original report's "
                             "sha256, which its README row repeats; the engine never compares a save with its original, and "
                             "a marker in a quoted heading or last line stands where a span was withheld.")
        # (code saves, records saves in part 1, saves in part 2): (whole lane), per records part
        for kw, whole, parts in (({}, (0, 0), [(0, 0)]), ({"code": [0, 2]}, (1, 2), [(0, 0)]), ({"code": [1, 3]}, (2, 4), [(0, 0)]),
                                 ({"records": [2]}, (1, 2), [(1, 2)]), ({"records": [1, 3]}, (2, 4), [(2, 4)]),
                                 ({"part2": [1]}, (1, 1), [(0, 0), (1, 1)]), ({"records": [1], "part2": [2, 2]}, (3, 5), [(1, 1), (2, 4)])):
            with self.subTest(population=kw):
                ln = saves_lane(lane, **kw)
                with mock.patch.object(carry, "home", lambda: HOME):
                    t = texts.generate(c, f, ln)
                    recs = [(texts.records_entry(c, ln, k), texts.records_message(c, ln, k, carry.size_line(1000, ln, 1)))
                            for k in range(1, len(ln["parts"]) + 1)]
                for name in ("land-msg.txt", "log-entry.txt"):
                    self.assertIn(said(*whole), t[name], name)
                    self.assertEqual(SAVES_WORDS in t[name], bool(whole[0]), f"{name}: the saves clause, attributed (E4a)")
                self.assertEqual(len(recs), len(parts))
                for k, ((ent, msg), want) in enumerate(zip(recs, parts), 1):
                    self.assertIn(said(*want), ent, f"records entry {k}")
                    self.assertIn(said(*want), msg, f"records message {k}")
                    self.assertEqual("ruling 320" in ent + msg, bool(want[0]), f"part {k} names ruling 320 only with a save")
                rows = re.findall(r"^- ruling 320, .*$", t["land-msg.txt"], re.M)
                self.assertEqual(rows, [f"- ruling 320, {texts.ENGINE_GLOSS[320]} ({f320}:{l320});"] if whole[0] else [])
                if not whole[0]:
                    self.assertFalse(any("ruling 320" in x for x in t.values()), "no save, no ruling 320")
                for r in ln["code"] + ln["records"]:
                    g = carry.group(r)
                    part = next((k for k, p in enumerate(ln["parts"], 1) if any(r is x for x in p)), None)
                    rd = carry.readme(c, [x for x in (ln["parts"][part - 1] if part else ln["code"]) if carry.group(x) == g
                                          and not x.get("placeholder")] or [r], g, part=part, lane=ln)
                    row = next(x for x in rd.split("\n") if x.startswith(f"| `{r['name']}` |"))
                    cells = [x.strip() for x in row.strip("|").split("|")]
                    self.assertEqual(cells[-2:], [str(r["withheld"]), f"`{r['orig'][:16]}`"] if r["withheld"] else ["—", "—"], row)
                    has = any(x["withheld"] for x in (ln["parts"][part - 1] if part else ln["code"]) if carry.group(x) == g)
                    self.assertEqual("ruling 320" in rd, has, "a README names ruling 320 only with a save")
                    self.assertEqual(SAVES_WORDS in rd, has, "the README's saves clauses, attributed (E4a)")
                    self.assertEqual(README_320 in rd, has, "the README's ruling-320 sentence (E4b)")
                    self.assertEqual((README_HEAD_SAVE in rd, README_HEAD_PLAIN in rd), (has, not has),
                                     "the README head names a save's last two cells as its header's, only with a save (G1)")
                    self.assertEqual(README_320_FIRST_LINE in rd, has, "the header's first line, as it states it (G2)")
        with self.subTest(population="a records save also `<HOME>`-redacted (E4b)"):
            ln = saves_lane(lane, records=[2])
            sv = next(r for r in ln["parts"][0] if r["withheld"])
            rows = [{**r, "subs": 1} if r is sv else r for r in ln["parts"][0] if carry.group(r) == carry.group(sv)]
            with mock.patch.object(carry, "home", lambda: HOME):
                rd = carry.readme(c, rows, carry.group(sv), part=1, lane=ln)
            self.assertIn(README_320 + f"{f320}:{l320})", rd)
            self.assertIn(README_HEAD_SAVE, rd, "G1")
            self.assertIn(README_320_FIRST_LINE, rd, "G2")
            self.assertTrue(carry.carried_bytes({**next(r for r in rows if r["withheld"]), "body": "x"}).startswith(
                "*Carried by the landing engine"), "the save's carried file opens with ruling 287's line")

    def test_the_banner_says_what_a_marker_is_exactly_when_a_quotation_it_carries_holds_one(self):
        """E4c: the banner quotes a REFUSED report's heading or its B headings; when a quotation holds a marker it carries
        the message's closing clause once, that a marker stands where a span was withheld, and with none it carries none.
        G3: the clause is decided over the heading before its 240-character cut, so a cut inside a marker, which leaves
        only the marker's opening words in the banner, keeps the clause."""
        rc, out = self.dried()
        self.assertEqual(rc, 0, "the class's shared dry run refused: " + out[-600:])
        c, f, lane = self._message_inputs
        mark = "[withheld under ruling 320: 7 characters]"
        for case, h, b, want in (("a REFUSED report's heading holding a marker", f"MAKER 5015: FX-1, a cut {mark}", [], 1),
                                 ("a B heading holding a marker", "MAKER 5015: FX-1, a cut", [f"**B1. The fold's {mark} flag.**"], 1),
                                 ("a heading and a B heading holding none", "MAKER 5015: FX-1, a cut", ["**B1. The fold's flag.**"], 0),
                                 ("a heading holding none, no B heading", "MAKER 5015: FX-1, a cut", [], 0),
                                 ("a REFUSED report's heading whose 240-character cut falls inside a marker", CUT_MARK_HEADING, [], 1)):
            with self.subTest(case=case):
                with mock.patch.object(carry, "home", lambda: HOME):
                    banner = texts.banner_text(c, f, refused_maker_lane(lane, h, b))
                self.assertIn("MAKER 5015" if not b else "The fold's", banner, "the quotation is in the banner")
                if h is CUT_MARK_HEADING:
                    self.assertTrue("[withheld under" in banner and mark not in banner, "the cut falls inside the marker")
                self.assertEqual(banner.count(MARKER_CLAUSE), want, case)

    # ---- S3 (engine follow-up 2): a held report never passes as carried -------------------------------------------
    def test_a_report_named_not_carried_and_carried_at_once_refuses_before_any_text(self):
        """S3, the bypass door's question: a report named under [records].not_carried that is also a lane row or the
        final maker, by path or by its file name from another directory, and a lane row named twice, each refuse before
        any text is generated, naming the file only, where the base carried the file while its texts called it not
        carried; the signing door's overlap already refused (A13) and still does."""
        x, inv = "exchange/session/", "INV-FX1-5000.md"
        other = self.root / "hand" / "exchange/other"
        other.mkdir(parents=True)
        (other / inv).write_text((self.root / "hand" / x / inv).read_text())
        held = lambda path: (lambda m: m["records"]["not_carried"].append({"path": path, "why": "held for the fixture"}))
        for case, edit, fragment in (
                ("a lane row, by path", held(x + inv), f"{x}{inv} is named not carried and is a carried row by its file name"),
                ("the final maker, by path", held(self.m["records"]["final_maker"]["path"]),
                 f"{self.m['records']['final_maker']['path']} is named not carried and is a carried row by its file name"),
                ("a lane row, by file name from a second directory", held("exchange/other/" + inv),
                 f"exchange/other/{inv} is named not carried and is a carried row by its file name"),
                ("a lane row named twice", lambda m: m["records"]["lane"].append(dict(m["records"]["lane"][-1])),
                 f"{inv} is named twice among the carried rows"),
                ("the signing door, by path", held(self.m["records"]["signing_door"]["path"]),
                 "DOOR-FX1-banner-5003.md is a fixed carried row, never the signing door's report")):
            with self.subTest(case=case):
                m = json.loads(json.dumps(self.m))
                edit(m)
                with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
                    self.refuses("dry", fragment, m=m)
                self.assertFalse(generated.called, "refused before any text is generated")

    # ---- S1 (engine follow-up 2): a disclosed-substitution save is read strictly, carried and guarded ----------------
    def put_save(self, text, x="exchange/session/", name="INV-FX1-5000.md"):
        """The records lane's investigator report (or the report `name` gives, the final maker's included) rewritten as
        `text`, its manifest row re-pinned to those bytes."""
        put(self.root / "hand" / x, name, text)
        row = next(r for r in self.m["records"]["lane"] + [self.m["records"]["final_maker"]] if r["path"] == x + name)
        row.update(sha256=landing.sha256(text.encode()), last=landing.last_line(text))

    def land_code(self):
        """dry, the banner door quoting the PACKAGE, run, and main receiving what run staged: the code landing, so that
        `records` may follow; returns the run's manifest path in the hand."""
        out = self.passes("dry")
        pkg = next(ln.split()[1] for ln in out.split("\n") if ln.startswith("PACKAGE "))
        door = self.root / "hand/exchange/session/DOOR-FX1-banner-5003.md"
        door.write_text(door.read_text().replace("Read the package.", f"Read the package.\n\nPACKAGE {pkg}"))
        with self.real_origin()[0], self.real_origin_prs():
            self.assertIn("READY", self.passes("run"))
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-F", str(self.root / "out" / "run" / "land-msg.txt"))
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")
        return self.root / "hand" / "run-manifest.toml"

    def test_a_disclosed_substitution_save_is_read_by_its_header_and_carried_through_dry_and_records(self):
        """S1 (i): a save with two markers in the records lane is recognized by its two header lines, its count and the
        original's sha256 read, its heading taken after the header, and carried through dry and records byte for byte,
        the markers passing the tree's guard."""
        text = disclosed(WRITERS, ["QZALPHA", "QZBETA"])
        self.put_save(text)
        with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
            run_m = self.land_code()
        rp = next(r for r in generated.call_args_list[0].args[2]["records"] if r["name"] == "INV-FX1-5000.md")
        self.assertEqual((rp["withheld"], rp["orig"]), (2, landing.sha256(WRITERS.encode())))
        self.assertEqual(rp["heading"], "INVESTIGATOR 5000: the fixture's question, saved by disclosure")
        self.assertEqual(rp["last"], "REPORT-ONLY")
        with mock.patch.object(checks, "remote_main", lambda d: git(d, "rev-parse", "HEAD")), self.real_origin_prs():
            self.assertIn("READY — records part 1 of 1", self.passes("records", mpath=run_m, extra=["--part", "1"]))
        carried = (self.clone / "evidence/makers/fx-1-2026-10-14/INV-FX1-5000.md").read_text()
        self.assertEqual(carried, text, "the save is carried as the hand saved it")
        self.assertNotIn("QZALPHA", carried)

    def test_a_save_whose_header_its_markers_or_its_bytes_disagree_refuses_naming_the_file_only(self):
        """S1 (ii)-(v): a span NOT replaced under a header still counting it, a malformed header, a count of 0, a marker
        in an ordinary save or outside the marker's form, and a look-alike (a zero-width space inside its words or
        full-width brackets: G5, shaped after format characters are removed and NFKC applied) in a save or an ordinary
        report each refuse in one line naming the file, never its words; and each refusal the guard makes today still
        refuses inside a save."""
        name, good = "INV-FX1-5000.md", disclosed(WRITERS, ["QZALPHA", "QZBETA"])
        self.put_save(good)
        with mock.patch.object(texts, "generate", wraps=texts.generate) as generated:
            self.passes("dry")
        rp = next(r for r in generated.call_args_list[0].args[2]["records"] if r["name"] == name)
        self.assertEqual(rp["withheld"], 2, "the save is recognized before its tampers are tried")
        mark7 = "[withheld under ruling 320: 7 characters]"
        h1, h2 = good.split("\n")[:2]
        cases = {
            "(ii) one span not replaced, the header still saying 2": (good.replace(mark7, "QZALPHA"), "counts 2 withheld span(s) and its bytes hold 1 marker(s)"),
            "(ii) a third marker the header does not count": (good.replace("REPORT-ONLY", mark7 + "\n\nREPORT-ONLY"), "counts 2 withheld span(s) and its bytes hold 3 marker(s)"),
            "(iii) line 1 naming a role no save has": (good.replace(h1, h1.replace("investigator 5000", "writer 5000")), "does not match its two lines whole"),
            "(iii) line 2 with a short digest": (good.replace(h2, h2.replace(landing.sha256(WRITERS.encode()), "ab" * 31)), "does not match its two lines whole"),
            "(iii) line 2 without line 1": ("\n".join(["*Saved verbatim by the hand.*"] + good.split("\n")[1:]), "does not match its two lines whole"),
            "(iii) line 1 without line 2": (good.replace(h2 + "\n", "", 1), "does not match its two lines whole"),
            "(iii) a count of 0": (good.replace("320, 2 span(s)", "320, 0 span(s)"), "counts 0 withheld span(s)"),
            "(iii) no empty line 3": (good.replace(h2 + "\n\n", h2 + "\n", 1), "does not match its two lines whole"),
            "(iv) the singular noun with a count above 1": (good.replace(mark7, "[withheld under ruling 320: 7 character]"), "not the marker's form"),
            "(iv) the plural noun with a count of 1": (good.replace(mark7, "[withheld under ruling 320: 1 characters]"), "not the marker's form"),
            "(iv) a marker in an ordinary save": (report("# INVESTIGATOR 5000: the fixture's question", "Measured " + mark7 + ".", "REPORT-ONLY"),
                                                 "a withheld-span marker under no disclosed-substitution header"),
            "(iv) a marker whose number is 0": (good.replace(mark7, "[withheld under ruling 320: 0 characters]"), "not the marker's form"),
            "(iv) a marker whose number is zero-led": (good.replace(mark7, "[withheld under ruling 320: 07 characters]"), "not the marker's form"),
            "(iv) a marker carrying words": (good.replace(mark7, "[withheld under ruling 320: 7 characters, QZALPHA]"), "not the marker's form"),
            "(iv) a marker naming another ruling": (good.replace(mark7, "[withheld under ruling 241: 7 characters]"), "not the marker's form"),
            "(iv) a marker in another case and spacing": (good.replace(mark7, "[Withheld  under ruling 320 : 7 characters]"), "not the marker's form"),
            # E2 (L7): the count is ASCII digits only; a non-ASCII decimal digit is marker-shaped and not the form
            "(iv) a marker whose count is an ASCII digit then a non-ASCII decimal digit": (
                good.replace(mark7, "[withheld under ruling 320: 7\u0667 characters]"), "not the marker's form"),
            "(iv) a marker whose count is a non-ASCII decimal digit alone": (
                good.replace(mark7, "[withheld under ruling 320: \u0667 characters]"), "not the marker's form"),
            # G5 (L10): a look-alike, shaped once format characters are removed and NFKC applied, beside the true markers
            "(iv) a look-alike with a zero-width space inside its first word, beside the true markers": (
                good.replace("REPORT-ONLY", "[with\u200bheld under ruling 320: 7 characters]\n\nREPORT-ONLY"), "not the marker's form"),
            "(iv) a look-alike in full-width brackets, beside the true markers": (
                good.replace("REPORT-ONLY", "\uff3bwithheld under ruling 320: 7 characters\uff3d\n\nREPORT-ONLY"), "not the marker's form"),
            "(iv) a look-alike with a zero-width space, in an ordinary report": (
                report("# INVESTIGATOR 5000: the fixture's question", "Measured [with\u200bheld under ruling 320: 7 characters].",
                       "REPORT-ONLY"), "a withheld-span marker under no disclosed-substitution header"),
        }
        for case, (text, fragment) in cases.items():
            with self.subTest(case=case):
                self.put_save(text)
                line = self.refuses("dry", fragment)
                self.assertIn(name, line)
                self.assertNotIn("QZ", line, "the refusal names the file, never its words")
        with self.subTest(case="the marker's form described with a letter for its count, in an ordinary save, is carried"):
            self.put_save(report("# INVESTIGATOR 5000: the fixture's question", "The form is [withheld under ruling 320: n characters].",
                                 "REPORT-ONLY"))
            self.passes("dry")
        account = Path(HOME).name                     # the fixture's account, as the engine's patched home names it
        for case, (text, fragment, spy) in {
                "(v) person data, through the spy": (good.replace("twice", "twice QZPERSON"), "the person-data guard returns ['marker']", lambda t: "QZPERSON" in t),
                "(v) a receipt-shaped run": (good.replace("twice", "twice " + "Qz9" * 14 + "Q"), "receipt-shaped string(s)", None),
                "(v) a digest-claim line": (good.replace("REPORT-ONLY", "ab" * 32 + "  x.md\n\nREPORT-ONLY"), "a line check_landing would read as a digest claim", None),
                "(v) the account name": (good.replace("twice", f"twice {account}"), "carries the account name", None)}.items():
            with self.subTest(case=case):
                self.put_save(text)
                with mock.patch.object(carry, "tree_pii_module", guard_spy(spy) if spy else carry.tree_pii_module):
                    self.refuses("dry", fragment)

    def test_a_save_carried_on_a_main_that_heads_no_ruling_320_refuses(self):
        """S1 (vi), L1's dependency: a save's header cites ruling 320, so a main whose rulings files head none refuses
        with the ruling-line refusal (rule 36) inside `carry.lanes`, before any text is generated or the code lane carried.
        In a records lane of two reports or more, as the fixture's five, a save is refused there twice over: by
        `carry.lanes`' own call and, were it gone, by the README of the part `carry.lanes` sizes with it (a lane's first
        report is sized only with the next). Two cases this test holds sit in no part `carry.lanes` sizes with a second report, so only
        `carry.lanes`' own call refuses them before `carry.code_lane`: a save as the code lane's final maker (a state the
        engine admits today; whether ruling 320 reaches it is root's question), and a records lane whose only report is a
        save, the lane's other rows named not carried, each with its reason. Those two cases are the call's witnesses
        (7018's Q5; door 7041's case (c)). A save as the signing door's report, read only at `run`, sits in no records part
        either; this test does not hold it."""
        rel = "exchange/RULINGS_2026-10-14.md"
        kept = (self.clone / rel).read_text()
        self.main_moves(rel, kept.replace("\n**320 — ruling 320 of the fixture.** Selected: **\"Yes\"**.\n", ""))
        self.assertNotIn("**320 — ", (self.clone / rel).read_text())
        x, fm = "exchange/session/", "M-FX1-5002-round2-report.md"
        inv, final = ((self.root / "hand" / x / n).read_text() for n in ("INV-FX1-5000.md", fm))
        maker = "# MAKER 5002, FX-1, round 2: the final cut\n\nMeasured QZALPHA once.\n\nTip, not pushed: def\n"
        for case, (inv_text, final_text, alone) in {
                "a save in the records lane": (disclosed(WRITERS, ["QZALPHA", "QZBETA"]), final, False),
                "a save as the code lane's final maker, its header naming maker 5002":
                    (inv, disclosed(maker, ["QZALPHA"], role="maker", number="5002"), False),
                "a records lane whose only report is a save, the other rows named not carried":
                    (disclosed(WRITERS, ["QZALPHA", "QZBETA"]), final, True)}.items():
            with self.subTest(case=case):
                self.put_save(inv_text)
                self.put_save(final_text, name=fm)
                m = None
                if alone:           # door 7041's case (c): the lane cut to the save, so `checks.inputs` still passes
                    m = json.loads(json.dumps(self.m))
                    row = next(r for r in m["records"]["lane"] if r["path"] == x + "INV-FX1-5000.md")
                    m["records"]["not_carried"] += [{"path": r["path"], "why": "held for the fixture"}
                                                    for r in m["records"]["lane"] if r is not row]
                    m["records"]["lane"] = [row]
                with mock.patch.object(texts, "generate", wraps=texts.generate) as generated, \
                        mock.patch.object(carry, "code_lane", wraps=carry.code_lane) as carried:
                    self.refuses("dry", "the generated texts name ruling 320, which no rulings file on main heads (rule 36)", m=m)
                self.assertFalse(generated.called or carried.called,
                                 "carry.lanes refuses before any text is generated or the code lane carried (7018's Q5)")

    def test_a_records_entry_the_guard_refuses_is_never_written_to_the_log(self):
        """E3 (7018's Q13): `write.append_entry` runs the tree's guard over the entry before its write, so an entry the
        guard refuses leaves session/HANDOFF_LOG.md byte for byte as it was."""
        log = self.clone / "session/HANDOFF_LOG.md"
        before = log.read_bytes()
        ent = "\n## QZENTRY a fictional records entry\n\nline two\nline three\nline four\nline five"
        with mock.patch.object(carry, "tree_pii_module", guard_spy(lambda t: "QZENTRY" in t)):
            with self.assertRaises(landing.Refused) as r:
                write.append_entry(None, self.clone, ent)
        self.assertIn("the person-data guard returns ['marker']", str(r.exception))
        self.assertEqual(log.read_bytes(), before, "nothing appended when the guard refuses")

    # ---- E1 (engine follow-up 2, round 2): a save's header names the writer its row is filed by --------------------
    def test_a_save_whose_header_names_another_writer_than_its_row_refuses_naming_the_file_only(self):
        """E1 (L6): a save's header must name the writer the engine files it by, its role the kind the file name gives and
        its number the agent its heading or name gives (7018's case: door 5014 over the maker 5015 row; a role-only and a
        number-only mismatch), refusing in one line naming the file only; the header naming the row's own writer carries."""
        x, mk = "exchange/session/", "M-FX1-5015-report.md"
        m5015 = "# MAKER 5015: FX-1, a cut it would not stand behind\n\nMeasured QZALPHA once.\n\nREPORT-ONLY\n"
        put(self.root / "hand" / x, mk, m5015)
        self.m["records"]["lane"].append({"path": x + mk, "sha256": "", "last": ""})
        good_inv, good_mk = disclosed(WRITERS, ["QZALPHA"]), disclosed(m5015, ["QZALPHA"], role="maker", number="5015")
        for case, (inv, mtext, bad) in {
                "7018's case: door 5014 over the maker 5015 row": (good_inv, disclosed(m5015, ["QZALPHA"], role="door", number="5014"), mk),
                "the role only: door 5000 over the investigator 5000 row": (disclosed(WRITERS, ["QZALPHA"], role="door"), good_mk, "INV-FX1-5000.md"),
                "the number only: investigator 5001 over the investigator 5000 row": (disclosed(WRITERS, ["QZALPHA"], number="5001"), good_mk, "INV-FX1-5000.md")}.items():
            with self.subTest(case=case):
                self.put_save(inv)
                self.put_save(mtext, name=mk)
                line = self.refuses("dry", f"{x}{bad}'s save header names a writer other than the one its file name and heading give")
                self.assertNotIn("QZ", line, "the refusal names the file, never its words")
        with self.subTest(case="each header naming its row's own writer is carried"):
            self.put_save(good_inv)
            self.put_save(good_mk, name=mk)
            self.passes("dry")


    # ---- H32 (`merged.ledger`) ----------
    def ledger_clone(self, stub):
        """A small clone for `merged.ledger`: `stub` as test_capability_ledger, a tracked file the tree's .gitignore
        matches (force-added), a tracked file the test's patched wall names, and an untracked file on disk."""
        w = Path(tempfile.mkdtemp(dir=self.root))
        for rel, text in {"packages/__init__.py": "", "packages/spine/__init__.py": "", "packages/spine/tests/__init__.py": "",
                          "packages/spine/tests/test_capability_ledger.py": stub, ".gitignore": "ignored.txt\n",
                          "ignored.txt": "tracked, and .gitignore matches it\n", "QZWALL-note.md": "behind the patched wall\n"}.items():
            put(w, rel, text)
        git(w, "init", "-q")
        git(w, "add", "-A", "-f")
        git(w, "commit", "-q", "-m", "the ledger form's fixture clone")
        put(w, "on-disk-only.txt", "on disk, in no index\n")
        return w

    def test_the_ledger_form_copies_the_tracked_tree_with_an_index_of_its_own_and_writes_nothing_in_the_clone(self):
        """H32, the form: the module's `git ls-files -z` in the copy exits 0 and lists exactly the clone's index less the
        walled names, the ignored file in, the untracked and the walled one out; the clone's index bytes, HEAD and status
        are the same after. Then the real module over the real tree, so the stub is no shape the engine never meets."""
        seen = self.root / "ledger-seen.txt"
        w = self.ledger_clone(LEDGER_STUB % str(seen))

        def state():
            return ((w / ".git/index").read_bytes(), git(w, "rev-parse", "HEAD"),
                    git(w, "--no-optional-locks", "status", "--porcelain"))
        before = state()
        self.assertIn("?? on-disk-only.txt", before[2])
        with mock.patch.object(merged, "WALLED", re.compile("QZWALL")):
            merged.ledger(w)
        self.assertEqual(set(seen.read_text(encoding="utf-8").split("\n")),
                         {".gitignore", "ignored.txt", "packages/__init__.py", "packages/spine/__init__.py",
                          "packages/spine/tests/__init__.py", "packages/spine/tests/test_capability_ledger.py"})
        self.assertEqual(state(), before, "the form wrote in the clone")
        merged.ledger(REPO)

    def test_a_red_or_a_testless_ledger_module_refuses_at_the_form(self):
        """H32, the refusal: a module that fails, and a module that runs no test, whose `python3 -m unittest` exits 5 on
        3.12 and later: each refuses, carrying the run's last line."""
        for case, (stub, last) in {
                "a failing test": ("import unittest\nclass Stub(unittest.TestCase):\n    def test_red(self):\n        self.fail()\n", "FAILED"),
                "no test at all": ("import unittest\n", "NO TESTS RAN")}.items():
            with self.subTest(case=case), self.assertRaisesRegex(
                    landing.Refused, f"test_capability_ledger is red on the merged tree: .*{last}"):
                merged.ledger(self.ledger_clone(stub))


#: FX-1's split threshold in the joint form's fixture: its five reports in four parts, the first of two.
SPLIT = 11_500


class JointRecordsPart(unittest.TestCase):
    """`records --joint`: one part carrying the owed records-lane reports of several landed units,
    on a fixture main where FX-1 and FX-2 each landed their code lane through the engine's own `carry.code_lane`."""

    setUpClass, tearDownClass = classmethod(LandingEngine.setUpClass.__func__), classmethod(LandingEngine.tearDownClass.__func__)
    fresh_manifest, real_origin, real_origin_prs = LandingEngine.fresh_manifest, LandingEngine.real_origin, LandingEngine.real_origin_prs

    def setUp(self, codex=False):
        LandingEngine.setUp(self)
        if codex:   # Codex manifests, on a main whose Codex-Session commit carries the fixture's address and whose own
            LandingEngine.codex(self)        # guard reads that address's domain as person data
            put(self.clone, "codex/0.txt", "0\n")
            put(self.clone, "packages/spine/pii.py", (self.clone / "packages/spine/pii.py").read_text() + STRICT_PII)
            self.push(f"a fictional codex unit\n\nCodex-Session: {CODEX_THREAD}\nCo-Authored-By: Codex <{CODEX_ADDR}>")
        h = self.root / "hand" / "exchange/session"
        put(h, "DOOR-FX2-banner-5013.md", report("# DOOR 5013: the banner door on FX-2's package", "Read the package.", "SAFE"))
        put(h, "M-FX2-5012-round2-report.md", report("MAKER 5012, FX-2, round 2: the final cut", "Built it.", "Tip, not pushed: abc"))
        put(h, "DOOR-FX2-a-5011.md", report("# DOOR 5011: the ordinary door on FX-2", "## BLOCKING\n\n**None.**", "SAFE"))
        self.m["records"]["split_bytes"] = SPLIT
        fx2 = json.loads(json.dumps(self.m))
        fx2["unit"].update(id="FX-2", title="the second fixture is kept as well")
        pin = lambda n: {"path": "exchange/session/" + n, "sha256": landing.sha256((h / n).read_bytes())}
        fx2["records"] = {"door_tag": "FX2", "globs": ["exchange/session/*FX2*"], "not_carried": [],
                          "final_maker": pin("M-FX2-5012-round2-report.md"), "lane": [pin("DOOR-FX2-a-5011.md")],
                          "signing_door": {"path": "exchange/session/DOOR-FX2-banner-5013.md"}}
        self.paths, self.fx2 = {}, fx2
        self.land(self.m, fx2)
        self.patches = self.real_origin()

    def land(self, *ms):
        """Each unit's code lane lands as `run` writes it (`carry.code_lane`), then main is pushed."""
        for m in ms:
            mp = self.root / f"{m['unit']['id'].lower()}.toml"
            mp.write_text(toml(json.loads(json.dumps(m))), encoding="utf-8")
            self.paths[m["unit"]["id"]] = mp
            with mock.patch.object(carry, "home", lambda: HOME):
                c = checks.Ctx(manifest.load(mp), self.clone, self.root / "hand", TODAY, real=False)
                carry.code_lane(c, self.clone, carry.lanes(c))
        self.push("land: " + " and ".join(m["unit"]["id"] for m in ms) + ", code lanes")

    def push(self, msg):
        git(self.clone, "add", "-A")
        git(self.clone, "commit", "-q", "-m", msg)
        git(self.clone, "push", "-q", str(self.root / "remote.git"), "main")

    def joint(self, *ids, extra=(), cmd=("records", "--joint")):
        out = io.StringIO()
        with contextlib.ExitStack() as st:
            for cm in (mock.patch.object(carry, "home", lambda: HOME), mock.patch.object(cli, "today", lambda: TODAY),
                       *self.patches, contextlib.redirect_stdout(out)):
                st.enter_context(cm)
            rc = cli.main([*cmd, *[a for i in ids for a in ("--manifest", str(self.paths.get(i, i)))], "--clone",
                           str(self.clone), "--hand", str(self.root / "hand"), "--out", str(self.root / "out"), *extra])
        return rc, out.getvalue()

    def refuses(self, fragment, *ids, **kw):
        rc, out = self.joint(*ids, **kw)
        lines = [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")]
        self.assertEqual((rc, len(lines)), (1, 1), out[-600:])
        self.assertIn(fragment, lines[0])
        return out

    def passes(self, *ids, **kw):
        rc, out = self.joint(*ids, **kw)
        self.assertEqual(rc, 0, out[-1200:])
        return out

    def lane(self, uid):
        c = checks.Ctx(manifest.load(self.paths[uid]), self.clone, self.root / "hand", TODAY, real=True)
        with mock.patch.object(carry, "home", lambda: HOME):
            return c, carry.lanes(c)

    def on_main(self):
        return dict(ln.split("\t")[::-1] for ln in git(self.clone, "ls-tree", "-r", "HEAD", "evidence").split("\n") if ln)

    def assert_once(self, *uids):
        """Every lane row of each unit on main at its `carry.dest` with its carried bytes, and no carried blob twice."""
        on = self.on_main()
        for uid in uids:
            c, lane = self.lane(uid)
            for rp in lane["records"]:
                self.assertEqual(on.get(carry.dest(c, rp), "absent").split()[-1], cli.blob_id(carry.carried_bytes(rp)), rp["name"])
        blobs = [v.split()[-1] for k, v in on.items() if not Path(k).name.startswith("README")]
        self.assertEqual(len(blobs), len(set(blobs)), "a carried report stands twice on main")

    def test_a_joint_part_stages_two_landed_units_owed_reports_at_their_pins_with_readmes_and_texts(self):
        """R1: one part, both units' owed reports at their destinations with their pinned bytes; each directory's joint
        README carries its unit's dated correction, the message names every report and each correction, and the
        six-line entry is appended."""
        out = self.passes("FX-1", "FX-2")
        self.assertIn("  FX-1: 5 owed records-lane reports of 5; 5 ride this part", out)
        self.assertIn("  FX-2: 1 owed records-lane report of 1; 1 rides this part (DOOR-FX2-a-5011.md); 0 left for a later joint part", out)
        self.assertIn("READY — a joint records part of 6 reports from 2 units staged", out)
        por = git(self.clone, "status", "--porcelain").split("\n")
        o, rmsg = self.root / "out/records-joint", (self.root / "out/records-joint/land-msg.txt").read_text()
        for uid in ("FX-1", "FX-2"):
            c, lane = self.lane(uid)
            for rp in lane["records"]:
                self.assertIn(f"A  {carry.dest(c, rp)}", por)
                self.assertEqual((self.clone / carry.dest(c, rp)).read_text(), carry.carried_bytes(rp))
                self.assertIn(f"- {carry.dest(c, rp)} (", rmsg)
            self.assertIn(f"A Dated correction, {TODAY}. The code lane's README.md for {uid} on main gives its records lane "
                          f"as {len(lane['parts'])} pull request".replace("A Dated", "A dated"), rmsg)
        readmes = sorted(x[3:] for x in por if "README-records-joint-" in x)
        self.assertEqual(readmes, ["evidence/doors/fx-1-2026-10-14/README-records-joint-1.md",
                                   "evidence/doors/fx-2-2026-10-14/README-records-joint-1.md",
                                   "evidence/makers/fx-1-2026-10-14/README-records-joint-1.md"])
        for r in readmes:
            self.assertIn("in a joint records part", (self.clone / r).read_text().split("\n")[0])
            self.assertIn("**A dated correction, 2026-10-14.**", (self.clone / r).read_text())
            self.assertIn(r, rmsg)
        self.assertIn("| `DOOR-FX2-a-5011.md` | door 5011 |", (self.clone / readmes[1]).read_text())
        ent = (o / "log-entry.txt").read_text()
        self.assertEqual(ent.count("\n"), 6)
        self.assertTrue((self.clone / "session/HANDOFF_LOG.md").read_text().endswith(ent))
        self.assertIn("— records landing: a joint records part, 6 reports of 2 units after their code landings (FX-1 and FX-2", ent)
        self.assertTrue(rmsg.startswith("records: a joint records part — 6 reports of FX-1 and FX-2 (rulings 279 290; rule 38)"))
        self.assertEqual(len([p for p in rmsg.split("\n\n") if p.startswith("Correction:")]), 1)
        self.assertIn(f"Landing-Basis: founder 2026-10-14 · ruling 279 (exchange/RULINGS_2026-10-14.md:5): {MAINS_RECORDS_STATEMENT}", rmsg)
        stated = int(re.search(r"its diff, measured as the CI door measures it, is ([\d,]+) bytes", rmsg).group(1).replace(",", ""))
        self.assertEqual(stated, carry.diff_bytes(self.clone))
        self.assertLessEqual(stated, carry.JOINT_LIMIT)
        self.assertFalse([x for x in por if x[3:].startswith("evidence/captures/")], "nothing under MANIFEST_PREFIXES")

    def test_a_codex_units_records_part_and_a_joint_part_it_leads_end_with_its_codex_trailers(self):
        """For Codex manifests on a main whose own guard reads the Codex address's domain as person data, `records`
        stages FX-1's part 1 and `records --joint` a part FX-1 leads, each message ending with the Landing-Basis,
        `Codex-Session: <its thread>` and `Co-Authored-By: Codex <the address main's history carries>`, with no
        Claude trailer: the message guard of each reads every line but that last one."""
        self.setUp(codex=True)
        self.assertEqual(carry.tree_pii(self.clone)(CODEX_LINE), ["email"])
        for cmd, ids, msg in ((("records", "--part", "1"), ("FX-1",), "records-1"), (("records", "--joint"), ("FX-1", "FX-2"),
                                                                                   "records-joint")):
            with self.subTest(form=msg):
                git(self.clone, "reset", "-q", "--hard")
                git(self.clone, "clean", "-qfd")
                self.passes(*ids, cmd=cmd)
                text = (self.root / "out" / msg / "land-msg.txt").read_text()
                last = LandingEngine.final_paragraph(text)
                self.assertTrue(last[-3].startswith("Landing-Basis: founder 2026-10-14 · ruling 279 "), last)
                self.assertEqual(last[-2:], [f"Codex-Session: {CODEX_THREAD}", CODEX_LINE])
                self.assertNotIn("Claude-Session", text)
                self.assertNotIn("landing-bot@example.org", text)

    def hands(self, fx1, fx2):
        land, claude = self.land, dict(self.m["basis"])

        def landed(*ms):
            for m, h in zip(ms, (fx1, fx2)):
                if h == "claude":
                    m["basis"] = dict(claude)
            land(*ms)
        with mock.patch.object(self, "land", landed):
            self.setUp(codex=True)

    def owes_nothing(self, uid):
        c, lane = self.lane(uid)
        for rp in lane["records"]:
            put(self.clone, carry.dest(c, rp), carry.carried_bytes(rp))
        self.push(f"{uid}'s reports land at their pins")

    def guard_calls(self, *ids):
        real, calls = texts.guarded, []

        def spy(c, msg):
            kept = real(c, msg)
            calls.append((manifest.hand(c.m), msg[len(kept):] if msg.startswith(kept) else None))
            return kept
        with mock.patch.object(texts, "guarded", spy):
            out = self.passes(*ids)
        return out, calls, (self.root / "out/records-joint/land-msg.txt").read_text()

    def test_a_joint_part_a_codex_unit_leads_is_guarded_as_codex_when_a_claude_unit_owing_nothing_is_named_first(self):
        self.hands("codex", "claude")
        self.owes_nothing("FX-2")
        out, calls, text = self.guard_calls("FX-2", "FX-1")
        self.assertIn("READY — a joint records part of ", out)
        self.assertEqual(LandingEngine.final_paragraph(text)[-2:], [f"Codex-Session: {CODEX_THREAD}", CODEX_LINE])
        self.assertEqual(calls, [("codex", CODEX_LINE + "\n")] * 2)

    def test_a_joint_part_a_claude_unit_leads_is_guarded_as_claude_when_a_codex_unit_owing_nothing_is_named_first(self):
        self.hands("claude", "codex")
        self.owes_nothing("FX-2")
        out, calls, text = self.guard_calls("FX-2", "FX-1")
        self.assertIn("READY — a joint records part of ", out)
        self.assertTrue(LandingEngine.final_paragraph(text)[-2].startswith("Claude-Session: "))
        self.assertNotIn(CODEX_ADDR, text)
        self.assertEqual(calls, [("claude", "")] * 2)

    def test_a_manifest_or_report_off_its_landed_digest_or_pin_or_unlanded_refuses(self):
        """R2 (a wrong digest: the second manifest's, and a report's pin) and R4 (a report from no landed manifest)."""
        fx2 = manifest.load(self.paths["FX-2"])
        moved = {k: v for k, v in json.loads(json.dumps(fx2, default=str)).items() if k != "_path"}
        moved["records"]["lane"][0]["last"] = "SAFE"      # typed after the landing: the digest moves
        self.paths["FX-2m"] = self.root / "fx-2m.toml"
        self.paths["FX-2m"].write_text(toml(moved), encoding="utf-8")
        self.refuses("is not the one the code lane's README carries on main", "FX-1", "FX-2m")
        door = self.root / "hand/exchange/session/DOOR-FX2-a-5011.md"
        kept = door.read_text()
        door.write_text(kept.replace("None.", "None at all."))
        self.refuses("exchange/session/DOOR-FX2-a-5011.md in the hand's checkout is not the pinned bytes", "FX-1", "FX-2")
        door.write_text(kept)
        fx3 = {**moved, "unit": {**moved["unit"], "id": "FX-3"}}
        self.paths["FX-3"] = self.root / "fx-3.toml"
        self.paths["FX-3"].write_text(toml(fx3), encoding="utf-8")
        self.refuses("the code lane is not on main once under evidence/makers/fx-3-<date>/ (0 found)", "FX-1", "FX-3")
        rd = self.clone / "evidence/makers/fx-2-2026-10-14/README.md"
        rd.write_text(re.sub(r"\*\*The unit's manifest\.\*\*", "**The manifest.**", rd.read_text()))
        self.push("a later landing edits FX-2's README")
        self.refuses("evidence/makers/fx-2-2026-10-14/README.md on main carries no manifest digest", "FX-1", "FX-2")

    def test_a_joint_part_over_its_limit_or_a_limit_above_the_constant_or_the_cap_refuses(self):
        """R3 (over the limit, one file and several, the plan's own estimate set aside) and R8 (--limit above the
        constant, at 0, and the constant above a lowered cap; several --manifest or a --limit without --joint)."""
        with mock.patch.object(carry, "joint_bytes", lambda part, on: 0):
            self.refuses("this joint part's diff is", "FX-2", extra=["--limit", "1000"])
            out = self.refuses("over its 1,000-byte limit: a joint part over the limit refuses, whatever its file count",
                               "FX-1", "FX-2", extra=["--limit", "1000"])
            self.assertIn("  FX-1: 5 owed records-lane reports of 5; 5 ride this part", out)
        self.assertEqual(git(self.clone, "status", "--porcelain"), "", "nothing written in <clone>")
        out = self.refuses("the joint part is empty: no named unit owes a report the joint form may carry; a report over the "
                           "limit alone is left, with its part of the lane, to records --part", "FX-1", extra=["--limit", "1000"])
        self.assertIn("  FX-1: 5 owed records-lane reports of 5; 0 ride this part; 0 left for a later joint part; 5 left to the "
                      "one-manifest form, as a report in their part of the lane is over the limit alone", out)
        self.refuses("several --manifest, or a --limit, are read only by records --joint", "FX-1", "FX-2", cmd=("records",))
        self.refuses("several --manifest, or a --limit, are read only by records --joint", "FX-1", cmd=("records",),
                     extra=["--limit", "1000"])
        for bad in (str(carry.JOINT_LIMIT + 1), "0"):
            self.refuses(f"--limit {bad} is not a whole number of bytes from 1 to the joint limit, 576,097", "FX-1", extra=["--limit", bad])
        put(self.clone, "tools/door.py", 'MAX_DIFF_BYTES = 500_000\nMANIFEST_PREFIXES = ("evidence/captures/",)\n')
        self.push("the door's cap lowered")
        self.refuses("--limit 576097 is not a whole number of bytes from 1 to the joint limit, 576,097, and the CI door's "
                     "500,000-byte cap", "FX-1")
        self.passes("FX-1", extra=["--limit", "500000"])

    def test_a_report_carried_twice_or_an_empty_part_refuses_and_a_landed_report_is_not_owed(self):
        """R5 (a unit named twice; two units' reports of the same bytes; a report on main at its destination, at its
        pin's bytes not owed, at other bytes refused; its carried bytes standing elsewhere under evidence/) and R6 (an
        empty part)."""
        self.refuses("FX-1 is named twice: its reports would be carried twice", "FX-1", "FX-2", "FX-1")
        h = self.root / "hand" / "exchange/session"                 # FX-3 lands a lane row byte-equal to one of FX-1's
        for a, b in (("DOOR-FX2-banner-5013.md", "DOOR-FX3-banner-5023.md"), ("M-FX2-5012-round2-report.md", "M-FX3-5022-round2-report.md"),
                     ("INV-FX1-5000.md", "INV-FX3-5000.md")):
            put(h, b, (h / a).read_text())
        fx3 = json.loads(json.dumps(self.fx2))
        fx3["unit"]["id"], pin = "FX-3", lambda n: {"path": "exchange/session/" + n, "sha256": landing.sha256((h / n).read_bytes())}
        fx3["records"].update(door_tag="FX3", globs=["exchange/session/*FX3*"], final_maker=pin("M-FX3-5022-round2-report.md"),
                              lane=[pin("INV-FX3-5000.md")], signing_door={"path": "exchange/session/DOOR-FX3-banner-5023.md"})
        self.land(fx3)
        self.refuses("INV-FX3-5000.md's carried bytes would ride this part twice, at evidence/makers/fx-1-2026-10-14/"
                     "INV-FX1-5000.md and evidence/makers/fx-3-2026-10-14/INV-FX3-5000.md: a report is never carried twice",
                     "FX-1", "FX-3")
        c, lane = self.lane("FX-2")
        rp = lane["records"][0]
        put(self.clone, "evidence/makers/elsewhere/copy.md", carry.carried_bytes(rp))
        self.push("the bytes land under another name")
        self.refuses("DOOR-FX2-a-5011.md's carried bytes already stand on main at evidence/makers/elsewhere/copy.md: a "
                     "report is never carried twice", "FX-1", "FX-2")
        git(self.clone, "rm", "-q", "evidence/makers/elsewhere/copy.md")
        put(self.clone, carry.dest(c, rp), carry.carried_bytes(rp) + "moved\n")
        self.push("FX-2's report lands at other bytes")
        self.refuses(f"{carry.dest(c, rp)} is on main at other bytes than its pin's", "FX-1", "FX-2")
        put(self.clone, carry.dest(c, rp), carry.carried_bytes(rp))
        self.push("FX-2's report lands at its pin")
        out = self.passes("FX-2", "FX-1")
        self.assertIn("  FX-2: 0 owed records-lane reports of 1; 0 ride this part; 0 left for a later joint part", out)
        self.assertNotIn("fx-2-2026-10-14", git(self.clone, "status", "--porcelain"))
        git(self.clone, "reset", "-q", "--hard")
        git(self.clone, "clean", "-fdq")
        self.refuses("the joint part is empty: no named unit owes a report the joint form may carry", "FX-2")

    def test_another_pr_open_or_a_dirty_or_off_main_clone_refuses_the_joint_part(self):
        """R7: one part at a time on a clean main, as `records`."""
        self.patches = [self.patches[0], mock.patch.object(checks, "open_prs", lambda d: 1)]
        self.refuses("a PR is open", "FX-1", "FX-2")
        self.patches = self.real_origin()
        put(self.clone, "stray.txt", "x\n")
        self.refuses("tree dirty", "FX-1", "FX-2")
        (self.clone / "stray.txt").unlink()
        git(self.clone, "checkout", "-q", "-b", "elsewhere")
        self.refuses("not on main", "FX-1", "FX-2")

    def test_the_joint_form_then_the_one_manifest_form_never_carry_a_report_twice_or_strand_one(self):
        """R9, one order: a joint part ends inside the one-manifest form's part 1, which then refuses that part as
        on main and part 2 as out of order; the joint form carries the rest, and every report stands on main once."""
        c, lane = self.lane("FX-1")
        self.assertGreater(len(lane["parts"][0]), 1, "the fixture's part 1 holds more than one report")
        u = {"c": c, "lane": lane, "landed": f"{len(lane['parts'])} pull requests"}
        one = carry.joint_bytes([(u, lane["records"][0])], set(self.on_main()))
        self.assertIn("  FX-1: 5 owed records-lane reports of 5; 1 rides this part", self.passes("FX-1", extra=["--limit", str(one)]))
        self.push("records: a joint part")
        self.assertIn("REFUSE: records part 1 is already on main", self.joint("FX-1", cmd=("records", "--part", "1"))[1])
        self.assertIn("REFUSE: records part 1 has not landed; parts land in order", self.joint("FX-1", cmd=("records", "--part", "2"))[1])
        self.assertIn("  FX-1: 4 owed records-lane reports of 5; 4 ride this part", self.passes("FX-1"))
        self.push("records: the second joint part")
        self.assert_once("FX-1")
        for k in range(1, len(lane["parts"]) + 1):
            self.assertIn(f"REFUSE: records part {k} is already on main", self.joint("FX-1", cmd=("records", "--part", str(k)))[1])

    def test_the_one_manifest_form_then_the_joint_form_never_carry_a_report_twice(self):
        """R9, the other order: part 1 by the one-manifest form; the joint form owes and carries only the rest."""
        c, lane = self.lane("FX-1")
        self.assertIn("READY — records part 1 of", self.joint("FX-1", cmd=("records", "--part", "1"))[1])
        self.push("records: FX-1's part 1")
        n = len(lane["records"]) - len(lane["parts"][0])
        self.assertIn(f"  FX-1: {n} owed records-lane reports of 5; {n} ride this part", self.passes("FX-1", "FX-2"))
        self.push("records: a joint part")
        self.assert_once("FX-1", "FX-2")
        self.assertIn("REFUSE: records part 2 is already on main", self.joint("FX-1", cmd=("records", "--part", "2"))[1])

    # ---- a joint part's gate, and the stamps a records call leaves -------------------------------------------------
    def gate_cmd(self, *ids, cmd, runs=SUCCESS):
        """A gate verb through the driver (`cmd`), the hold's two host reads answered, the stubs and a clock that
        advances a minute per poll; `self.patches` as `joint` enters them."""
        clock = itertools.count(0, 61)
        with contextlib.ExitStack() as stack:
            for p in (LandingEngine.host(self, "/bin/zsh\n"), mock.patch.dict(os.environ, LandingEngine.stubs(self, runs)),
                      mock.patch.object(gate, "time", types.SimpleNamespace(monotonic=lambda: next(clock),
                                                                            sleep=lambda s: None))):
                stack.enter_context(p)
            return self.joint(*ids, cmd=cmd)

    def test_a_joint_part_is_stamped_and_gated_as_a_code_run_is_and_its_stamp_binds_its_manifests_in_order(self):
        """W2, and W3 for a joint part: main holds the real land.sh and a stand-in oracle, the stand-in origin; `records
        --joint` FX-1 FX-2 stamps a joint part of FX-1, FX-2 with both manifests' digests and tips in that order; `gate
        --joint` with the manifests in another order, one fewer, one more, or one changed refuses before land.sh; with
        the same manifests in the same order it binds the rest, runs every step after the binding, and land.sh commits
        the stamped tree with the joint message."""
        from tools.landing import delegate
        put(self.clone, "scripts/land.sh", (REPO / "scripts/land.sh").read_text(encoding="utf-8"))
        os.chmod(self.clone / "scripts/land.sh", 0o755)
        put(self.clone, "evals/run_evals.py", STANDIN_ORACLE)
        put(self.clone, "evals/statespec_shards.py", "print('the stand-in statespec ran')\n")
        self.push("main takes the real land.sh and a stand-in oracle")
        git(self.clone, "config", f"url.{self.root / 'remote.git'}.insteadOf", GH)
        self.patches = [LandingEngine.standin(self)]
        out = self.passes("FX-1", "FX-2")
        self.assertIn("Its gate: gate --joint, with the same --manifest options in the same order", out)
        o = self.root / "out/records-joint"
        st = json.loads((o / "RUN-STAMP.json").read_text())
        self.assertEqual((st["kind"], st["units"], st["part"]), ("joint", ["FX-1", "FX-2"], None))
        self.assertEqual(st["manifests"], [cli.manifest_digest(manifest.load(self.paths[u])) for u in ("FX-1", "FX-2")])
        self.assertEqual(st["tips"], [manifest.load(self.paths[u])["unit"]["tip"] for u in ("FX-1", "FX-2")])
        self.assertEqual((st["date"], st["base"]), (TODAY, git(self.clone, "rev-parse", "HEAD")))
        self.assertEqual(st["message"], landing.sha256((o / "land-msg.txt").read_text()))
        self.assertEqual(st["tree"], landing.landing_tree(self.clone))
        fx3 = json.loads(json.dumps(self.fx2))
        fx3["unit"]["id"] = "FX-3"
        changed = json.loads(json.dumps(self.fx2))
        changed["unit"]["title"] += " again"
        for key, m in (("FX-3", fx3), ("FX-2c", changed)):
            self.paths[key] = self.root / f"{key.lower()}.toml"
            self.paths[key].write_text(toml(m), encoding="utf-8")
        for row, ids, want in (("another order", ("FX-2", "FX-1"), "is of a joint part of FX-1, FX-2, and this gate is of "
                                "a joint part of FX-2, FX-1"),
                               ("one fewer", ("FX-1",), "and this gate is of a joint part of FX-1"),
                               ("one more", ("FX-1", "FX-2", "FX-3"), "and this gate is of a joint part of FX-1, FX-2, FX-3"),
                               ("one changed", ("FX-1", "FX-2c"), "a manifest changed since records staged the part")):
            with self.subTest(row):
                rc, out = self.gate_cmd(*ids, cmd=("gate", "--joint"))
                lines = [ln for ln in out.split("\n") if ln.startswith("REFUSE: ")]
                self.assertEqual((rc, len(lines)), (1, 1), out[-600:])
                self.assertIn(want, lines[0])
                self.assertFalse((o / "land-capture-fx-1.txt").exists(), "land.sh never ran")
        rc, out = self.gate_cmd("FX-1", "FX-2", cmd=("gate", "--joint"))
        self.assertEqual(rc, 0, out[-1500:])
        cap = (o / "land-capture-fx-1.txt").read_text()
        self.assertEqual(cap.split("\n").count(delegate.LINE), 1, cap[-1500:])
        self.assertIn("== RESULT: GREEN ✅ ==", cap)
        self.assertIn("RULING 13 — suite: GREEN", out)
        self.assertIn("signer: exchange/session/DOOR-FX1-banner-5003.md, exchange/session/DOOR-FX2-banner-5013.md;", out)
        self.assertEqual(git(self.clone, "rev-parse", "HEAD^{tree}"), st["tree"], "land.sh committed the stamped tree")
        self.assertEqual(git(self.clone, "log", "-1", "--format=%B"), (o / "land-msg.txt").read_text().strip())

    def test_a_records_call_that_refuses_leaves_no_stamp_and_an_earlier_calls_stamp_is_not_admitted(self):
        """W4: a `records` call refused in its second pass, after the first wrote its texts, leaves no stamp; a call
        refused for a dirty tree after a successful one removes that one's stamp; and a stamp of part 1 kept from a
        successful call refuses at the gate after the clone is reset and a joint part staged (the tree), and after part 1
        merged and part 2 is staged (main)."""
        o, clean = self.root / "out/records-1", lambda: (git(self.clone, "reset", "-q", "--hard"), git(self.clone, "clean", "-qfd"))
        part = ("records", "--part", "1")
        real, calls = cli.basis_reads, []

        def second_refuses(c, w, msg_path, records=False):
            calls.append(w)
            if len(calls) == 2:
                landing.refuse("the second basis reading refuses")
            return real(c, w, msg_path, records=records)
        with mock.patch.object(cli, "basis_reads", second_refuses):
            self.refuses("the second basis reading refuses", "FX-1", cmd=part)
        self.assertTrue((o / "land-msg.txt").is_file(), "the first pass wrote its texts")
        self.assertFalse((o / "RUN-STAMP.json").exists(), "a call refused after its first pass leaves no stamp")
        clean()
        self.passes("FX-1", cmd=part)
        self.assertTrue((o / "RUN-STAMP.json").is_file())
        self.refuses("tree dirty", "FX-1", cmd=part)
        self.assertFalse((o / "RUN-STAMP.json").exists(), "a refused call leaves no stamp of an earlier call")
        clean()
        self.passes("FX-1", cmd=part)
        kept = (o / "RUN-STAMP.json").read_text()
        clean()
        self.passes("FX-1", "FX-2")
        rc, out = self.gate_cmd("FX-1", cmd=("gate", "--part", "1"))
        self.assertIn("REFUSE: the staged tree changed since the run", out)
        clean()
        self.passes("FX-1", cmd=part)
        kept = (o / "RUN-STAMP.json").read_text()
        self.push("records: FX-1's part 1")
        self.passes("FX-1", cmd=("records", "--part", "2"))
        self.assertEqual((o / "RUN-STAMP.json").read_text(), kept, "part 2's call wrote no stamp of part 1")
        rc, out = self.gate_cmd("FX-1", cmd=("gate", "--part", "1"))
        self.assertIn("REFUSE: main moved since the run", out)


if __name__ == "__main__":
    unittest.main()
