#!/usr/bin/env python3
"""test_session_tool.py — the door on `tools/session.py`.

It lives HERE, under `packages/spine/tests/`, because that is the only place the
oracle looks: `evals/statespec_shards.py` runs
`python3 -m unittest discover -s packages/spine/tests -t .`, and a suite at
`tools/test_session.py` would be collected by neither the local gate nor CI. A
test nobody runs is a test that rots, and the first hand to change the tool would
not be told when it broke. Discovery picks this file up on its own — that is how
`test_crucible_boot.py` grew from 26 cases to 38 without an edit to any sealed
file, and nothing in `evals/statespec_shards.py` was touched to add this one.

**The discovery spelling, checked rather than assumed.** That runner sets
`GLOB = "test*.py"` (its line 140) and its own comment says, verbatim:
*"`test*.py`, NOT `test_*.py`. That is `unittest discover`'s OWN default pattern,
and the one-character gap `test_suite_integrity.py` was written about: a
`testfoo.py` is RUN by discovery and MISSED by the narrower spelling."*
`test_session_tool.py` matches both spellings, so it is collected either way.

WHAT RUNNING INSIDE THE SHARDS FORBIDS, and how each is honoured here:

  * **No database, no container, no `SPINE_TEST_WORKER`.** Nothing here imports
    `db_util`, `psycopg` or `corpus_harness`, and nothing starts a container.
    Grep this file for `db_util` and you will find only this sentence.
  * **No network, and no `gh`.** The tool asks git before it asks `gh` — a repo
    with no remote can have no pull request, which git alone settles — so no
    test here reaches `gh auth status` or `gh pr list`. The one case that
    exercises the `gh`-missing branch hides `gh` from `shutil.which` first.
  * **No dependence on the working directory, and none on a clean tree.** Every
    path is computed from `__file__`; every git case builds its own throwaway
    repository under `tempfile.mkdtemp()` and removes it. The cases that would
    need the campaign's own repository or its state file SKIP, loudly, with the
    reason printed — they are a maker's conveniences, not the suite.

Needs `git` on PATH. Where it is missing the git cases skip with that reason
stated rather than passing quietly.

    python3 -m unittest discover -s packages/spine/tests -t . -k session_tool
    python3 packages/spine/tests/test_session_tool.py     # verbose, standalone
"""
import contextlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

# <repo>/packages/spine/tests/this_file  ->  <repo>
_HERE = os.path.dirname(os.path.abspath(__file__))
_REPO = os.path.dirname(os.path.dirname(os.path.dirname(_HERE)))
_TOOLS = os.path.join(_REPO, "tools")
if _TOOLS not in sys.path:
    sys.path.insert(0, _TOOLS)
# Pre-landing, the tool is staged beside this file in the campaign build
# directory; after the landing it is at <repo>/tools/session.py. Try both, and
# say which one was imported when run standalone.
if not os.path.isfile(os.path.join(_TOOLS, "session.py")) and _HERE not in sys.path:
    sys.path.insert(0, _HERE)
import session  # noqa: E402

HAVE_GIT = shutil.which("git") is not None
HAVE_TOMLLIB = sys.version_info >= (3, 11)

# The real state file, wherever it is: landed at <repo>/session/STATE.toml, or
# staged beside this file before the landing. Absent on a fresh clone, and that
# is not a failure — the cases that need it skip and say so.
REAL_STATE = None
for _cand in (os.path.join(_REPO, "session", "STATE.toml"),
              os.path.join(_HERE, "STATE.toml")):
    if os.path.isfile(_cand):
        REAL_STATE = _cand
        break

# NO MAKER'S-CONVENIENCE PATH LIVES HERE ANY MORE. Two cases used to reach for
# the maker's own clone and skip everywhere else — which is to say, in CI they
# ran as silence. #125 cured one of the two and left the other, and the survivor
# only surfaced when CI, where that clone does not exist, refused the whole suite
# for a single SKIP. A cure's blast radius is the section, not the hunk. Both
# cases now use `_REPO`, the repository this file lives in, which was the thing
# under test all along. The reason no such path may return to session.py itself
# is recorded there: as a FALLBACK it let `resolve_repo` silently measure a
# repository nobody had named, and reach real GitHub about it.


class Args(object):
    """The argparse namespace the subcommands read, without argparse. Lets a case
    call cmd_pause/cmd_status/cmd_verify directly on a World it has arranged."""

    def __init__(self, **kw):
        self.json = False
        self.selftest = False
        self.harness = "aider"
        self.note = ""
        self.in_flight = ""
        self.kind = None
        self.no_open_pr = False
        self.__dict__.update(kw)


def read(path):
    """Read a whole file and CLOSE it. A bare open().read() leaks the handle and
    the gate's log fills with ResourceWarnings — noise in a 968-test run."""
    with open(path, encoding="utf-8") as fh:
        return fh.read()


def write(path, text, mode="w"):
    with open(path, mode, encoding="utf-8") as fh:
        fh.write(text)


@contextlib.contextmanager
def quiet():
    """Swallow a subcommand's stdout. This suite runs inside a 968-test sharded
    gate; a test that prints its subject's whole output makes the gate's log
    unreadable. Returns the buffer so a case can still assert on it."""
    buf, old = io.StringIO(), sys.stdout
    sys.stdout = buf
    try:
        yield buf
    finally:
        sys.stdout = old


def git(repo, *args):
    return subprocess.run(["git", "-c", "user.email=t@example.edu", "-c", "user.name=t"] + list(args),
                          cwd=repo, stdout=subprocess.PIPE, stderr=subprocess.PIPE)


_TEMPLATE = []


def template_repo():
    """ONE throwaway repository, built once and COPIED for every case that needs
    one. `git init` + `add` + `commit` is three subprocesses, and this suite would
    otherwise spend most of its wall clock spawning git to rebuild the same tiny
    repository forty times over. It carries a.txt and a committed
    session/STATE.toml so the copy starts CLEAN — a case that wants a different
    state file writes one."""
    if not _TEMPLATE:
        root = tempfile.mkdtemp(prefix="session-template-")
        repo = os.path.join(root, "r")
        os.makedirs(os.path.join(repo, "session"))
        write(os.path.join(repo, "a.txt"), "one\n")
        write(os.path.join(repo, "session", "STATE.toml"), STATE_DECLARING_A_LANDING)
        git(repo, "init", "-q", "-b", "main")
        # BEFORE THE COMMIT, because the commit is what schedules it (T-1): it
        # starts `git maintenance run --auto --detach`, whose daemon creates and
        # drops .git/objects/maintenance.lock AFTER the commit has returned — and
        # make_repo's copytree walked straight into it. gc.auto=0 is the same
        # switch for a git that runs `gc --auto` instead. Copies inherit both.
        git(repo, "config", "maintenance.auto", "false")
        git(repo, "config", "gc.auto", "0")
        git(repo, "add", "-A")
        git(repo, "commit", "-qm", "one")
        _TEMPLATE.append((root, repo))
    return _TEMPLATE[0][1]


def tearDownModule():
    for root, _ in _TEMPLATE:
        shutil.rmtree(root, ignore_errors=True)


def make_repo(tmp, name="r"):
    repo = os.path.join(tmp, name)
    shutil.copytree(template_repo(), repo)
    return repo


def unwrap(text):
    """Collapse a wrapped block to one line before matching. `_wrap` splits on
    whitespace, so any phrase asserted against this tool's output can land across
    two lines; a line-by-line match misses every span that wrapped."""
    return " ".join(text.split())


# ─────────────────────────────────────────────────────────────────────────────
# THE TOML READER
# ─────────────────────────────────────────────────────────────────────────────

SAMPLE = '''# a comment
schema = 1

[campaign]
name = "Libration"
repo = "/tmp/x"
pinned_commit = "b677677"    # trailing comment
ratio = 1.5
flag = true
off = false
neg = -3
big = 1_000
lit = 'no \\escapes here'
multi = """
first
second"""
empty = ""
esc = "a\\tb\\nc\\"d\\\\e\\u00e9"

[authority]
rule = "the accountable hand"

[in_flight]
status = "none"
description = ""
pr = 0
branch = ""

[[docket]]
id = "0"
title = "THE STAMP"
status = "waiting-on-founder"
waits_on = "his word"
pointers = ["a.md", "b.md"]

[[docket]]
id = "1"
title = "F-010"
status = "ready"
pointers = []

[resources]
next_worker_id = 266
spent = [ "257", "259",
          "260" ]

[[founder_open]]
id = "stamp-word"
what = "the word"

[claims]
at = "c1e30c2"

[claims.counts]
"tracked files" = 692
"fix_plan.md lines" = 18956
'''


class TestToml(unittest.TestCase):
    def test_reads_the_documented_shape(self):
        d = session.parse_toml(SAMPLE)
        self.assertEqual(d["schema"], 1)
        self.assertEqual(d["campaign"]["pinned_commit"], "b677677")
        self.assertEqual(d["campaign"]["ratio"], 1.5)
        self.assertIs(d["campaign"]["flag"], True)
        self.assertIs(d["campaign"]["off"], False)
        self.assertEqual(d["campaign"]["neg"], -3)
        self.assertEqual(d["campaign"]["big"], 1000)
        self.assertEqual(d["campaign"]["lit"], "no \\escapes here")
        self.assertEqual(d["campaign"]["multi"], "first\nsecond")
        self.assertEqual(d["campaign"]["empty"], "")
        self.assertEqual(d["campaign"]["esc"], 'a\tb\nc"d\\eé')
        self.assertEqual([x["id"] for x in d["docket"]], ["0", "1"])
        self.assertEqual(d["docket"][0]["pointers"], ["a.md", "b.md"])
        self.assertEqual(d["docket"][1]["pointers"], [])
        self.assertEqual(d["resources"]["spent"], ["257", "259", "260"])
        self.assertEqual(d["claims"]["counts"]["tracked files"], 692)
        self.assertEqual(d["in_flight"]["pr"], 0)

    @unittest.skipUnless(HAVE_TOMLLIB, "tomllib arrives in Python 3.11")
    def test_agrees_with_tomllib_on_the_sample(self):
        import tomllib
        self.assertEqual(session.parse_toml(SAMPLE), tomllib.loads(SAMPLE))

    @unittest.skipUnless(REAL_STATE, "the real STATE.toml was not found")
    def test_reads_the_real_state_file(self):
        d = session.parse_toml(read(REAL_STATE))
        self.assertEqual(d.get("schema"), 1)
        self.assertIn("campaign", d)
        self.assertIsInstance(d.get("docket"), list)

    @unittest.skipUnless(REAL_STATE and HAVE_TOMLLIB,
                         "needs the real STATE.toml and tomllib (3.11+)")
    def test_both_readers_agree_on_the_real_state_file(self):
        """THE ONE THAT MATTERS. Below 3.11 only one reader exists, so a
        divergence there would be silent and version-dependent."""
        import tomllib
        text = read(REAL_STATE)
        self.assertEqual(session.parse_toml(text), tomllib.loads(text),
                         "the two readers disagree on %s — this file reads differently on "
                         "Python 3.9 than on 3.11" % REAL_STATE)

    @unittest.skipUnless(REAL_STATE, "the real STATE.toml was not found")
    def test_read_toml_reports_no_disagreement_on_the_real_file(self):
        data, notes = session.read_toml(REAL_STATE)
        self.assertFalse([n for n in notes if "DISAGREEMENT" in n], notes)
        self.assertEqual(data.get("schema"), 1)

    def test_refuses_what_it_cannot_read_rather_than_guessing(self):
        for bad, why in (
                ('a.b = 1\n', "dotted keys"),
                ('[t]\nk = {x = 1}\n', "inline tables"),
                ('[t]\nk = 2026-09-05\n', "bare dates"),
                ('[t]\nk = "unterminated\n', "unterminated string"),
                ('[t]\nk = [1, 2\n', "unterminated array"),
                ('[t]\nk = 1 junk\n', "trailing junk"),
                ('[t]\nk\n', "missing ="),
                ('[t]\nk = 1\nk = 2\n', "duplicate key"),
                ('[t]\nk = 1\n[t]\nj = 2\n', "duplicate table"),
                ('[t\nk = 1\n', "unclosed header"),
        ):
            with self.assertRaises(session.TomlError, msg="should have refused: %s" % why):
                session.parse_toml(bad)

    def test_there_is_no_toml_writer(self):
        """A round-trip writer would drop the state file's comments, and that
        file is mostly comments. Only the one narrow rewrite exists."""
        self.assertFalse(hasattr(session, "dump_toml"))
        self.assertFalse(hasattr(session, "write_toml"))
        self.assertFalse(hasattr(session, "write_claims"))


# ─────────────────────────────────────────────────────────────────────────────
# THE TARGETED REWRITES — they must not eat a comment
# ─────────────────────────────────────────────────────────────────────────────

class TestTargetedWrites(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.p = os.path.join(self.tmp, "STATE.toml")
        write(self.p, SAMPLE)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_set_in_flight_rewrites_four_values_and_nothing_else(self):
        before = read(self.p)
        ok, msg = session.set_in_flight(self.p, "landing", 'a "quoted" arc', pr=99, branch="wip")
        self.assertTrue(ok, msg)
        after = read(self.p)
        d = session.parse_toml(after)
        self.assertEqual(d["in_flight"]["status"], "landing")
        self.assertEqual(d["in_flight"]["description"], 'a "quoted" arc')
        self.assertEqual(d["in_flight"]["pr"], 99)
        self.assertEqual(d["in_flight"]["branch"], "wip")
        # every comment survives, and no other table moved
        self.assertEqual(before.count("#"), after.count("#"))
        self.assertEqual(session.parse_toml(before)["docket"], d["docket"])
        self.assertEqual(session.parse_toml(before)["campaign"], d["campaign"])

    def test_set_keys_keeps_a_trailing_comment_on_the_line(self):
        session.set_keys(self.p, "campaign", {"pinned_commit": '"deadbee"'})
        line = [l for l in read(self.p).split("\n") if l.startswith("pinned_commit")][0]
        self.assertIn("deadbee", line)
        self.assertIn("# trailing comment", line)

    def test_set_keys_inserts_a_missing_key_into_the_right_table(self):
        session.set_keys(self.p, "authority", {"ruling": '"ruling 5 of 2026-09-05"'})
        d = session.parse_toml(read(self.p))
        self.assertEqual(d["authority"]["ruling"], "ruling 5 of 2026-09-05")
        self.assertEqual(d["authority"]["rule"], "the accountable hand")

    def test_set_keys_refuses_to_invent_a_table(self):
        ok, msg = session.set_keys(self.p, "nope", {"x": "1"})
        self.assertFalse(ok)
        self.assertIn("will not invent one", msg)

# ─────────────────────────────────────────────────────────────────────────────
# THE WALLS
# ─────────────────────────────────────────────────────────────────────────────

class TestWalls(unittest.TestCase):
    def test_guard_refuses_every_wall_relative_and_absolute(self):
        for p in ("sheets/A45.md", "/repo/sheets/A45.md", "exchange/founder-lane/x.md",
                  "/r/exchange/founder-lane/x.md", "crucible/ANSWERS_1.md",
                  "a/b/THE_DOSSIER.md", ".env", "/r/.env", "web/.env.local"):
            with self.assertRaises(RuntimeError, msg="should have refused %s" % p):
                session.guard_path(p)

    def test_guard_lets_the_readable_canon_through(self):
        for p in ("3_Engineering.md", "/r/1_Vision.md", "fix_plan.md", "crucible/boot.sh",
                  "exchange/THE_HANDOFF.md"):
            self.assertEqual(session.guard_path(p), p)

    def test_the_sealed_list_is_the_real_one(self):
        self.assertEqual(len(session.SEALED), 12)
        for phantom in ("crucible/check_pins.py", "packages/spine/prompts.py"):
            self.assertNotIn(phantom, session.SEALED)
            self.assertIn(phantom, session.PHANTOMS)
        # the two real files the phantoms displaced ARE named
        self.assertIn("evals/check_pins.py", session.SEALED)
        self.assertIn("packages/spine/understand/prompts.py", session.SEALED)


# ─────────────────────────────────────────────────────────────────────────────
# THE RECONCILIATION — the line a resuming agent must not miss
# ─────────────────────────────────────────────────────────────────────────────

class FakeWorld(object):
    """Only what in_flight() reads."""
    def __init__(self, declared, rows, prs, branch="main", why=None, hlog=None,
                 repo="/fake/repo"):
        self.repo = repo
        self.state_path = os.path.join(repo, "session", "STATE.toml")
        self.state = {"data": {"in_flight": {"status": declared}} if declared is not None else {},
                      "notes": [], "error": None, "unparseable": False,
                      "path": self.state_path}
        self.porcelain = (rows, None)
        self.gh = {"ok": prs is not None, "prs": prs, "authed": True, "why": why}
        self.branch = branch
        self.handoff_log = hlog or {"exists": True, "dirty": False, "added": 0,
                                    "deleted": 0, "entries": None}


class TestInFlight(unittest.TestCase):
    def test_agree_when_clean_and_declared_none(self):
        f = session.in_flight(FakeWorld("none", [], []))
        self.assertEqual(f["verdict"], "AGREE")
        self.assertIs(f["agree"], True)

    def test_disagree_when_declared_none_but_the_tree_is_dirty(self):
        f = session.in_flight(FakeWorld("none", [" M packages/spine/walk.py"], []))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertIn("BELIEVE THE WORLD", f["note"])

    def test_disagree_when_declared_none_but_a_pr_is_open(self):
        f = session.in_flight(FakeWorld("none", [], [{"number": 119}]))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertIn("#119", f["note"])

    def test_disagree_when_declared_landing_but_the_world_is_clean(self):
        f = session.in_flight(FakeWorld("landing", [], []))
        self.assertEqual(f["verdict"], "DISAGREE")

    def test_a_detached_head_is_a_signal(self):
        f = session.in_flight(FakeWorld("none", [], [], branch="DETACHED HEAD"))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertTrue(any("not on main" in s for s in f["signals"]))

    def test_an_unknown_pr_count_is_not_an_agreement(self):
        f = session.in_flight(FakeWorld("none", [], None, why="gh is not installed"))
        self.assertEqual(f["verdict"], "INCOMPLETE")
        self.assertIsNone(f["agree"])
        self.assertIn("NOT an", f["note"])

    def test_no_declaration_reconciles_against_nothing(self):
        f = session.in_flight(FakeWorld(None, [], []))
        self.assertEqual(f["verdict"], "NO DECLARATION")
        self.assertIsNone(f["agree"])

    def test_an_uncommitted_pause_entry_is_declared_not_drift(self):
        """A pause is deliberately cheap: it writes the log and does not spend a
        ten-minute gate. That leaves one path dirty and it must not read as a
        half-made landing."""
        hlog = {"exists": True, "dirty": True, "added": 12, "deleted": 0, "entries": 1}
        f = session.in_flight(FakeWorld("none", [" M " + session.HANDOFF_LOG], [], hlog=hlog))
        self.assertEqual(f["verdict"], "AGREE")
        self.assertEqual(f["signals"], [])
        self.assertTrue(f["declared_benign"])
        self.assertIn("rides the next landing", f["declared_benign"][0])

    def test_a_deleted_line_in_the_append_only_log_is_a_finding(self):
        hlog = {"exists": True, "dirty": True, "added": 1, "deleted": 4, "entries": 0}
        f = session.in_flight(FakeWorld("none", [" M " + session.HANDOFF_LOG], [], hlog=hlog))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertTrue(any("append-only" in s for s in f["signals"]))

    def test_a_real_dirty_path_alongside_the_log_still_shows(self):
        hlog = {"exists": True, "dirty": True, "added": 9, "deleted": 0, "entries": 1}
        f = session.in_flight(FakeWorld("none", [" M " + session.HANDOFF_LOG, " M walk.py"],
                                        [], hlog=hlog))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertTrue(any("1 path" in s for s in f["signals"]))


# ─────────────────────────────────────────────────────────────────────────────
# A MISSING TOOL IS NEVER A CLEAN ANSWER
# ─────────────────────────────────────────────────────────────────────────────

class TestDegradation(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_missing_gh_yields_unknown_never_zero(self):
        w = session.World(self.tmp, self.tmp, os.path.join(self.tmp, "none.toml"))
        old = shutil.which
        shutil.which = lambda name: None if name == "gh" else old(name)
        try:
            gh = w.gh
        finally:
            shutil.which = old
        self.assertIsNone(gh["prs"], "an absent gh must not produce a list")
        self.assertIn("UNKNOWN, not zero", gh["why"])
        self.assertNotEqual(gh["prs"], [])

    def test_a_missing_state_file_degrades_with_a_named_cure(self):
        w = session.World(self.tmp, self.tmp, os.path.join(self.tmp, "nothing.toml"))
        self.assertIsNone(w.state["data"])
        self.assertIn("no state file at", w.state["error"])

    def test_an_unparseable_state_file_is_an_error_not_a_traceback(self):
        p = os.path.join(self.tmp, "STATE.toml")
        write(p, "this = is not [ toml\n")
        w = session.World(self.tmp, self.tmp, p)
        self.assertIsNone(w.state["data"])
        self.assertIn("will not parse", w.state["error"])

    def test_a_missing_repository_is_reported_not_crashed(self):
        gone = os.path.join(self.tmp, "no-such-repo")
        w = session.World(gone, self.tmp, os.path.join(gone, "session", "STATE.toml"))
        self.assertFalse(w.repo_exists)
        self.assertEqual(w.head["short"], session.UNKNOWN)
        self.assertEqual(w.tree_clean, session.UNKNOWN)

    def test_a_missing_working_directory_yields_no_kill_rows(self):
        w = session.World(self.tmp, os.path.join(self.tmp, "gone"),
                          os.path.join(self.tmp, "s.toml"))
        rows, warns, info = session.captures(w)
        self.assertEqual(rows, [])
        self.assertIsNone(info)

    def test_the_worker_id_is_unknown_without_briefs_never_a_constant(self):
        """The prior art fell back to 266 and printed PASS having read no brief.
        A fallback constant printed as a fact is how two agents collide on one
        Postgres container."""
        w = session.World(self.tmp, self.tmp, os.path.join(self.tmp, "s.toml"))
        self.assertEqual(w.next_worker_id["value"], session.UNKNOWN)
        self.assertIn("cannot be re-derived", w.next_worker_id["how"])


@unittest.skipUnless(HAVE_GIT, "git is not installed — the git-facing cases cannot run")
class TestAgainstRealGit(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = make_repo(self.tmp)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def world(self):
        return session.World(self.repo, os.path.join(self.tmp, "work"),
                             os.path.join(self.repo, "session", "STATE.toml"))

    def test_clean_tree_on_main(self):
        w = self.world()
        self.assertEqual(w.branch, "main")
        self.assertIs(w.tree_clean, True)
        self.assertEqual(len(w.head["full"]), 40)

    def test_a_dirty_tree_shows_its_porcelain(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        w = self.world()
        rows, err = w.porcelain
        self.assertIsNone(err)
        self.assertTrue(any("b.txt" in r for r in rows))
        self.assertIs(w.tree_clean, False)

    def test_untracked_files_are_counted_one_by_one_not_collapsed(self):
        """`git status --porcelain` COLLAPSES a wholly-new directory into a
        single `?? session/` row. A program whose only job is honest measurement
        then reports `1 path` for four hundred new files — and the one path a
        pause is allowed to leave goes unrecognised, because the row says
        `session/` and not `session/HANDOFF_LOG.md`. Pausing twice in a row was
        impossible for exactly that reason. --untracked-files=all is not
        cosmetic."""
        d = os.path.join(self.repo, "brandnew")
        os.makedirs(d)
        write(os.path.join(d, "a.md"), "a\n")
        write(os.path.join(d, "b.md"), "b\n")
        rows, err = self.world().porcelain
        self.assertIsNone(err)
        self.assertEqual(sorted(session._porcelain_path(r) for r in rows),
                         ["brandnew/a.md", "brandnew/b.md"])
        desc, _ = session._tree_line(self.world())
        self.assertEqual(desc, "2 paths")

    def test_a_detached_head_says_so_and_names_the_cost(self):
        git(self.repo, "checkout", "-q", "--detach", "HEAD")
        w = self.world()
        self.assertIn("DETACHED HEAD", w.branch)
        self.assertIn("a landing cannot run from here", w.branch)

    def test_pause_refuses_a_clean_pause_over_a_dirty_tree(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        with quiet():
            rc = session.main(["pause", "--repo", self.repo, "--note", "n",
                               "--harness", "aider", "--json"])
        self.assertEqual(rc, 1)

    def test_pause_records_when_the_tree_is_clean(self):
        with quiet():
            rc = session.main(["pause", "--repo", self.repo, "--note", "done a thing",
                               "--harness", "aider", "--json"])
        self.assertEqual(rc, 0)
        log = os.path.join(self.repo, session.HANDOFF_LOG)
        self.assertTrue(os.path.isfile(log))
        body = read(log)
        self.assertIn("done a thing", body)
        self.assertIn("append-only", body)

    def test_pause_is_append_only(self):
        """BOTH EXIT CODES ARE ASSERTED, and that is the point. This case used to
        ignore them, so it passed while the SECOND pause was REFUSED: the first
        pause had left session/HANDOFF_LOG.md dirty, and `pause` counted its own
        uncommitted log as a dirty tree. Nothing was appended, the log was
        trivially a prefix of itself, and the case went green over a tool in
        which pausing twice in a row was impossible."""
        with quiet():
            rc1 = session.main(["pause", "--repo", self.repo, "--note", "first", "--json"])
        self.assertEqual(rc1, 0)
        first = read(os.path.join(self.repo, session.HANDOFF_LOG))
        with quiet():
            rc2 = session.main(["pause", "--repo", self.repo, "--note", "second", "--json"])
        self.assertEqual(rc2, 0, "a pause was refused over dirt its own predecessor made")
        second = read(os.path.join(self.repo, session.HANDOFF_LOG))
        self.assertTrue(second.startswith(first), "the log was rewritten, not appended to")
        self.assertIn("first", second)
        self.assertIn("second", second)
        self.assertEqual(len([l for l in second.split("\n") if l.startswith("## ")]), 2)

    def test_pause_over_a_dirty_tree_is_allowed_with_in_flight(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        with quiet():
            rc = session.main(["pause", "--repo", self.repo, "--in-flight",
                               "maker holds walk.py", "--kind", "arc", "--json"])
        self.assertEqual(rc, 0)
        self.assertIn("maker holds walk.py",
                      read(os.path.join(self.repo, session.HANDOFF_LOG)))

    def test_the_handoff_log_is_recognised_as_declared(self):
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note", "x", "--json"])
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "log")
        write(os.path.join(self.repo, session.HANDOFF_LOG),
              "\n## later · aider\n\n- more\n", mode="a")
        w = self.world()
        self.assertTrue(w.handoff_log["dirty"])
        self.assertEqual(w.handoff_log["deleted"], 0)
        self.assertGreaterEqual(w.handoff_log["entries"], 1)

    def test_the_template_is_built_with_git_maintenance_off(self):
        """T-1, CI shard 6 red twice on 2026-09-24 (runs 35977812352 and
        35986119552): `make_repo`'s copytree listed the template's
        `.git/objects/maintenance.lock` and found it gone. The template's own
        commit had started a DETACHED `git maintenance run --auto` that still
        held the lock after the commit returned. This proves the template
        carries the off-switch; it cannot see that the switch came BEFORE the
        commit, which is the half that matters — `template_repo` shows the
        order."""
        for key, want in (("maintenance.auto", "false"), ("gc.auto", "0")):
            got = git(template_repo(), "config", "--get", key)
            self.assertEqual(got.stdout.decode().strip(), want, key)


# ─────────────────────────────────────────────────────────────────────────────
# THE SELF-TEST, THE MIRROR, AND THE SMALL PIECES
# ─────────────────────────────────────────────────────────────────────────────

class TestNoCountIsAsserted(unittest.TestCase):
    """The design decision this whole tool turns on. A count asserted in a
    document goes red in the very commit that changes the number — that cost
    this campaign two pull requests on 2026-09-05. So: nothing claims a count,
    nothing is pinned, and every number is a measurement with its definition."""

    def test_the_claim_machinery_is_gone(self):
        for name in ("CLAIMS", "CLAIMS_AT", "CLAIMS_HEADER", "cmd_repin", "write_claims"):
            self.assertFalse(hasattr(session, name),
                             "%s survived; a claim table is the defect, not the cure" % name)

    def test_every_measured_row_carries_its_definition(self):
        """Define what you count or report no number: each row is exactly
        (label, value, the command that produced it) — three fields, never a
        fourth holding something to compare against."""
        w = session.World(_REPO, None,
                          os.path.join(_REPO, "session", "STATE.toml"))
        rows, err = session.counts_at(w)
        self.assertIsNone(err)
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(len(row), 3, row)
            label, value, how = row
            self.assertTrue(label and how, row)
            self.assertNotIn("claimed", how)

    @unittest.skipUnless(HAVE_GIT, "git is not installed")
    def test_verify_emits_no_count_row(self):
        tmp = tempfile.mkdtemp()
        try:
            repo = make_repo(tmp)
            w = session.World(repo, os.path.join(tmp, "work"),
                              os.path.join(repo, "session", "STATE.toml"))

            class A(object):
                json = True
                selftest = False
            with quiet() as buf:
                session.cmd_verify(w, A())
            payload = json.loads(buf.getvalue())
            kinds = set(r["kind"] for r in payload["rows"])
            self.assertNotIn("COUNT", kinds)
            self.assertTrue(
                kinds <= {"SEALED", "ABSENT", "PIN", "STATE", "MIRROR", "FILL", "KILL"}, kinds)
        finally:
            shutil.rmtree(tmp, ignore_errors=True)

    def test_an_unfilled_fill_marker_turns_the_row_red_and_names_it(self):
        """The 2026-09-05 defect this row exists for: a handoff-log entry was
        drafted with __SHA__ still in it, asserting a commit nobody had measured.
        The row must pass on a filled file, fail on an unfilled one, and say
        which marker it found -- a red that does not name the marker sends the
        reader back to grep for it."""
        tmp = tempfile.mkdtemp()
        try:
            repo = make_repo(tmp)
            watched = ("START_HERE.md", "session/HANDOFF_LOG.md", "session/STATE.toml")
            for rel in watched:
                with open(os.path.join(repo, rel), "w") as fh:
                    fh.write("filled in\n")
            w = session.World(repo, os.path.join(tmp, "work"),
                              os.path.join(repo, "session", "STATE.toml"))

            class A(object):
                json = True
                selftest = False

            def fill_rows():
                with quiet() as buf:
                    session.cmd_verify(w, A())
                return [r for r in json.loads(buf.getvalue())["rows"] if r["kind"] == "FILL"]

            clean = fill_rows()
            self.assertEqual(len(clean), len(watched), clean)
            self.assertTrue(all(r["ok"] for r in clean), clean)

            with open(os.path.join(repo, "session", "HANDOFF_LOG.md"), "w") as fh:
                fh.write("- **commit** `__SHA__` at the pause, on __BRANCH__.\n")
            dirty = fill_rows()
            bad = [r for r in dirty if not r["ok"]]
            self.assertEqual(len(bad), 1, dirty)
            self.assertIn("session/HANDOFF_LOG.md", bad[0]["detail"])
            self.assertIn("__SHA__", bad[0]["detail"])
            self.assertIn("__BRANCH__", bad[0]["detail"])

            # A missing watched file is a failure, not a silent pass.
            os.remove(os.path.join(repo, "START_HERE.md"))
            gone = [r for r in fill_rows() if not r["ok"] and "START_HERE.md" in r["detail"]]
            self.assertEqual(len(gone), 1, gone)
            self.assertIn("missing", gone[0]["detail"])
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


class TestPieces(unittest.TestCase):
    def test_the_mirror_check_is_wired_and_can_fail(self):
        """Founder ruling 4 of 2026-09-05 wants an instrument, not memory. While
        it is unwired the row must be RED — an unwired check that prints PASS is
        worse than no check. Once wired, it must pass a real pair AND turn red on
        a single changed byte, because a check that cannot fail is not a check."""
        if not session.MIRROR_CHECK_WIRED:
            ok, detail = session.harness_block_mirror("a", "a")
            self.assertFalse(ok)
            self.assertIn("NOT WIRED", detail)
            return
        head = "# THE DOOR\n\nMirrored pair.\n"
        tail = "\n## THE LAWS\n\n1. The vault is READABLE in full.\n"

        def doc(label, block, guard=None, end=session.END_LINE, head=head):
            guard = session.GUARD.format(label=label) if guard is None else guard
            return "%s\n## HARNESS BLOCK: %s ONLY\n%s\n%s\n%s\n%s" % (
                head, label, guard, block, end, tail)

        c = doc("CLAUDE CODE", "Claude Code does not read AGENTS.md.")
        a = doc("CODEX", "Codex does not read CLAUDE.md.")
        ok, detail = session.harness_block_mirror(c, a)
        self.assertTrue(ok, detail)
        # one byte of a body that has just passed
        bad_ok, bad_detail = session.harness_block_mirror(c, a.replace("READABLE", "readable"))
        self.assertFalse(bad_ok)
        self.assertIn("shared body differs", bad_detail)
        # and the marker structure itself
        for broken, needle in (
                (doc("CODEX", "x"), "same harness block label"),
                (doc("CLAUDE CODE", "x", end="## END OF HARNESS BLOCK"), "expected exactly one"),
                (doc("CLAUDE CODE", "x", guard="*ignore me*"), "must be exactly"),
                (doc("CLAUDE CODE", "x", head=head + "\nextra\n"), "different place")):
            k_ok, k_detail = session.harness_block_mirror(broken, a)
            self.assertFalse(k_ok, needle)
            self.assertIn(needle, k_detail)

    def test_the_folded_in_mirror_check_is_the_siblings_verbatim(self):
        """A check you paraphrase is a check you have changed: the folded-in block
        must match its source byte for byte.

        THIS CASE WAS DEAD ON EVERY MACHINE. It searched
        packages/spine/tests/harness/mirror_check.py and
        session/harness/mirror_check.py; the file ships at tools/mirror_check.py,
        beside session.py, and has never been at either of those. It skipped
        always, everywhere, and a skip reads as a pass in a green run. It now
        looks where the file actually is, and a missing sibling is a FAILURE
        rather than a skip -- the two files ship together, so its absence means
        the verbatim claim cannot be checked, and an unfalsifiable claim in this
        program is the defect it exists to cure."""
        sib = os.path.join(os.path.dirname(os.path.abspath(session.__file__)),
                           "mirror_check.py")
        self.assertTrue(os.path.isfile(sib),
                        "mirror_check.py must ship beside session.py (%s). The block folded "
                        "into session.py claims to be its verbatim copy and nothing can check "
                        "that claim while the source is absent." % sib)
        src = read(sib)
        block = src[src.index("START_RE = re.compile"):src.index("# ---")].rstrip()
        mine = read(session.__file__)
        self.assertIn(block, mine, "the folded-in mirror check has drifted from its source")

    def test_next_docket_is_the_first_item_that_is_not_done(self):
        class W(object):
            state = {"data": {"docket": [{"id": "a", "status": "done"},
                                         {"id": "b", "status": "ready"},
                                         {"id": "c", "status": "ready"}]},
                     "error": None, "notes": [], "path": "x"}
        nxt, items = session.next_docket(W())
        self.assertEqual(nxt["id"], "b")
        self.assertEqual(len(items), 3)

    def test_next_docket_is_none_when_everything_is_done(self):
        class W(object):
            state = {"data": {"docket": [{"id": "a", "status": "done"}]},
                     "error": None, "notes": [], "path": "x"}
        nxt, _ = session.next_docket(W())
        self.assertIsNone(nxt)

    def test_wrap_never_loses_a_word(self):
        text = "the quick brown fox jumps over the lazy dog " * 4
        self.assertEqual(" ".join(session._wrap(text, 30)).split(), text.split())

    def test_role_lines_default_to_report_only(self):
        lines = "\n".join(session._role_lines({}))
        self.assertIn("REPORT-ONLY", lines)
        self.assertIn("stop and ask", lines)

    def test_role_lines_name_keys_they_do_not_understand(self):
        lines = "\n".join(session._role_lines({"rule": "x", "invented_key": "y"}))
        self.assertIn("invented_key", lines)

    def test_the_six_kills_are_the_six(self):
        self.assertEqual(len(session.KNOWN_KILLS), 6)
        self.assertEqual(len(set(session.KNOWN_KILLS)), 6)

    def test_no_subcommand_prints_help_and_exits_two(self):
        with quiet() as out:
            self.assertEqual(session.main([]), 2)
        self.assertIn("status", out.getvalue())


# ═════════════════════════════════════════════════════════════════════════════
# THE TWELVE — one class per defect an independent verifier found in this tool
# before it landed. Every case is TWO-SIDED: red against the defect, green
# against the cure. The four marked MUTATION were each driven against the exact
# mutation they exist to kill, and the failure was pasted into the cure report.
# ═════════════════════════════════════════════════════════════════════════════


@contextlib.contextmanager
def quiet_err():
    """Swallow stderr too. `main` prints its no-repository refusal there."""
    buf, old = io.StringIO(), sys.stderr
    sys.stderr = buf
    try:
        yield buf
    finally:
        sys.stderr = old


def hide(names):
    """Hide executables from shutil.which. Returns a restore callable. Used to
    reach the gh-missing and git-missing branches WITHOUT touching the network."""
    old = shutil.which
    shutil.which = lambda n, *a, **k: None if n in names else old(n, *a, **k)
    return lambda: setattr(shutil, "which", old)


def no_git():
    """Make every subprocess this tool runs report `git: not installed`, the way
    an empty PATH would. Returns a restore callable."""
    old = session.sh
    session.sh = lambda args, **kw: (127, "", "%s: not installed" % args[0])
    return lambda: setattr(session, "sh", old)


STATE_DECLARING_A_LANDING = (
    'schema = 1\n\n[campaign]\nname = "t"\n\n[in_flight]\n'
    'status = "landing"\ndescription = "a stale declaration"\npr = 7\nbranch = "wip"\n'
)


@unittest.skipUnless(HAVE_GIT, "git is not installed")
class RepoCase(unittest.TestCase):
    """A throwaway repository with a committed state file, copied from the one
    template. STATE is written over the template's only when it differs."""

    STATE = STATE_DECLARING_A_LANDING

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = make_repo(self.tmp)
        self.statefile = os.path.join(self.repo, "session", "STATE.toml")
        if self.STATE != STATE_DECLARING_A_LANDING:
            write(self.statefile, self.STATE)

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def world(self):
        return session.World(self.repo, os.path.join(self.tmp, "work"), self.statefile)

    def put(self, rel, text):
        fp = os.path.join(self.repo, rel)
        d = os.path.dirname(fp)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        write(fp, text)
        return fp

    def declared(self):
        return session.parse_toml(read(self.statefile))["in_flight"]

    def rows(self, kind=None):
        rows, warns, notes, broken = session.verify_rows(self.world())
        self.assertIsNone(broken)
        return [r for r in rows if kind is None or r[1] == kind], warns


# ── 1. `pause` never cleared [in_flight], and its status literal was a constant

class TestPauseWritesTheDeclaration(RepoCase):
    def test_a_clean_pause_clears_a_stale_declaration(self):
        """It used to write the row ONLY for --in-flight, so a clean pause left
        the previous declaration standing and the next hand read a landing that
        had finished days before."""
        self.assertEqual(self.declared()["status"], "landing")
        with quiet():
            rc = session.main(["pause", "--repo", self.repo, "--note", "x", "--json"])
        self.assertEqual(rc, 0)
        d = self.declared()
        self.assertEqual(d["status"], "none")
        self.assertEqual(d["description"], "")
        self.assertEqual(d["pr"], 0)
        self.assertEqual(d["branch"], "")

    def test_the_kind_is_the_hands_word_not_the_constant_landing(self):
        """`set_in_flight(..., "landing", ...)` was hardcoded whatever the hand
        described. A door half-written is not a landing."""
        write(os.path.join(self.repo, "b.txt"), "x\n")
        with quiet():
            rc = session.main(["pause", "--repo", self.repo, "--in-flight",
                               "a door is half-written", "--kind", "door", "--json"])
        self.assertEqual(rc, 0)
        d = self.declared()
        self.assertEqual(d["status"], "door")
        self.assertEqual(d["description"], "a door is half-written")

    def test_pause_refuses_to_guess_the_kind_and_changes_nothing(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        with quiet() as buf:
            rc = session.main(["pause", "--repo", self.repo, "--in-flight", "something", "--json"])
        self.assertEqual(rc, 1)
        self.assertIn("--kind", buf.getvalue())
        self.assertEqual(self.declared()["status"], "landing",
                         "a refused pause must not have written anything")

    def test_an_open_pull_request_derives_the_kind_because_that_is_a_landing(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        w = self.world()
        w._cache["gh"] = {"ok": True, "prs": [{"number": 42, "title": "t"}],
                          "authed": True, "why": None}
        with quiet():
            rc = session.cmd_pause(w, Args(in_flight="the gate is running", json=True))
        self.assertEqual(rc, 0)
        d = self.declared()
        self.assertEqual(d["status"], "landing")
        self.assertEqual(d["pr"], 42)

    def test_the_state_file_is_not_written_when_it_will_not_parse(self):
        write(self.statefile, "this = is not [ toml\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "broken")
        before = read(self.statefile)
        with quiet() as buf:
            rc = session.main(["pause", "--repo", self.repo, "--note", "x", "--json"])
        self.assertEqual(rc, 0)
        self.assertEqual(read(self.statefile), before,
                         "this program must not write into a file it could not read")
        self.assertIn("WILL NOT PARSE", unwrap(buf.getvalue()))


# ── 2. a stale declaration read as AGREE, and confirmed itself with its own dirt

class TestTheStaleDeclaration(unittest.TestCase):
    STATE_PATH = "session/STATE.toml"

    def test_the_verifiers_exact_false_claim_no_longer_reads_agree(self):
        """Hand-written `landing`, standing on a branch, with the state file the
        ONE dirty path — the dirt made by writing the claim. This read
        `IN FLIGHT: AGREE`."""
        f = session.in_flight(FakeWorld("landing", [" M " + self.STATE_PATH], [],
                                        branch="wip/x"))
        self.assertEqual(f["verdict"], "DISAGREE")
        self.assertIs(f["agree"], False)
        self.assertIn("STALE DECLARATION", f["note"])

    def test_the_state_file_is_never_evidence_for_the_claim_it_carries(self):
        f = session.in_flight(FakeWorld("landing", [" M " + self.STATE_PATH], []))
        self.assertEqual(f["corroborating"], [])
        self.assertIs(f["agree"], False)
        self.assertTrue(any("cannot be the thing that confirms" in b
                            for b in f["declared_benign"]), f["declared_benign"])

    def test_a_branch_alone_never_corroborates_a_declaration(self):
        f = session.in_flight(FakeWorld("landing", [], [], branch="wip/x"))
        self.assertEqual(f["corroborating"], [])
        self.assertTrue(f["ambient"])
        self.assertIs(f["agree"], False)
        self.assertIn("ambient", f["note"])

    def test_an_open_pull_request_does_corroborate(self):
        f = session.in_flight(FakeWorld("landing", [], [{"number": 7}], branch="wip/x"))
        self.assertEqual(f["verdict"], "AGREE")
        self.assertIs(f["agree"], True)

    def test_a_real_dirty_path_does_corroborate(self):
        f = session.in_flight(FakeWorld("arc", [" M packages/spine/walk.py"], []))
        self.assertEqual(f["verdict"], "AGREE")
        self.assertTrue(f["corroborating"])

    def test_an_uncorroborated_declaration_with_gh_unknown_is_incomplete(self):
        """Not stale — UNMEASURED. A pull request could be open and unseeable."""
        f = session.in_flight(FakeWorld("landing", [], None, why="gh is not installed"))
        self.assertEqual(f["verdict"], "INCOMPLETE")
        self.assertIsNone(f["agree"])

    def test_a_branch_still_disagrees_with_a_declaration_of_none(self):
        """The asymmetry, deliberately: ambient corroborates nothing, but against
        `none` it is still something the declaration does not explain."""
        f = session.in_flight(FakeWorld("none", [], [], branch="wip/x"))
        self.assertEqual(f["verdict"], "DISAGREE")


# ── 3. the renderer asserted three facts it had not measured   [MUTATION 2]

class TestTheRenderedMeasurement(RepoCase):
    # The three-fact string this row used to default to. It no longer exists
    # anywhere in the tool; the last case in this class enforces that.
    DEFAULTED = "clean tree, no open PR, on main"

    def _status(self, blind=False):
        restore = []
        if blind:
            restore.append(no_git())
            restore.append(hide({"gh", "git"}))
        try:
            with quiet() as buf:
                session.cmd_status(self.world(), Args())
        finally:
            for r in reversed(restore):
                r()
        return buf.getvalue()

    def test_it_claims_nothing_when_nothing_could_be_measured(self):
        """With git off the PATH this printed `measured  clean tree, no open PR,
        on main` under a banner reading `every line below was measured just now,
        not remembered`. It failed in the reassuring direction."""
        out = unwrap(self._status(blind=True))
        self.assertNotIn(self.DEFAULTED, out)
        self.assertNotIn("the tree is clean", out)
        self.assertNotIn("HEAD is on main", out)
        self.assertIn("NOTHING — the measurement did not come back", out)

    def test_every_measured_line_is_an_observation_naming_its_command(self):
        """THE LABEL IS THE CLAIM. A row headed `measured` may carry only what was
        observed, each line naming the command that observed it — never a
        three-fact string the code can reach without measuring anything."""
        out = unwrap(self._status())
        self.assertIn("the tree is clean (git status --porcelain --untracked-files=all)", out)
        self.assertIn("no pull request is open —", out)
        self.assertIn("HEAD is on main (git branch --show-current)", out)

    def test_it_prints_the_signal_instead_when_one_contradicts_it(self):
        write(os.path.join(self.repo, "b.txt"), "x\n")
        out = unwrap(self._status())
        self.assertNotIn(self.DEFAULTED, out)
        self.assertNotIn("the tree is clean", out)
        self.assertIn("the tree is dirty", out)

    def test_the_default_string_does_not_exist_in_the_tool_at_all(self):
        """Not a guard on the default — the REMOVAL of it. A default a guard
        protects is one edit away from being printed again; a default that is not
        in the file cannot be."""
        live = [l for l in read(session.__file__).split("\n")
                if self.DEFAULTED in l and not l.strip().startswith("#")]
        self.assertEqual(live, [], live)

    def test_status_prints_the_commit_it_just_measured(self):
        """MUTATION 1. Making `status` print a remembered commit survived the
        whole suite: it printed `commit deadbee (deadbeefdeadbeef...)` directly
        under `measured just now, not remembered`, fully green."""
        out = self._status()
        p = subprocess.run(["git", "rev-parse", "HEAD"], cwd=self.repo,
                           stdout=subprocess.PIPE)
        full = p.stdout.decode().strip()
        line = [l for l in out.split("\n") if l.strip().startswith("commit ")][0]
        self.assertIn(full, line, "the commit line is not the commit git reports")
        self.assertIn(full[:7], line)
        branch = [l for l in out.split("\n") if l.strip().startswith("branch ")][0]
        self.assertEqual(branch.split()[-1], "main")


# ── 4. `status` exited 0 over a destroyed state file

class TestStatusExitCodes(RepoCase):
    def test_the_contract_in_this_files_own_docstring(self):
        """2 when it WILL NOT PARSE — named there verbatim as a broken
        instrument — 1 when it is absent, 0 when it reads."""
        self.assertEqual(session.status_rc(self.world()), 0)
        write(self.statefile, "this = is not [ toml\n")
        self.assertEqual(session.status_rc(self.world()), 2)
        os.remove(self.statefile)
        self.assertEqual(session.status_rc(self.world()), 1)

    def test_status_really_exits_two_over_a_destroyed_state_file(self):
        """END TO END. It exited 0 — printing a RESUMED block with the docket,
        the authority line and the declared in-flight state silently missing."""
        write(self.statefile, "this = is not [ toml\n")
        with quiet() as buf:
            self.assertEqual(session.main(["status", "--repo", self.repo]), 2)
        self.assertIn("BROKEN INSTRUMENT (this command exits 2)", buf.getvalue())

    def test_resume_carries_the_same_code(self):
        write(self.statefile, "this = is not [ toml\n")
        with quiet():
            self.assertEqual(session.main(["resume", "--repo", self.repo,
                                           "--harness", "aider"]), 2)


# ── 5. `verify` asserted that campaign.repo — one machine's path — exists

class TestCampaignRepoIsAPointerNotAnInvariant(RepoCase):
    def _state(self, repo_value):
        write(self.statefile, 'schema = 1\n\n[campaign]\nrepo = "%s"\n' % repo_value)

    def test_a_path_from_another_machine_is_a_note_not_a_red_row(self):
        """The whole point of this architecture is a fresh clone on another
        laptop. There, this row went red for a reason that had nothing to do with
        the repository's health — on the first command a resuming mind runs."""
        self._state("/no/such/path/on/this/machine")
        rows, warns = self.rows("STATE")
        self.assertFalse([r for r in rows if not r[0] and "campaign.repo" in r[2]], rows)
        self.assertTrue([wmsg for wmsg in warns if "campaign.repo" in wmsg], warns)

    def test_naming_this_repository_passes(self):
        self._state(self.repo)
        rows, _ = self.rows("STATE")
        hits = [r for r in rows if "campaign.repo" in r[2]]
        self.assertEqual(len(hits), 1, hits)
        self.assertTrue(hits[0][0], hits)

    def test_naming_a_different_clone_that_exists_is_red(self):
        other = os.path.join(self.tmp, "another")
        os.makedirs(other)
        self._state(other)
        rows, _ = self.rows("STATE")
        bad = [r for r in rows if not r[0] and "campaign.repo" in r[2]]
        self.assertEqual(len(bad), 1, rows)
        self.assertIn("NOT the repository being verified", bad[0][2])


# ── 6. resolve_repo fell back to a hardcoded path, and --help had the order wrong

class TestRepoResolution(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.env = os.environ.pop("LIBRATION_SESSION_REPO", None)
        self.file = session.__file__
        self.cwd = os.getcwd()

    def tearDown(self):
        os.chdir(self.cwd)
        session.__file__ = self.file
        if self.env is not None:
            os.environ["LIBRATION_SESSION_REPO"] = self.env
        else:
            os.environ.pop("LIBRATION_SESSION_REPO", None)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def _nowhere(self):
        """Put the tool somewhere that is not a clone, and stand somewhere that
        is not a clone. Skips if the temp directory is itself inside a repo."""
        session.__file__ = os.path.join(self.tmp, "elsewhere", "tools", "session.py")
        os.chdir(self.tmp)
        if HAVE_GIT and subprocess.run(["git", "rev-parse", "--show-toplevel"], cwd=self.tmp,
                                       stdout=subprocess.PIPE,
                                       stderr=subprocess.PIPE).returncode == 0:
            self.skipTest("the temp directory is inside a git repository")

    def test_it_refuses_rather_than_falling_back_to_a_hardcoded_path(self):
        """Run from a non-git directory it used to return DEFAULT_REPO, silently
        measure the maker's real repository and reach real GitHub about it."""
        self._nowhere()
        repo, how = session.resolve_repo(None)
        self.assertIsNone(repo, "a repository was resolved that nobody named: %s" % repo)
        self.assertIn("will not", how)
        self.assertIn("LIBRATION_SESSION_REPO", how)

    def test_main_exits_two_when_nothing_resolves(self):
        self._nowhere()
        with quiet(), quiet_err() as err:
            self.assertEqual(session.main(["status"]), 2)
        self.assertIn("BROKEN INSTRUMENT", unwrap(err.getvalue()))

    def test_the_environment_variable_outranks_this_files_parent(self):
        """--help said parent-then-environment; the code checked the environment
        first. The code is right — an environment variable is an instruction a
        hand gave, this file's location is a guess about where it was copied —
        and --help now says so."""
        clone = os.path.join(self.tmp, "clone")
        os.makedirs(os.path.join(clone, ".git"))
        os.makedirs(os.path.join(clone, "tools"))
        session.__file__ = os.path.join(clone, "tools", "session.py")
        os.environ["LIBRATION_SESSION_REPO"] = self.tmp
        repo, how = session.resolve_repo(None)
        self.assertEqual(repo, os.path.abspath(self.tmp))
        self.assertIn("LIBRATION_SESSION_REPO", how)

    def test_this_files_parent_is_used_when_no_variable_is_set(self):
        clone = os.path.join(self.tmp, "clone")
        os.makedirs(os.path.join(clone, ".git"))
        os.makedirs(os.path.join(clone, "tools"))
        session.__file__ = os.path.join(clone, "tools", "session.py")
        repo, how = session.resolve_repo(None)
        self.assertEqual(repo, clone)
        self.assertIn("git clone", how)

    def test_the_help_states_the_order_the_code_uses(self):
        help_text = session.build_parser().format_help()
        i = help_text.index("LIBRATION_SESSION_REPO")
        j = help_text.index("this file's parent")
        self.assertLess(i, j, "--help still names this file's parent before the variable")

    def test_no_absolute_machine_path_survives_in_the_tool(self):
        """The root of both this defect and the campaign.repo one: a path to one
        machine, compiled into a program meant to run on any of them."""
        body = read(session.__file__)
        self.assertNotIn("/Users/", body)
        self.assertNotIn("/home/", body)
        self.assertFalse(hasattr(session, "DEFAULT_REPO"))
        self.assertFalse(hasattr(session, "DEFAULT_WORK"))


# ── 7. four mutations killed nothing   [MUTATIONS 3 and 4]

class TestTheCheckRowsCanGoRed(RepoCase):
    def _all_sealed(self):
        for p in session.SEALED:
            self.put(p, "x\n")

    def test_a_missing_sealed_path_turns_its_row_red(self):
        """MUTATION 4. `make every SEALED row report OK` survived the suite: with
        loop.sh — a sealed path — DELETED, verify printed `PASS SEALED loop.sh
        exists`."""
        self._all_sealed()
        os.remove(os.path.join(self.repo, "loop.sh"))
        rows, _ = self.rows("SEALED")
        self.assertEqual(len(rows), len(session.SEALED))
        red = [r for r in rows if not r[0]]
        self.assertEqual(len(red), 1, rows)
        self.assertIn("loop.sh", red[0][2])

    def test_every_sealed_row_is_green_when_all_twelve_are_there(self):
        self._all_sealed()
        rows, _ = self.rows("SEALED")
        self.assertTrue(all(r[0] for r in rows), rows)

    def test_a_wrong_card_pin_turns_its_row_red(self):
        """MUTATION 3. `make every PIN row report OK` survived the suite: with a
        corrupted CARD_SHA256 it printed `PASS  PIN  CARD_SHA256 = ffffffff...
        (want e6859954...)` — PASS with got and want visibly different on the
        same line."""
        self.put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % ("f" * 64))
        rows, _ = self.rows("PIN")
        card = [r for r in rows if "CARD_SHA256" in r[2]]
        self.assertEqual(len(card), 1)
        self.assertFalse(card[0][0], card)

    def test_the_card_pin_is_green_on_the_covenant_value(self):
        self.put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % session.CARD_SHA256)
        rows, _ = self.rows("PIN")
        card = [r for r in rows if "CARD_SHA256" in r[2]]
        self.assertTrue(card[0][0], card)

    def test_a_wrong_vision_pin_turns_its_row_red(self):
        self.put("1_Vision.md", "not the vision\n")
        rows, _ = self.rows("PIN")
        vis = [r for r in rows if "1_Vision.md" in r[2]]
        self.assertEqual(len(vis), 1)
        self.assertFalse(vis[0][0], vis)

    def test_the_vision_pin_is_green_on_a_matching_digest(self):
        """The covenant prefix cannot be forged, so the WANT is moved to the
        digest of a file this case writes. The predicate under test is the same
        one: does the measured digest begin with the value asked for."""
        import hashlib
        body = "a stand-in for the vision\n"
        self.put("1_Vision.md", body)
        want = hashlib.sha256(body.encode()).hexdigest()[:16]
        old = session.VISION_SHA_PREFIX
        session.VISION_SHA_PREFIX = want
        try:
            rows, _ = self.rows("PIN")
        finally:
            session.VISION_SHA_PREFIX = old
        vis = [r for r in rows if "1_Vision.md" in r[2]]
        self.assertTrue(vis[0][0], vis)

    def test_an_absent_constitution_reads_ABSENT_and_not_DRIFT(self):
        """DRIFT says a pinned value MOVED. `the file the pin lives in is not in
        this tree` is a different state, and on a fresh clone missing its
        constitution the difference is the whole diagnosis."""
        rows, _ = self.rows("PIN")
        for ok, _kind, detail in rows:
            self.assertFalse(ok)
            self.assertIn("= ABSENT", detail)
            self.assertIn("is not in this tree at all", detail)
        self.assertEqual(session.pin_verdict(self.world().pins["card"]), "ABSENT")
        self.assertEqual(session.pin_verdict(self.world().pins["vision"]), "ABSENT")

    def test_a_value_that_moved_reads_DRIFT(self):
        self.put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % ("f" * 64))
        self.put("1_Vision.md", "not the vision\n")
        w = self.world()
        self.assertEqual(session.pin_verdict(w.pins["card"]), "DRIFT")
        self.assertEqual(session.pin_verdict(w.pins["vision"]), "DRIFT")
        card = [r for r in self.rows("PIN")[0] if "CARD_SHA256" in r[2]][0]
        self.assertNotIn("ABSENT", card[2])

    def test_a_constitution_with_no_pin_line_says_which_of_the_two_it_is(self):
        self.put("3_Engineering.md", "no pin assignment anywhere in here\n")
        self.assertIn("carries no CARD_SHA256", self.world().pins["card"]["why"])

    def test_no_pin_row_reads_pass_with_got_and_want_different(self):
        """The shape of the defect, checked directly: a row's verdict must agree
        with the two values printed in its own detail."""
        self.put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % ("f" * 64))
        self.put("1_Vision.md", "not the vision\n")
        rows, _ = self.rows("PIN")
        for ok, _kind, detail in rows:
            m = re.search(r"= (\S+) \(want (?:prefix )?(\S+)\)", detail)
            self.assertTrue(m, detail)
            got, want = m.group(1), m.group(2)
            self.assertEqual(bool(ok), got.startswith(want),
                             "the row says %s while printing got=%s want=%s"
                             % ("PASS" if ok else "FAIL", got, want))


# ── 7b. `verify`'s own verdict and tally. Found by mutating the CURE: setting
#       `bad = 0` in cmd_verify passed the whole suite. Nothing asserted that
#       verify exits 1 on drift, exits 0 on a healthy tree, or that its printed
#       "N of M checks hold" agrees with the rows printed above it.

class TestVerifyVerdictAndTally(RepoCase):
    def _payload(self, w=None):
        with quiet() as buf:
            rc = session.cmd_verify(w or self.world(), Args(json=True))
        return rc, json.loads(buf.getvalue())

    def test_drift_exits_one_and_the_tally_is_the_rows(self):
        rc, p = self._payload()
        self.assertEqual(rc, 1)
        self.assertGreater(p["failed"], 0)
        self.assertEqual(p["failed"], sum(1 for r in p["rows"] if not r["ok"]))
        self.assertEqual(p["passed"], sum(1 for r in p["rows"] if r["ok"]))
        self.assertEqual(p["passed"] + p["failed"], p["total"])
        self.assertEqual(p["total"], len(p["rows"]))

    def test_a_healthy_tree_exits_zero(self):
        """The other side. Built here rather than found: every sealed path, the
        covenant card value, a mirrored pair, no phantom, no fill marker, and a
        declaration the dirty tree corroborates. The vision digest cannot be
        forged, so the WANT is moved to this file's digest — the predicate under
        test is unchanged."""
        import hashlib
        for p in session.SEALED:
            self.put(p, "x\n")
        self.put("3_Engineering.md", 'CARD_SHA256 = "%s"\n' % session.CARD_SHA256)
        vision = "a stand-in for the vision\n"
        self.put("1_Vision.md", vision)
        head, tail = "# THE DOOR\n\nOne shared body.\n", "\nthe laws\n"
        for name, label in (("CLAUDE.md", "CLAUDE CODE"), ("AGENTS.md", "CODEX")):
            self.put(name, "%s\n## HARNESS BLOCK: %s ONLY\n%s\nharness text\n%s\n%s"
                     % (head, label, session.GUARD.format(label=label), session.END_LINE, tail))
        self.put("START_HERE.md", "filled in\n")
        self.put(session.HANDOFF_LOG, "## an entry\n\n- nothing unfilled here\n")
        write(self.statefile,
              'schema = 1\n\n[campaign]\nrepo = "%s"\n\n[in_flight]\n'
              'status = "arc"\ndescription = "the fixture above is half-made"\n'
              'pr = 0\nbranch = ""\n' % self.repo)
        old = session.VISION_SHA_PREFIX
        session.VISION_SHA_PREFIX = hashlib.sha256(vision.encode()).hexdigest()[:16]
        try:
            rc, p = self._payload()
        finally:
            session.VISION_SHA_PREFIX = old
        self.assertEqual(rc, 0, [r for r in p["rows"] if not r["ok"]])
        self.assertEqual(p["failed"], 0)
        self.assertGreater(p["total"], 15)

    def test_a_missing_repository_exits_two(self):
        w = session.World(os.path.join(self.tmp, "gone"), None,
                          os.path.join(self.tmp, "gone", "s.toml"))
        with quiet() as buf:
            rc = session.cmd_verify(w, Args())
        self.assertEqual(rc, 2)
        self.assertIn("BROKEN INSTRUMENT", buf.getvalue())


# ── 8. --selftest was a tautology with respect to every predicate

class TestTheSelfTest(unittest.TestCase):
    @unittest.skipUnless(HAVE_GIT, "the falsified repository needs git init")
    def test_every_falsification_turns_its_own_row_red(self):
        rows = session.selftest_predicates()
        self.assertEqual(len(rows), len(session.FALSIFICATIONS))
        self.assertFalse([r for r in rows if not r[1]], rows)

    def test_it_falsifies_every_kind_verify_emits(self):
        self.assertEqual(set(k for k, _, _ in session.FALSIFICATIONS),
                         {"SEALED", "ABSENT", "PIN", "STATE", "MIRROR", "FILL", "KILL"})

    def test_it_names_what_it_does_not_cover(self):
        """`falsifies a row it has just watched pass and requires that row to turn
        red` was true of one row of sixty-three and read as assurance about all of
        them. A check must not describe itself as stronger than it is."""
        joined = " ".join(session.SELFTEST_UNCOVERED)
        for needle in ("status", "resume", "both-readers-agree"):
            self.assertIn(needle, joined)

    @unittest.skipUnless(HAVE_GIT, "verify needs a git repository")
    def test_selftest_exits_two_when_a_falsification_does_not_turn_red(self):
        tmp = tempfile.mkdtemp()
        try:
            repo = make_repo(tmp)
            w = session.World(repo, os.path.join(tmp, "work"),
                              os.path.join(repo, "session", "STATE.toml"))
            old = session.selftest_predicates
            session.selftest_predicates = lambda: [
                ("SEALED loop.sh", False, "the row still reads PASS")]
            try:
                with quiet() as buf:
                    rc = session.cmd_verify(w, Args(selftest=True))
            finally:
                session.selftest_predicates = old
            self.assertEqual(rc, 2)
            self.assertIn("SELFTEST BROKEN", unwrap(buf.getvalue()))
        finally:
            shutil.rmtree(tmp, ignore_errors=True)


# ── 10 & 11. `resume` never read the log, and never wrote to it

class TestTheHandoffLogIsReadNotOnlyWritten(RepoCase):
    def _resume(self, harness="codex"):
        with quiet() as buf:
            rc = session.cmd_resume(self.world(), Args(harness=harness))
        return rc, buf.getvalue()

    def test_resume_prints_the_newest_pause_entry_verbatim(self):
        """`--note`, whose help is `what was done`, went into this file and
        nowhere else. `resume` neither read it nor said whether a pause had ever
        been recorded — and `pause`'s own closing paste sends the next hand
        straight to `resume`."""
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note",
                          "the walk join is half-rewritten", "--harness", "aider", "--json"])
        rc, out = self._resume()
        self.assertIn("the walk join is half-rewritten", out)
        self.assertIn("WHERE THE PEN WENT DOWN", out)
        self.assertIn("aider", out)

    def test_resume_says_so_loudly_when_no_pause_was_ever_recorded(self):
        lines, payload = session.resume_log_view(self.world())
        self.assertIn("NO PAUSE HAS EVER BEEN RECORDED", unwrap("\n".join(lines)))
        self.assertFalse(payload["exists"])
        self.assertIsNone(payload["newest_pause"])

    def test_resume_writes_its_own_entry_with_the_type_the_format_mandates(self):
        """The log's format is `## <ISO-8601> · <harness> · <pause|resume>` and
        only pauses were ever written, so the file's stated format and its actual
        contents disagreed and pausing twice with no resume between was silent."""
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note", "x",
                          "--harness", "aider", "--json"])
        self._resume(harness="codex")
        entries = session.parse_log(read(os.path.join(self.repo, session.HANDOFF_LOG)))
        self.assertEqual([e["type"] for e in entries], ["pause", "resume"])
        self.assertEqual([e["harness"] for e in entries], ["aider", "codex"])

    def test_the_newest_pause_is_shown_even_under_later_resumes(self):
        """Once `resume` writes, the newest ENTRY is usually a resume; the note
        saying where the pen went down must not be buried under the record of
        people picking it up."""
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note", "the pen went down here",
                          "--harness", "aider", "--json"])
        w = self.world()
        for _ in range(2):
            session.append_log(w, session.handoff_entry(w, "codex", "resume", []))
        lines, payload = session.resume_log_view(self.world())
        out = unwrap("\n".join(lines))
        self.assertIn("the pen went down here", out)
        self.assertIn("2 entries recorded AFTER it", out)
        self.assertEqual(payload["newest_pause"]["type"], "pause")

    def test_an_entry_with_no_type_field_is_not_guessed_to_be_a_pause(self):
        entries = session.parse_log("## 2026-09-05T10:00:00+0000 · claude-code\n\n- x\n")
        self.assertEqual(len(entries), 1)
        self.assertIsNone(entries[0]["type"])
        self.assertEqual(entries[0]["harness"], "claude-code")

    def test_resume_json_writes_the_entry_and_says_that_it_did(self):
        """FINDING 11 REACHED THE PROSE PATH AND STOPPED THERE. `cmd_resume`
        returned above the append whenever --json was set, so every harness that
        WRAPS this tool rather than reading it recorded nothing — and the payload
        carried a `handoff_log` key, the READ view, which a caller could take for
        an answer to a question it does not answer. Measured on a read-only
        clone by a door: log unchanged, exit 0, no field said so."""
        log = os.path.join(self.repo, session.HANDOFF_LOG)
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note", "x",
                          "--harness", "aider", "--json"])
        before = read(log)
        with quiet() as buf:
            rc = session.main(["resume", "--repo", self.repo, "--harness", "codex", "--json"])
        after = read(log)
        self.assertNotEqual(after, before, "the --json path wrote no entry")
        self.assertTrue(after.startswith(before), "it rewrote the log instead of appending")
        self.assertEqual([e["type"] for e in session.parse_log(after)], ["pause", "resume"])
        got = json.loads(buf.getvalue())["handoff_log_entry"]
        self.assertIs(got["written"], True)
        self.assertIsNone(got["error"])
        self.assertIn("· resume", got["header"])
        self.assertEqual(got["path"], log)
        self.assertEqual(rc, 0)

    def test_resume_json_names_the_failure_when_it_cannot_write(self):
        """A caller that gets `written: false` WITH A REASON can act; a caller
        that gets silence cannot. Still exit 0: a clone that cannot be written to
        is not a fact about the repository's health, and reddening on it would be
        defect 5 in a new costume."""
        os.makedirs(os.path.join(self.repo, session.HANDOFF_LOG))   # unwritable as a file
        with quiet() as buf:
            rc = session.main(["resume", "--repo", self.repo, "--harness", "codex", "--json"])
        got = json.loads(buf.getvalue())["handoff_log_entry"]
        self.assertIs(got["written"], False)
        self.assertIn("could not append to", got["error"])
        self.assertIn("· resume", got["header"])
        self.assertEqual(rc, 0)

    def test_resume_json_carries_the_newest_pause(self):
        with quiet():
            session.main(["pause", "--repo", self.repo, "--note", "carried",
                          "--harness", "aider", "--json"])
        with quiet() as buf:
            session.main(["resume", "--repo", self.repo, "--harness", "codex", "--json"])
        payload = json.loads(buf.getvalue())
        self.assertIn("carried", payload["handoff_log"]["newest_pause"]["body"])


# ── ROUTED IN LATE: Devin Desktop, the tool nobody here can detect

class TestTheHarnessesThisProgramCannotDetect(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.hdir = os.path.join(self.tmp, "session", "harness")
        os.makedirs(self.hdir)
        for name, body in (("windsurf", "# Windsurf\n\nthe real adapter\n"),
                           ("devin", "# Devin Desktop — read `session/harness/windsurf.md`\n"),
                           ("generic", "# Generic\n")):
            write(os.path.join(self.hdir, name + ".md"), body)
        self.w = session.World(self.tmp, os.path.join(self.tmp, "work"),
                               os.path.join(self.tmp, "session", "STATE.toml"))

    def tearDown(self):
        shutil.rmtree(self.tmp, ignore_errors=True)

    def test_harness_devin_resolves_to_the_pointer_and_not_to_generic(self):
        a = self.w.harness_adapter("devin")
        self.assertTrue(a["path"].endswith("devin.md"), a)
        self.assertIn("read `session/harness/windsurf.md`", a["text"])
        self.assertNotIn("GENERIC", a["text"])

    def test_harness_windsurf_still_resolves_to_the_adapter(self):
        a = self.w.harness_adapter("windsurf")
        self.assertTrue(a["path"].endswith("windsurf.md"), a)
        self.assertIn("the real adapter", a["text"])

    def test_devin_is_listed_as_undetectable_with_the_reason_recorded(self):
        self.assertIn("devin", self.w.undetectable)
        self.assertNotIn("windsurf", self.w.undetectable)
        self.assertNotIn("generic", self.w.undetectable)
        why = session.UNDETECTABLE_WHY["devin"]
        self.assertIn("NO FIRST-PARTY EVIDENCE", why)
        self.assertIn("--harness windsurf", why)

    def test_no_devin_environment_variable_was_invented(self):
        """THE DECISION, LOCKED. Devin is not installed on the machine that wrote
        this and no first-party source names the variable a Devin Desktop build
        sets. A detection rule guessed from that would send an operator to an
        adapter and tell them it had MEASURED which tool they were in. If you are
        adding one, you are changing this case too — put the evidence in the
        commit message."""
        self.assertFalse([v for v, _ in session.HARNESS_ENV if v.startswith("DEVIN")],
                         session.HARNESS_ENV)
        old = dict(os.environ)
        for k in list(os.environ):
            if k in dict(session.HARNESS_ENV) or k in ("AI_AGENT", "TERM_PROGRAM"):
                del os.environ[k]
        os.environ["DEVIN_SESSION_ID"] = "whatever-a-build-might-set"
        try:
            h = session.World(self.tmp, None,
                              os.path.join(self.tmp, "session", "STATE.toml")).harness
        finally:
            os.environ.clear()
            os.environ.update(old)
        self.assertEqual(h["name"], "generic")
        self.assertIn("CANNOT DETECT devin", h["how"])

    def test_the_undetectable_list_is_derived_not_written_down(self):
        """A stored list goes stale the day an adapter is added. This one is a
        set difference measured against the adapters actually on disk."""
        write(os.path.join(self.hdir, "brandnew.md"), "# Brand New\n")
        w = session.World(self.tmp, None, os.path.join(self.tmp, "session", "STATE.toml"))
        self.assertIn("brandnew", w.undetectable)
        self.assertNotIn("brandnew", session.UNDETECTABLE_WHY)


# ── 12. with `gh` unreachable a clean pause was impossible

class TestPauseWithGhUnreachable(RepoCase):
    def setUp(self):
        RepoCase.setUp(self)
        # A remote, so `git remote` cannot settle the question and the tool has to
        # ask `gh` — which is then hidden. NOTHING here reaches the network.
        git(self.repo, "remote", "add", "origin", "https://example.invalid/x.git")
        self.restore = hide({"gh"})

    def tearDown(self):
        self.restore()
        RepoCase.tearDown(self)

    def test_the_refusal_stands_and_names_the_honest_escape(self):
        with quiet() as buf:
            rc = session.main(["pause", "--repo", self.repo, "--note", "x", "--json"])
        self.assertEqual(rc, 1)
        body = unwrap(buf.getvalue())
        self.assertIn("--no-open-pr", body)
        self.assertIn("would declare a landing that is not happening", body)

    def test_the_escape_hatch_records_an_assertion_and_declares_nothing(self):
        """--in-flight was the ONLY way through, and it stamped
        in_flight.status = "landing", manufacturing a false in-flight state to
        record a pause that was in fact clean."""
        with quiet() as buf:
            rc = session.cmd_pause(self.world(), Args(no_open_pr=True, note="done"))
        self.assertEqual(rc, 0)
        body = unwrap(buf.getvalue())
        self.assertIn("ASSERTED BY THE HAND", body)
        self.assertIn("NOT MEASURED", body)
        self.assertEqual(self.declared()["status"], "none")
        self.assertIn("ASSERTED BY THE HAND",
                      read(os.path.join(self.repo, session.HANDOFF_LOG)))

    def test_a_measurement_that_contradicts_the_assertion_refuses(self):
        w = self.world()
        w._cache["gh"] = {"ok": True, "prs": [{"number": 9}], "authed": True, "why": None}
        with quiet() as buf:
            rc = session.cmd_pause(w, Args(no_open_pr=True, note="x"))
        self.assertEqual(rc, 1)
        self.assertIn("The measurement wins", unwrap(buf.getvalue()))
        self.assertEqual(self.declared()["status"], "landing", "nothing may have been written")


class TestNothingDependsOnThisMachine(unittest.TestCase):
    """The landing's whole claim, made mechanical.

    A package that resumes in another harness must not name a directory that
    exists on one person's laptop. This was covenantal until CI refused PR #131:
    a case guarded by `os.path.isdir("/Users/<someone>/Work/...")` skipped on the
    runner and ran here, so eight green gates never saw it. A rule nothing checks
    is a rule that has already been broken somewhere you have not looked.

    The population is every `.py` this repository ships under `tools/` and
    `packages/spine/tests/`, not a sample — a rule stated as a universal is a
    count over the whole population, so this counts it."""

    HOME_PATH = re.compile(r"/(?:Users|home)/[A-Za-z0-9_.-]+/")

    def _sources(self):
        for root in ("tools", os.path.join("packages", "spine", "tests")):
            base = os.path.join(_REPO, root)
            if not os.path.isdir(base):
                continue
            for dirpath, dirnames, filenames in os.walk(base):
                dirnames[:] = [d for d in dirnames if d != "__pycache__"]
                for f in sorted(filenames):
                    if f.endswith(".py"):
                        yield os.path.join(dirpath, f)

    def test_the_population_is_not_empty(self):
        """A guard over nothing passes over nothing."""
        self.assertGreater(len(list(self._sources())), 50)

    def test_no_shipped_source_names_a_home_directory(self):
        offenders = []
        for path in self._sources():
            with open(path, encoding="utf-8") as fh:
                for n, line in enumerate(fh, 1):
                    if self.HOME_PATH.search(line):
                        offenders.append("%s:%d: %s"
                                         % (os.path.relpath(path, _REPO), n, line.strip()))
        self.assertEqual(offenders, [],
                         "a shipped source names a home directory, so this package "
                         "does not resume anywhere but the machine that wrote it:\n  "
                         + "\n  ".join(offenders))


# ── 13, 14 and 15. The three CODE defects the verification campaign of
#       2026-09-10 measured against `main` at 2961a1f — the stale checkpoint the
#       instrument could not see, the wall its own `--state` flag walked through,
#       and the self-test that reported OK over a red tree. Each case marked
#       WITNESS below fails against that commit's `tools/session.py` and passes
#       against the cure; the cases marked GUARD pass both ways on purpose, and
#       are here because a cure that breaks the behaviour beside it is not a cure.

class TestResumeDisclosesStaleness(RepoCase):
    """DEFECT 13, and the gravest of the three. `resume` refuses LOUDLY when a
    checkpoint is ABSENT and said nothing whatever when it was STALE.

    On `main` the newest `pause` was dated 2026-09-07 — eight landings and about
    ninety hours behind the newest entry — and its own prose read "Nothing is
    half-made." `resume` printed it under a heading calling it "the one thing in
    this program nobody can re-derive from the tree", and the only hint that
    anything had happened since was a list of headers TWENTY-FOUR LINES FURTHER
    DOWN, with no elapsed time anywhere. Absence sends a hand looking; staleness
    sends it acting.

    The root of it: `LOG_TYPES` named `pause` and `resume` only, so the eight
    `· landing` entries fell into an unnamed remainder this reader never
    mentioned. The fixture below is the real log's shape in miniature — one
    pause, then landings written by a hand outside this program."""

    LOG = ("# HANDOFF LOG\n\n"
           "## 2026-09-07T01:54:44+0530 · claude-code · pause\n\n"
           "- **what is unfinished** Nothing is half-made.\n\n"
           "## 2026-09-08T22:38:09+0530 · claude-code · landing\n\n"
           "- **commit** `3bf4f8a`\n\n"
           "## 2026-09-09T15:34:22+0530 · claude-code · landing\n\n"
           "- **commit** `1111111`\n")

    def setUp(self):
        RepoCase.setUp(self)
        write(os.path.join(self.repo, session.HANDOFF_LOG), self.LOG)

    def view(self):
        return session.resume_log_view(self.world())

    # WITNESS
    def test_the_landing_type_is_one_the_instrument_can_name(self):
        """A type the instrument cannot name is a type it cannot count, and a
        staleness it cannot count is a staleness it cannot disclose."""
        self.assertIn("landing", session.LOG_TYPES)

    # WITNESS
    def test_what_came_after_is_counted_by_type_not_only_by_number(self):
        """"8 entries" is not the sentence that stops a resuming hand. "8
        landings" is."""
        self.assertIn("2 landing", unwrap("\n".join(self.view()[0])))

    # WITNESS
    def test_the_staleness_is_disclosed_ABOVE_the_entry_it_is_about(self):
        """`main` printed the count of entries since at the BOTTOM, under the
        whole stale note. A reader who acts on the note never reaches it."""
        joined = "\n".join(self.view()[0])
        self.assertIn("STALE", joined)
        self.assertLess(joined.index("STALE"), joined.index("## 2026-09-07"),
                        "the disclosure must precede the entry it qualifies")

    # WITNESS
    def test_the_elapsed_time_is_named_and_the_newest_entry_with_it(self):
        joined = unwrap("\n".join(self.view()[0]))
        self.assertIn("hours have passed since its own timestamp", joined)
        self.assertIn("2026-09-09T15:34:22+0530 · claude-code · landing", joined)

    # WITNESS
    def test_the_payload_carries_the_staleness_for_a_caller_that_wraps_this(self):
        """Every harness that WRAPS this tool reads the payload and never the
        prose. Finding 11 was exactly that, in the write direction."""
        stale = self.view()[1]["stale"]
        self.assertIs(stale["is_newest"], False)
        self.assertEqual(stale["entries_since"], 2)
        self.assertIn("2 landing", stale["kinds_since"])
        self.assertIn("· landing", stale["newest_entry"])
        self.assertGreater(stale["hours_since"], 0)

    # WITNESS
    def test_a_duration_is_computed_from_the_offset_never_read_off_the_string(self):
        """Two stamps naming the SAME INSTANT in different UTC offsets must give
        the same age. This is the clock law made mechanical: a duration is
        computed, never read off."""
        a = session.hours_since("2026-09-07T01:54:44+0530")
        b = session.hours_since("2026-09-06T20:24:44+0000")
        self.assertIsNotNone(a)
        self.assertAlmostEqual(a, b, places=3)

    # WITNESS
    def test_a_stamp_that_will_not_parse_is_unknown_and_never_guessed_recent(self):
        for bad in ("some time last week", "", None, "2026-09-07"):
            self.assertIsNone(session.hours_since(bad), bad)

    # WITNESS
    def test_a_type_this_program_does_not_recognise_is_named_not_swallowed(self):
        entries = session.parse_log(
            "## 2026-09-07T01:00:00+0000 · claude-code · pause\n\n- x\n\n"
            "## 2026-09-08T01:00:00+0000 · claude-code · seance\n\n- y\n\n"
            "## 2026-09-09T01:00:00+0000 · claude-code\n\n- z\n")
        got = session.entry_kinds(entries)
        self.assertIn("1 pause", got)
        self.assertIn("does not recognise (`seance`)", got)
        self.assertIn("1 carrying no type field", got)

    # WITNESS
    def test_a_checkpoint_that_IS_the_newest_entry_is_not_called_stale(self):
        """A guard that fires on everything is not a guard."""
        write(os.path.join(self.repo, session.HANDOFF_LOG),
              "# HANDOFF LOG\n\n## 2026-09-07T01:54:44+0530 · claude-code · pause\n\n- x\n")
        lines, payload = self.view()
        self.assertNotIn("STALE", "\n".join(lines))
        self.assertIs(payload["stale"]["is_newest"], True)
        self.assertEqual(payload["stale"]["entries_since"], 0)

    # GUARD — passes against `main` too. The brief for this cure required the
    # 60-line cap to survive it, and the cap counts the ENTRY's lines: the
    # disclosure is not part of the entry and must not eat into it.
    def test_the_sixty_line_cap_is_untouched_by_the_disclosure(self):
        body = ["## 2026-09-07T01:54:44+0530 · claude-code · pause", ""]
        body += ["- line %d" % i for i in range(200)]
        body += ["", "## 2026-09-08T22:38:09+0530 · claude-code · landing", "", "- x"]
        write(os.path.join(self.repo, session.HANDOFF_LOG), "\n".join(body) + "\n")
        lines, _ = self.view()
        printed = [l for l in lines if l.startswith("- line ")]
        # the header and the blank after it take two of the sixty
        self.assertEqual(len(printed), session.LOG_ENTRY_MAX_LINES - 2)
        self.assertIn("MORE LINES OF THIS ENTRY WERE NOT PRINTED", "\n".join(lines))

    # GUARD on its first assertion, WITNESS on its second: the loud refusal over
    # an ABSENT checkpoint is what this cure may not soften, and `stale` must be
    # a key that always exists — a caller that has to ask whether the field is
    # there is a caller that will forget to.
    def test_the_refusal_over_an_absent_checkpoint_still_shouts(self):
        os.remove(os.path.join(self.repo, session.HANDOFF_LOG))
        lines, payload = self.view()
        self.assertIn("NO PAUSE HAS EVER BEEN RECORDED", unwrap("\n".join(lines)))
        self.assertIsNone(payload["stale"])


class TestTheStateOverrideIsBehindTheSameWall(RepoCase):
    """DEFECT 14. `--state` was the one path into this program that no guard saw.

    `guard_path`'s own docstring says "Refuse to open anything behind a §2.2
    wall. Called by every reader." `main()` did not call it on the `--state`
    override, so `--state sheets/<file>` OPENED a file behind the wall, echoed
    its contents back to stdout inside a parse error, and on `pause` wrote its
    in_flight declaration into it. Driven here with a DECOY, exactly as the
    campaign drove it: nothing real is read, and the canary is a literal that
    exists nowhere behind any wall."""

    CANARY = "DECOY-CANARY-NOT-REAL-CONTENT"

    def run_tool(self, *argv):
        """stdout AND stderr — the refusal goes to stderr, and the leak this case
        is about went to stdout. A case that watched only one would miss it."""
        err = io.StringIO()
        with quiet() as out, contextlib.redirect_stderr(err):
            rc = session.main(list(argv))
        return rc, out.getvalue(), err.getvalue()

    # WITNESS
    def test_status_refuses_a_walled_state_file_and_echoes_nothing_from_it(self):
        p = self.put("sheets/DECOY_STATE.toml", self.CANARY + "\n")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        # THE LEAK FIRST. `main` returns 2 here as well — for the wrong reason,
        # because the file it opened would not parse — so the exit code alone
        # does not separate the two behaviours. What separates them is that
        # `main` PRINTED the canary back, inside its parse error.
        self.assertNotIn(self.CANARY, out + err,
                         "content from behind a §2.2 wall reached the reader")
        self.assertIn("REFUSED", err)
        self.assertIn("§2.2", err)
        self.assertEqual(rc, 2)

    # WITNESS
    def test_pause_never_writes_a_declaration_into_a_walled_state_file(self):
        """The read is bad; the WRITE is worse. With a PARSEABLE decoy behind the
        wall, `pause` wrote `[in_flight]` into it and appended to the log first."""
        p = self.put("sheets/DECOY_STATE.toml",
                     '# %s\nschema = 1\n\n[in_flight]\nstatus = "landing"\n'
                     'description = "d"\npr = 0\nbranch = ""\n' % self.CANARY)
        before = read(p)
        rc, out, err = self.run_tool("pause", "--repo", self.repo, "--note", "x",
                                     "--state", p, "--harness", "aider")
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertEqual(read(p), before, "it wrote into a file behind a §2.2 wall")
        self.assertFalse(os.path.isfile(os.path.join(self.repo, session.HANDOFF_LOG)),
                         "the refusal must precede EVERY write, the log included")

    # WITNESS
    def test_every_wall_is_refused_through_this_flag_not_only_sheets(self):
        for rel in ("sheets/s.toml", "exchange/founder-lane/s.toml",
                    "exchange/sealed-lane/s.toml", "crucible/ANSWERS_s.toml",
                    "evidence/THE_DOSSIER.toml"):
            p = self.put(rel, self.CANARY + "\n")
            rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
            self.assertEqual(rc, 2, rel)
            self.assertIn("REFUSED", err, rel)
            self.assertNotIn(self.CANARY, out + err, rel)

    # WITNESS — a relative override is resolved before it is judged, so
    # `--state ../<repo>/sheets/x` cannot walk around the guard either.
    def test_a_relative_override_is_resolved_before_it_is_judged(self):
        self.put("sheets/DECOY_STATE.toml", self.CANARY + "\n")
        here = os.getcwd()
        os.chdir(self.repo)
        try:
            rc, out, err = self.run_tool("status", "--repo", self.repo,
                                         "--state", "sheets/DECOY_STATE.toml")
        finally:
            os.chdir(here)
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertNotIn(self.CANARY, out + err)

    # ── THE TWO BYPASSES THE INDEPENDENT DOOR DROVE THROUGH THIS GUARD ─────
    # `guard_path` judged the string `abspath` produced. `abspath` normalises
    # `..` and follows NO symbolic link, and it compared case-sensitively. On
    # 2026-09-10 the door reached the same decoy twice through the CURED tool,
    # exit 0, no refusal, the canary on stdout. Neither is a regression — `main`
    # did not guard `--state` at all — but `--state` is the only user-supplied
    # path among `guard_path`'s callers, so it is the one place a wrong spelling
    # is an INPUT rather than a constant this program built.

    def _decoy_state(self):
        """A decoy that PARSES. The leak is then not a parse error quoting the
        file back: it is this program believing a file behind the wall."""
        return ('# %s\nschema = 1\n\n[in_flight]\nstatus = "landing"\n'
                'description = "%s"\npr = 0\nbranch = ""\n'
                % (self.CANARY, self.CANARY))

    def _one_file_under_two_cases(self, d):
        """Does THIS volume treat two spellings of one name as one file? MEASURED
        by writing one and reading the other, never inferred from `sys.platform`:
        a macOS volume can be case-sensitive and a Linux one case-insensitive,
        and the answer decides what is correct here — the operating system does
        not."""
        probe = os.path.join(d, "CaseProbe.tmp")
        write(probe, "x")
        try:
            return os.path.exists(os.path.join(d, "caseprobe.tmp"))
        finally:
            os.remove(probe)

    # WITNESS
    def test_a_symlink_into_a_wall_is_refused_and_leaks_nothing(self):
        """BYPASS A. A link whose own name carries no wall word, sitting in a
        plain directory, pointing at a parseable decoy behind `sheets/`. Against
        the guard that compared `abspath`, the tool opened it, believed it and
        printed it back at exit 0."""
        target = self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        link = os.path.join(self.repo, "plain", "innocent.toml")
        os.makedirs(os.path.dirname(link))
        os.symlink(target, link)
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", link)
        self.assertNotIn(self.CANARY, out + err,
                         "a symlink carried content out from behind a §2.2 wall")
        self.assertIn("REFUSED", err)
        self.assertEqual(rc, 2)

    # WITNESS
    def test_a_case_variant_of_a_wall_is_refused_exactly_when_it_IS_that_wall(self):
        """BYPASS B, and the trade-off it forces, asserted BOTH ways. On a
        case-insensitive volume `SHEETS/` and `sheets/` are ONE directory — this
        case proves it by writing one name and reading the other — so the
        upper-case spelling reaches the same bytes and must refuse. On a
        case-sensitive volume, which is what CI runs on, they are two genuinely
        different directories: the wall does not cover the upper-case one and
        refusing it would be an over-refusal this program invented. A blunt
        `.lower()` cannot tell those apart. Asking the filesystem can."""
        self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        upper = os.path.join(self.repo, "SHEETS", "DECOY_STATE.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", upper)
        self.assertNotIn(self.CANARY, out + err)
        if self._one_file_under_two_cases(self.repo):
            self.assertIn("REFUSED", err, "SHEETS/ IS sheets/ on this volume")
            self.assertEqual(rc, 2)
        else:
            self.assertNotIn("REFUSED", err,
                             "SHEETS/ is a different directory on this volume; the "
                             "wall does not cover it and this program must not "
                             "invent a refusal that no wall asked for")

    # WITNESS
    def test_pause_into_a_case_variant_wall_writes_neither_the_file_nor_the_log(self):
        """The WRITE half of BYPASS B, and the harder half: the state file does
        not exist yet, so there is no inode to compare it against. The parent
        directory is compared instead, and the refusal lands before the file is
        created and before the log is appended."""
        self.put("sheets/keep.txt", "not the state file\n")
        if not self._one_file_under_two_cases(self.repo):
            self.skipTest("SHEETS/ is a different directory on this volume, so "
                          "there is no case bypass here to close")
        newfile = os.path.join(self.repo, "SHEETS", "DECOY_NEW.toml")
        rc, out, err = self.run_tool("pause", "--repo", self.repo, "--note", "x",
                                     "--state", newfile, "--harness", "aider")
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertFalse(os.path.exists(newfile),
                         "it created a state file inside a §2.2 wall")
        self.assertFalse(os.path.isfile(os.path.join(self.repo, session.HANDOFF_LOG)),
                         "the refusal must precede EVERY write, the log included")

    # GUARD — resolving symlinks must not refuse a link that lands nowhere near a
    # wall. Passes against `main` and against the package this case was added to.
    def test_a_symlink_that_lands_outside_every_wall_still_works(self):
        real = os.path.join(self.tmp, "elsewhere", "STATE.toml")
        os.makedirs(os.path.dirname(real))
        write(real, read(self.statefile))
        link = os.path.join(self.tmp, "link_to_state.toml")
        os.symlink(real, link)
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", link)
        self.assertNotIn("REFUSED", err)
        self.assertEqual(rc, 0)

    # WITNESS — red against `main` AND against the package this delta amends,
    # both of which hand the path straight back and let the later `open()` raise
    # a bare ValueError. Resolving reaches the filesystem, so unlike a string
    # test it can FAIL, and this guard must be TOTAL: every caller assumes it
    # either returns the path or raises the one RuntimeError `main` catches.
    def test_a_path_that_cannot_be_resolved_is_refused_and_never_raises_raw(self):
        with self.assertRaises(RuntimeError) as caught:
            session.guard_path("/x\x00y")
        self.assertIn("REFUSED", str(caught.exception))

    # GUARD — the resolution is deliberately NOT applied to a RELATIVE path. The
    # one caller that passes one hands `git show <ref>:<path>` a pathspec naming
    # a blob in a commit, not a file on this disk; resolving it would bind that
    # pathspec to the process's working directory, and a `verify` run from inside
    # any directory called `sheets/` would then refuse every pathspec in the tree.
    def test_a_git_pathspec_is_not_bound_to_the_working_directory(self):
        walled = os.path.join(self.repo, "sheets")
        os.makedirs(walled)
        here = os.getcwd()
        os.chdir(walled)
        try:
            self.assertEqual(session.guard_path("fix_plan.md"), "fix_plan.md")
        finally:
            os.chdir(here)

    # GUARD — passes against `main` too. A guard that refuses everything is not a
    # guard: the default, an override inside the repository and an override
    # outside it must all still resolve.
    def test_a_state_path_outside_the_walls_still_works(self):
        outside = os.path.join(self.tmp, "elsewhere", "STATE.toml")
        os.makedirs(os.path.dirname(outside))
        write(outside, read(self.statefile))
        for path in (None, self.statefile, outside):
            argv = ["status", "--repo", self.repo] + (["--state", path] if path else [])
            rc, out, err = self.run_tool(*argv)
            self.assertNotIn("REFUSED", err, path)
            self.assertEqual(rc, 0, path)

    # ── THE WALL REACHED THROUGH A SYMLINKED COMPONENT, AND THE ARITHMETIC ──
    # Resolving the path closed a link INTO a wall and OPENED a wall reached
    # THROUGH a linked component. `<x>/wallsym/sheets/f.toml`, where the wall
    # component `sheets` is itself a link to a real directory whose own name
    # carries no wall word, spells `/sheets/` and resolves to a name no wall
    # matches: the string rule refused it, the resolution alone opens it, and on
    # 2026-09-10 an independent door drove a decoy out through exactly that shape
    # and wrote into the walled file with `pause`. A wall may only ever be
    # strengthened, so both spellings are judged and either one refuses.

    def _wall_behind_a_linked_component(self):
        """`<tmp>/wallsym/sheets` -> `<tmp>/realsheets`, a REAL directory whose
        name carries no wall word, holding a parseable decoy. The path spells the
        wall; what it resolves to does not. Returns the path to the decoy."""
        real = os.path.join(self.tmp, "realsheets")
        os.makedirs(real)
        write(os.path.join(real, "DECOY_STATE.toml"), self._decoy_state())
        os.makedirs(os.path.join(self.tmp, "wallsym"))
        os.symlink(real, os.path.join(self.tmp, "wallsym", "sheets"))
        return os.path.join(self.tmp, "wallsym", "sheets", "DECOY_STATE.toml")

    # WITNESS
    def test_a_wall_reached_through_a_symlinked_component_is_still_a_wall(self):
        p = self._wall_behind_a_linked_component()
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        self.assertNotIn(self.CANARY, out + err,
                         "a linked wall component carried content out from "
                         "behind a §2.2 wall")
        self.assertIn("REFUSED", err)
        self.assertEqual(rc, 2)

    # WITNESS — the write half, which is the worse half: the guard that resolved
    # first opened this file, believed it, printed it back AND rewrote it.
    def test_pause_through_a_symlinked_wall_component_writes_neither_file_nor_log(self):
        p = self._wall_behind_a_linked_component()
        before = read(p)
        rc, out, err = self.run_tool("pause", "--repo", self.repo, "--note", "x",
                                     "--state", p, "--harness", "aider")
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertEqual(read(p), before, "it wrote into a file behind a §2.2 wall")
        self.assertFalse(os.path.isfile(os.path.join(self.repo, session.HANDOFF_LOG)),
                         "the refusal must precede EVERY write, the log included")

    # WITNESS — the caseless search must SCAN the path, never index it with an
    # offset found in a lowered copy of it. `str.lower()` is not
    # length-preserving: U+0130 lowers to TWO characters, so one such character
    # anywhere ahead of the wall word shifted every later index and the guard
    # rebuilt — and then compared — a path nobody meant to test. The identical
    # path without that character refuses, which makes this a soundness defect
    # rather than a scope one.
    def test_a_caseless_match_is_scanned_in_the_path_not_indexed_from_a_lowered_copy(self):
        d = os.path.join(self.tmp, "\u0130dir")
        os.makedirs(os.path.join(d, "sheets", "sub"))
        write(os.path.join(d, "sheets", "sub", "DECOY_STATE.toml"), self._decoy_state())
        upper = os.path.join(d, "SHEETS", "sub", "DECOY_STATE.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", upper)
        self.assertNotIn(self.CANARY, out + err,
                         "one U+0130 in the path walked the whole case wall")
        if self._one_file_under_two_cases(d):
            self.assertIn("REFUSED", err, "SHEETS/ IS sheets/ on this volume, "
                          "whatever stands in the path above it")
            self.assertEqual(rc, 2)
        else:
            self.assertNotIn("REFUSED", err,
                             "SHEETS/ is a different directory on this volume; the "
                             "wall does not cover it and this program must not "
                             "invent a refusal that no wall asked for")

    # ── THE FOLD IS NOT WIDTH-PRESERVING ON THE WAY IN EITHER ──────────────
    # The cure above removed the index arithmetic and left the other half of the
    # same trap standing: it compared a slice of FIXED width `n` against a wall
    # of length `n`. Folding does not preserve width in either direction. `ß`
    # folds to `ss`, so the SIX characters of `Doßier` fold to the SEVEN of
    # `dossier`; no seven-wide slice ever matched them, and on 2026-09-10 an
    # independent door opened, echoed and REWROTE — at exit 0 — the very file
    # that the exact spelling `DOSSIER_…` was refused for. One inode, two
    # spellings, two answers. The wall is now tested against the FOLDED path as
    # a whole, and the widths are walked only to recover which spelling answered.

    def _one_file_under_two_spellings(self, d, a, b):
        """Does THIS volume fold two spellings onto one file? MEASURED, by
        writing one and reading the other. `_one_file_under_two_cases` asks the
        same question about ASCII case; this asks it about any pair, because a
        volume that folds `A`/`a` need not fold `ß`/`ss`, and what is correct
        here is decided by the volume rather than by the operating system."""
        pa, pb = os.path.join(d, a), os.path.join(d, b)
        write(pa, "x")
        try:
            return os.path.exists(pb)
        finally:
            os.remove(pa)

    # WITNESS
    def test_a_fold_that_widens_on_the_way_in_is_still_the_same_wall(self):
        """`Doßier…` (U+00DF) and `DoẞIER…` (U+1E9E) both fold to `dossier`, and
        both are one file with `DOSSIER…` on a volume that folds them. Asserted
        BOTH ways for the same reason the case witness is: where the volume does
        not fold them they are a genuinely different file that no wall covers,
        and inventing a refusal there is the over-refusal this design refuses."""
        d = os.path.join(self.repo, "evidence")
        self.put("evidence/DOSSIER_notes.toml", self._decoy_state())
        folds = self._one_file_under_two_spellings(d, "Straße853.tmp",
                                                   "STRASSE853.tmp")
        for spelling in ("Doßier_notes.toml", "DoẞIER_notes.toml",
                         "doßier_notes.toml"):
            p = os.path.join(d, spelling)
            rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
            self.assertNotIn(self.CANARY, out + err,
                             "a fold that widens carried content out from behind "
                             "a §2.2 wall: " + spelling)
            if folds:
                self.assertIn("REFUSED", err, spelling + " IS DOSSIER… on this volume")
                self.assertEqual(rc, 2, spelling)
            else:
                self.assertNotIn("REFUSED", err,
                                 spelling + " is a different file on this volume; "
                                 "the wall does not cover it")

    # WITNESS — the substring wall is a SUBSTRING wall, and a fold does not
    # change that. `Doßiers-notes/` folds to `dossiers-notes`, which contains
    # `dossier`, so by the same contract that refuses `DOSSIER_notes.toml` it is
    # refused too. Recorded as a witness rather than left implicit, because the
    # width walk is what makes the substring case work at a non-`n` width.
    def test_a_widening_fold_inside_a_longer_component_is_still_the_substring_wall(self):
        d = os.path.join(self.repo, "notes")
        os.makedirs(os.path.join(d, "DOSSIERs-notes"))
        write(os.path.join(d, "DOSSIERs-notes", "s.toml"), self._decoy_state())
        p = os.path.join(d, "Doßiers-notes", "s.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        self.assertNotIn(self.CANARY, out + err)
        if self._one_file_under_two_spellings(d, "Straße853.tmp", "STRASSE853.tmp"):
            self.assertIn("REFUSED", err)
            self.assertEqual(rc, 2)

    # WITNESS — U+017F LATIN SMALL LETTER LONG S folds to `s`, so `ſheets` folds
    # to `sheets`. THE DECISION, taken by the contract and not by taste: this
    # guard's rule is that a place is behind a wall if either the name you gave
    # it or the name it really has is behind one, and a spelling that names the
    # SAME DIRECTORY as `sheets/` names that wall. So `/ſheets/` IS a wall
    # wherever the volume folds it onto `/sheets/`, and is not one where the
    # volume keeps them apart — the identical trade-off the ASCII case witness
    # makes, and it needs no new rule. This fold is width-preserving, so the
    # compare it defeats is not the width one; it is here to fix the decision in
    # a case rather than leave it to the next reader's judgement.
    def test_a_long_s_spelling_of_a_wall_directory_is_that_wall(self):
        self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        p = os.path.join(self.repo, "ſheets", "DECOY_STATE.toml")
        rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
        self.assertNotIn(self.CANARY, out + err)
        if self._one_file_under_two_spellings(self.repo, "ſheet853.tmp",
                                              "sheet853.tmp"):
            self.assertIn("REFUSED", err, "ſheets/ IS sheets/ on this volume")
            self.assertEqual(rc, 2)
        else:
            self.assertNotIn("REFUSED", err,
                             "ſheets/ is a different directory on this volume")

    # WITNESS — THE OTHER HALF, and the half a widening cure would fail. Folding
    # the whole path and refusing on a fold match ALONE would refuse these: they
    # carry the same exotic characters and name no wall at all. A wall may only
    # ever be strengthened, but it may not be widened onto paths no wall covers.
    def test_a_fold_that_names_no_wall_is_not_refused(self):
        for rel in ("Straße853/STATE.toml", "ſheetmusic/STATE.toml",
                    "spreadsheets/STATE.toml", "İdir/plain/STATE.toml"):
            p = self.put(rel, read(self.statefile))
            rc, out, err = self.run_tool("status", "--repo", self.repo, "--state", p)
            self.assertNotIn("REFUSED", err, rel)
            self.assertEqual(rc, 0, rel)

    # ── THE TWO WALLED WRITES THAT `--state` NEVER GUARDED ─────────────────
    # `--repo` steers what `--state` defaults to. `pause --repo <a clone behind a
    # wall>` appended a handoff entry INSIDE the wall and rewrote that clone's
    # own `session/STATE.toml`, both at exit 0, while `status` and `verify`
    # refused the very same flag — and `status` refused it only incidentally,
    # through a file it happens to open, so a clone without that file was read
    # and echoed back too. One flag walled for two subcommands and open for a
    # third is not a wall. The founder's law is that the never-open set is never
    # opened, and `open(…, "a")` and `open(…, "w")` both open.

    def _clone_behind_a_wall(self, wall="sheets"):
        """A real, committed clone whose PARENT is a §2.2 wall, whose state file
        and handoff log carry nothing but the canary. Returns (spelling, path)."""
        clone = make_repo(os.path.join(self.tmp, wall), "platform")
        write(os.path.join(clone, "session", "STATE.toml"), self._decoy_state())
        write(os.path.join(clone, session.HANDOFF_LOG),
              "# HANDOFF LOG\n\n## 2026-09-01T09:00:00+0530 · x · pause\n\n- %s\n"
              % self.CANARY)
        git(clone, "add", "-A")
        git(clone, "commit", "-qm", "decoy")
        return clone

    def _spellings_of(self, clone):
        """The same clone under three names: the direct one, one whose WALL
        COMPONENT is a symlink, and the case variant — the last only where the
        volume folds case, because elsewhere it is a path that does not exist."""
        out = [("direct", clone)]
        real = os.path.join(self.tmp, "realsheets")
        os.makedirs(real)
        os.rename(clone, os.path.join(real, "platform"))
        os.makedirs(os.path.join(self.tmp, "wallsym"))
        os.symlink(real, os.path.join(self.tmp, "wallsym", "sheets"))
        os.symlink(os.path.join(real, "platform"), clone)
        out.append(("symlinked wall component",
                    os.path.join(self.tmp, "wallsym", "sheets", "platform")))
        if self._one_file_under_two_cases(self.tmp):
            out.append(("case variant", os.path.join(self.tmp, "SHEETS", "platform")))
        return out

    # WITNESS
    def test_pause_into_a_clone_behind_a_wall_appends_no_handoff_entry(self):
        clone = self._clone_behind_a_wall()
        log = os.path.join(clone, session.HANDOFF_LOG)
        for name, spelling in self._spellings_of(clone):
            before = read(log)
            rc, out, err = self.run_tool("pause", "--repo", spelling, "--note", "x",
                                         "--no-open-pr", "--harness", "aider")
            self.assertEqual(rc, 2, name)
            self.assertIn("REFUSED", err, name)
            self.assertNotIn(self.CANARY, out + err, name)
            self.assertEqual(read(log), before,
                             "it appended a handoff entry inside a §2.2 wall: " + name)

    # WITNESS — the second walled write, and the one the `--state` guard exists
    # for: `--in-flight … --kind landing` rewrites four values in the clone's own
    # state file. `--repo` reached it where `--state` could not have.
    def test_pause_into_a_clone_behind_a_wall_rewrites_no_state_file(self):
        clone = self._clone_behind_a_wall()
        state = os.path.join(clone, "session", "STATE.toml")
        for name, spelling in self._spellings_of(clone):
            before = read(state)
            rc, out, err = self.run_tool("pause", "--repo", spelling, "--note", "x",
                                         "--no-open-pr", "--harness", "aider",
                                         "--in-flight", "a landing", "--kind", "landing")
            self.assertEqual(rc, 2, name)
            self.assertIn("REFUSED", err, name)
            self.assertNotIn(self.CANARY, out + err, name)
            self.assertEqual(read(state), before,
                             "it rewrote a state file inside a §2.2 wall: " + name)

    # WITNESS — and the READ that came with it. `status --repo <a walled clone>`
    # was refused only because `verify_rows` opens `3_Engineering.md` and that
    # open is guarded; a clone WITHOUT that file was read, believed and echoed
    # back at exit 0. The guard now sits on the state path itself, so what the
    # clone happens to contain no longer decides whether the wall holds.
    def test_status_over_a_clone_behind_a_wall_echoes_nothing_from_it(self):
        clone = self._clone_behind_a_wall()
        for name, spelling in self._spellings_of(clone):
            rc, out, err = self.run_tool("status", "--repo", spelling)
            self.assertNotIn(self.CANARY, out + err,
                             "a clone behind a §2.2 wall was read and echoed: " + name)
            self.assertIn("REFUSED", err, name)
            self.assertEqual(rc, 2, name)

    # GUARD — the guard above may not reach a legitimate repository. The default
    # state path is now judged on EVERY run, so this is the case that would go
    # red if that judgement ever refused an ordinary tree.
    def test_the_default_state_path_of_an_ordinary_repository_still_resolves(self):
        for cmd in ("status", "verify", "doctor", "docket"):
            rc, out, err = self.run_tool(cmd, "--repo", self.repo)
            self.assertNotIn("REFUSED", err, cmd)

    # WITNESS — THE SHAPE THE STATE-PATH GUARD DOES NOT COVER, and the reason
    # the log's own guard is not redundant. Give a LEGITIMATE `--state` and a
    # walled `--repo` and the state path this program judges is clean, so the
    # judgement in `main()` passes — while `append_log` still joins the log onto
    # `w.repo` and writes it inside the wall. The guard has to sit on the write.
    def test_pause_appends_no_log_into_a_walled_repo_under_a_clean_state_override(self):
        clone = self._clone_behind_a_wall()
        log = os.path.join(clone, session.HANDOFF_LOG)
        clean = os.path.join(self.tmp, "elsewhere", "STATE.toml")
        os.makedirs(os.path.dirname(clean))
        write(clean, read(self.statefile))
        before = read(log)
        rc, out, err = self.run_tool("pause", "--repo", clone, "--state", clean,
                                     "--note", "x", "--no-open-pr", "--harness", "aider")
        self.assertEqual(rc, 2)
        self.assertIn("REFUSED", err)
        self.assertEqual(read(log), before,
                         "a clean --state let a walled --repo be appended to")
        self.assertEqual(read(clean), read(self.statefile),
                         "the legitimate state file was written after the refusal")

    # WITNESS — and the same for the state rewrite itself. `set_keys` is the one
    # function in this file that opens the state file for WRITING, and the suite
    # already drives it directly. A guard at the call site protects the call
    # sites that exist today; a guard in the function protects the ones a later
    # hand adds. It must refuse before the READ as well, because this function
    # reads the whole file before it rewrites four values of it.
    def test_the_narrow_state_rewrite_refuses_a_walled_path_before_it_reads_it(self):
        walled = self.put("sheets/DECOY_STATE.toml", self._decoy_state())
        before = read(walled)
        with self.assertRaises(RuntimeError) as caught:
            session.set_in_flight(walled, "landing", "x")
        self.assertIn("REFUSED", str(caught.exception))
        self.assertEqual(read(walled), before,
                         "the narrow rewrite wrote into a file behind a §2.2 wall")

    # WITNESS — THE PREMISE UNDER THE PRE-FILTER, PINNED ON THE INTERPRETER.
    # `_walled` skips a wall outright when `folded not in fold`, and that skip is
    # sound ONLY because `str.casefold` is COMPOSITIONAL over concatenation: fold
    # a path whole and you get exactly what folding its characters and joining
    # them gives. Nothing in this suite said so — `grep casefold` over the cases
    # returned zero lines before this one — and it is precisely the kind of
    # premise that changes underneath a program with no case going red. It is not
    # hypothetical that a fold acquires a context rule: `str.lower` ALREADY has
    # one, for final sigma, and a `str.lower` pre-filter would silently skip real
    # matches here. Pinned over the WHOLE population that can reach a wall,
    # derived from the wall constants themselves so it follows them if they move.
    def test_casefold_is_compositional_over_every_character_that_reaches_a_wall(self):
        walls = session.NEVER_OPEN + session.NEVER_OPEN_SUBSTR
        pieces = set()
        for w in walls:
            wf = w.casefold()
            for k in (1, 2, 3):          # no character in Unicode folds longer
                pieces.update(wf[i:i + k] for i in range(len(wf) - k + 1))
        subs = []                        # (character, wall, that wall spelled with it)
        for cp in range(0x30000):
            c = chr(cp)
            f = c.casefold()
            if f not in pieces:
                continue
            for w in walls:
                wf = w.casefold()
                i = wf.find(f)
                while i >= 0:            # EVERY site, not only the first
                    subs.append((c, w, w[:i] + c + w[i + len(f):]))
                    i = wf.find(f, i + 1)
        # A POPULATION THAT CANNOT BE NON-EMPTY PROVES NOTHING.
        self.assertGreater(len(subs), 100, "the substitute population is empty")
        chars = set(c for c, _, _ in subs)
        for c in ("ß", "ẞ", "ſ"):        # ß  ẞ  ſ
            self.assertIn(c, chars, "%r folds into a wall and must be in scope" % c)
        for c in ("İ", "ı"):                  # İ  ı
            self.assertNotIn(c, chars,
                             "%r folds into NO wall. It is a WIDTH trap for the "
                             "position walk, not an alphabet one for the pre-filter, "
                             "and saying so is the point of listing it here" % c)
        for _, w, spelling in subs:
            self.assertEqual(spelling.casefold(),
                             "".join(x.casefold() for x in spelling),
                             "casefold is NOT compositional over %r: the pre-filter's "
                             "skip is unsound and `_walled` must stop using it" % spelling)
            self.assertIn(w.casefold(), spelling.casefold(),
                          "the pre-filter would SKIP %r, which spells the wall %r"
                          % (spelling, w))
        # THE CONTROL, which is why this rule folds and does not lower. If these
        # ever pass, `str.lower` has changed — re-read the reasoning, do not
        # delete the case.
        self.assertTrue([s for _, w, s in subs if w.lower() not in s.lower()],
                        "str.lower used to miss these spellings")
        self.assertEqual("ΣΣ".lower(), "σς")     # final sigma
        self.assertNotEqual("ΣΣ".lower(),
                            "".join(x.lower() for x in "ΣΣ"))
        # AND ON THE TOOL, not only on the interpreter: a `str.lower` pre-filter
        # lets every one of these back through `guard_path`. Driven for the three
        # characters whose fold and lower actually differ, on every wall each of
        # them reaches and at every site, with the walled file created for real.
        # Volume-conditional both ways, like every case above it: refuse where the
        # two spellings are one file, allow where they are two.
        for c, w, spelling in sorted(set(s for s in subs if s[0].casefold() != s[0].lower())):
            real = self.repo + (w if w.startswith("/") else "/" + w) + "leaf.toml"
            alt = self.repo + (spelling if spelling.startswith("/")
                               else "/" + spelling) + "leaf.toml"
            os.makedirs(os.path.dirname(real), exist_ok=True)
            write(real, self._decoy_state())
            one_file = os.path.exists(alt) and os.path.samefile(alt, real)
            try:
                session.guard_path(alt)
                refused = False
            except RuntimeError:
                refused = True
            self.assertEqual(refused, one_file,
                             "%r names %s file as %r, and the guard %s it"
                             % (alt, "the same" if one_file else "a different",
                                real, "refused" if refused else "allowed"))


class TestTheSelfTestDoesNotHideALiveFailure(RepoCase):
    """DEFECT 15. `verify --selftest` exited 0 over a genuinely red tree.

    Measured on a clone of `main` with the sealed path `.gitignore` deleted:
    plain `verify` exited 1 and reddened `FAIL SEALED`; `verify --selftest` on
    that same tree exited 0 and printed SELFTEST OK while carrying four FAIL
    lines. The mode whose only purpose is to prove this checker CAN fail was the
    mode that HID a live failure — against this campaign's own law, quoted in its
    own adapter at `session/harness/bare-terminal.md` trap 6: "A check that
    cannot fail is not a check, and a green produced by one is worse than a red."

    The fixture is RepoCase's throwaway repository, which carries none of the
    twelve sealed paths and is therefore red on its own, with no mutation
    needed."""

    # WITNESS — the crux: same tree, two invocations, one verdict.
    @unittest.skipUnless(HAVE_GIT, "the falsified repository needs git init")
    def test_selftest_over_a_red_tree_exits_one_exactly_as_verify_does(self):
        with quiet():
            plain = session.cmd_verify(self.world(), Args())
        with quiet() as buf:
            selftested = session.cmd_verify(self.world(), Args(selftest=True))
        text = unwrap(buf.getvalue())
        self.assertEqual(plain, 1, "the fixture must be red for this to prove anything")
        self.assertEqual(selftested, plain,
                         "--selftest reported a different verdict for the same tree")
        self.assertIn("SELFTEST OK", text,
                      "both falsifications must still run, and still pass")
        self.assertIn("AND THE TREE IS RED ANYWAY", text)

    # WITNESS — the same for a caller reading the payload rather than the prose.
    @unittest.skipUnless(HAVE_GIT, "the falsified repository needs git init")
    def test_a_json_caller_gets_the_trees_verdict_too(self):
        with quiet() as buf:
            rc = session.cmd_verify(self.world(), Args(selftest=True, json=True))
        payload = json.loads(buf.getvalue())
        self.assertEqual(rc, 1)
        self.assertGreater(payload["selftest"]["base_bad"], 0)
        self.assertFalse([p for p in payload["selftest_predicates"] if not p["turned_red"]])

    # GUARD — the other side, and the one a cure of this shape most easily
    # breaks. BOTH of cmd_verify's inputs are stubbed here, deliberately: the
    # rows to all-green and the predicates to all-red. What is under test is
    # cmd_verify's VERDICT arithmetic, not verify_rows and not the falsified
    # repository — and `selftest_predicates` calls `verify_rows` itself, so
    # stubbing only the rows would break half (A) and prove the wrong thing.
    def test_a_tree_whose_rows_are_all_green_still_exits_zero(self):
        rows, preds = session.verify_rows, session.selftest_predicates
        session.verify_rows = lambda w: ([(True, "SEALED", "a"), (True, "PIN", "b")],
                                         [], [], None)
        session.selftest_predicates = lambda: [("SEALED loop.sh", True, "turned its row red")]
        try:
            with quiet() as buf:
                rc = session.cmd_verify(self.world(), Args(selftest=True))
        finally:
            session.verify_rows, session.selftest_predicates = rows, preds
        self.assertEqual(rc, 0)
        text = unwrap(buf.getvalue())
        self.assertIn("SELFTEST OK", text)
        self.assertNotIn("AND THE TREE IS RED ANYWAY", text)

    # GUARD — 2 still beats 1. A self-test that proved nothing is a BROKEN
    # INSTRUMENT whatever the tree says, and that refusal is untouched.
    @unittest.skipUnless(HAVE_GIT, "verify needs a git repository")
    def test_a_broken_selftest_still_outranks_a_red_tree(self):
        old = session.selftest_predicates
        session.selftest_predicates = lambda: [("SEALED loop.sh", False, "the row still reads PASS")]
        try:
            with quiet() as buf:
                rc = session.cmd_verify(self.world(), Args(selftest=True))
        finally:
            session.selftest_predicates = old
        self.assertEqual(rc, 2)
        self.assertIn("SELFTEST BROKEN", unwrap(buf.getvalue()))


# ── 8. THE PAUSE DID NOT TRAVEL (P21, cured by founder ruling 6 of 2026-09-12)

#: THE REPOSITORY'S OWN PERSON-DATA GUARD, at the path `pause` loads it from.
#: Copied into every throwaway repository below so these cases drive THE REAL
#: REGISTER — the one `test_fictional_register.py` scans the tree with and
#: `assert_no_person_data` screens prompts with. A stub here would prove only
#: that a stub agrees with itself, and the whole point of the ruling's last
#: clause is that the guard is the repository's and not the instrument's.
REAL_PII = os.path.join(_REPO, "packages", "spine", "pii.py")


def asm(*parts):
    """Join fragments so THIS source file carries no literal person-data. It is
    scanned by the repo-wide register guard like every other file in the tree;
    the value below is real-looking at run time and the source text is clean.
    The pattern is `test_pii.py`'s `_asm`, and it is here for its reason."""
    return "".join(parts)


#: A bare ten-digit run, outside the 555-01xx fiction band, starting [2-9] as the
#: founder's Q-39 ruling requires of a bare run. Assembled, never written.
PLANTED_RUN = asm("415", "867", "5309")


@unittest.skipUnless(HAVE_GIT, "git is not installed")
@unittest.skipUnless(os.path.isfile(REAL_PII), "packages/spine/pii.py is not in this tree")
class CheckpointCase(unittest.TestCase):
    """A throwaway repository WITH A LOCAL BARE REMOTE. Nothing here reaches the
    network: `origin` is a bare repository in the same temp directory, and `gh`
    is hidden so the tool takes its own documented escape (`--no-open-pr`) rather
    than shelling out — the same arrangement `TestPauseWithGhUnreachable` uses,
    and for the same reason.

    The repository carries `fix_plan.md`, a committed state file and the real
    `packages/spine/pii.py`, and it has `user.email` CONFIGURED: `git commit-tree`
    needs a committer identity like any commit, and this program will not invent
    one."""

    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.repo = make_repo(self.tmp)
        self.statefile = os.path.join(self.repo, "session", "STATE.toml")
        self.put("fix_plan.md", "# fix_plan\n\n## Now (top unchecked item = next pass's work)\n\n")
        self.put("packages/spine/pii.py", read(REAL_PII))
        git(self.repo, "config", "user.email", "t@example.edu")
        git(self.repo, "config", "user.name", "t")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "two")
        self.bare = os.path.join(self.tmp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", self.bare],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        # THE BARE REMOTE'S HEAD, SET EXPLICITLY, AND THIS COST A CI RUN. `git init
        # --bare` points HEAD at `init.defaultBranch`, which is UNSET on a fresh CI
        # runner and therefore `master`. The branch pushed here is `main`, so the
        # remote's HEAD named a ref that does not exist — and `git clone` of such a
        # remote checks NOTHING out. `second_clone()` then handed every case a clone
        # with an empty working tree. Green on a laptop whose git config says `main`,
        # RED on CI: `failures=2, errors=1` in shard 2 of 6, reproduced here exactly
        # with `GIT_CONFIG_KEY_0=init.defaultBranch GIT_CONFIG_VALUE_0=master`.
        # `symbolic-ref` rather than `init -b main`: it needs no git 2.28.
        subprocess.run(["git", "symbolic-ref", "HEAD", "refs/heads/main"], cwd=self.bare,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        git(self.repo, "remote", "add", "origin", self.bare)
        git(self.repo, "push", "-q", "origin", "main")
        self.restore = hide({"gh"})

    def tearDown(self):
        self.restore()
        shutil.rmtree(self.tmp, ignore_errors=True)

    def put(self, rel, text):
        fp = os.path.join(self.repo, rel)
        d = os.path.dirname(fp)
        if d and not os.path.isdir(d):
            os.makedirs(d)
        write(fp, text)
        return fp

    def world(self, repo=None):
        repo = repo or self.repo
        return session.World(repo, os.path.join(self.tmp, "work"),
                             os.path.join(repo, "session", "STATE.toml"))

    def pause(self, **kw):
        kw.setdefault("no_open_pr", True)
        kw.setdefault("harness", "codex")
        with quiet() as buf:
            rc = session.cmd_pause(self.world(), Args(**kw))
        return rc, unwrap(buf.getvalue())

    def dirty_pause(self, **kw):
        """A pause over all three files dirty — the state of a tree that actually
        needs to travel. `fix_plan.md` is an UNDECLARED dirty path, so this is the
        `--in-flight` shape the tool requires over one."""
        write(os.path.join(self.repo, "fix_plan.md"), "# fix_plan\n\nhalf a banner\n")
        kw.setdefault("in_flight", "a door is half-written")
        kw.setdefault("kind", "door")
        return self.pause(**kw)

    def refs(self, repo=None, where=None):
        rc = subprocess.run(["git", "for-each-ref", "--format=%(refname)",
                             session.CHECKPOINT_PREFIX],
                            cwd=where or repo or self.repo,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return [r for r in rc.stdout.decode().split("\n") if r.strip()]

    def show(self, ref, path, where=None):
        rc = subprocess.run(["git", "show", "%s:%s" % (ref, path)], cwd=where or self.repo,
                            stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return rc.returncode, rc.stdout.decode()

    def second_clone(self):
        """A clone of the SAME bare remote — the other machine, modelled by the
        only thing a test can model it with: a second working tree that shares
        nothing with the first but the remote."""
        other = os.path.join(self.tmp, "other")
        subprocess.run(["git", "clone", "-q", self.bare, other],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(["git", "-c", "user.email=t@example.edu", "-c", "user.name=t",
                        "config", "user.email", "t@example.edu"], cwd=other,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        return other


class TestThePauseTravels(CheckpointCase):
    """WITNESS for the whole landing. Measured before it:
    `evidence/verify/artifacts/continuity-pause-does-not-travel.txt` — after a
    faithful pause, `origin/main` carried 9 handoff entries and
    `[in_flight] status = "none"`, the working tree carried 11 and
    `status = "landing"`, and nothing had left the disk."""

    def test_the_pause_reaches_the_remote_on_a_checkpoint_ref(self):
        rc, _ = self.dirty_pause(note="what was done")
        self.assertEqual(rc, 0)
        name = session.checkpoint_name("codex")
        ref = session.CHECKPOINT_PREFIX + name
        self.assertEqual(self.refs(), [ref], "the local ref is the one the name derives")
        self.assertEqual(self.refs(where=self.bare), [ref], "and it is ON THE REMOTE")
        rc2, body = self.show(ref, session.HANDOFF_LOG, where=self.bare)
        self.assertEqual(rc2, 0)
        self.assertIn("what was done", body, "the note travelled, on the remote's own copy")

    def test_the_working_tree_copy_travels_and_not_HEADs(self):
        """The point of a checkpoint is the UNCOMMITTED state. A commit built from
        `HEAD`'s tree alone would push what already travelled."""
        before = read(os.path.join(self.repo, "fix_plan.md"))
        rc, _ = self.dirty_pause()
        self.assertEqual(rc, 0)
        ref = session.CHECKPOINT_PREFIX + session.checkpoint_name("codex")
        _, carried = self.show(ref, "fix_plan.md", where=self.bare)
        self.assertEqual(carried, read(os.path.join(self.repo, "fix_plan.md")))
        self.assertNotEqual(carried, before, "it carried HEAD's copy, not the dirty one")

    def test_HEAD_and_the_index_are_untouched_and_the_three_stay_dirty(self):
        """A pause must stay CHEAP. If it moved HEAD or staged anything, the next
        landing would gate a tree nobody meant to land, and the design comment
        above HANDOFF_LOG — every commit here costs a ten-minute gate — would be
        false in the file that carries it."""
        head = git(self.repo, "rev-parse", "HEAD").stdout.decode().strip()
        branch = git(self.repo, "branch", "--show-current").stdout.decode().strip()
        rc, _ = self.dirty_pause()
        self.assertEqual(rc, 0)
        self.assertEqual(git(self.repo, "rev-parse", "HEAD").stdout.decode().strip(), head)
        self.assertEqual(git(self.repo, "branch", "--show-current").stdout.decode().strip(),
                         branch)
        self.assertEqual(git(self.repo, "diff", "--cached", "--name-only").stdout.decode().strip(),
                         "", "nothing may be staged: the checkpoint uses a TEMPORARY index")
        porcelain = git(self.repo, "status", "--porcelain").stdout.decode()
        for path in session.checkpoint_paths(self.world()):
            self.assertIn(path, porcelain,
                          "%s must stay dirty so scripts/land.sh stages it into the next "
                          "landing exactly as it does today" % path)

    def test_the_ref_name_binds_one_harness_to_one_machine(self):
        """Two machines must never race on one ref, and the name is the only
        thing that can stop them."""
        a, b = session.checkpoint_name("codex"), session.checkpoint_name("claude-code")
        self.assertNotEqual(a, b)
        self.assertTrue(a.startswith("codex-") and b.startswith("claude-code-"))
        tail = session.checkpoint_slug(session.machine_name())
        self.assertTrue(a.endswith("-" + tail) and b.endswith("-" + tail),
                        "both end in this machine's own slug")
        self.assertEqual(session.checkpoint_slug("Claude Code / v2.1"), "claude-code-v2-1")
        self.assertEqual(session.checkpoint_slug(""), "unknown",
                         "a ref named for nothing is still a ref somebody has to read")
        for bad in ("..", "@{", "~", "^", ":", "?", "*", "[", "\\", " "):
            self.assertNotIn(bad, session.checkpoint_slug("a%sb" % bad))

    def test_a_second_pause_after_a_landing_still_travels(self):
        """MEASURED, and it is why the push is forced. A checkpoint is parented on
        HEAD, so the moment a landing moves HEAD the next checkpoint is not a
        descendant of the last and a plain push is refused non-fast-forward:
        `! [rejected] ... (non-fast-forward)`. Unforced, a checkpoint would travel
        until the first landing and then stop — the cured defect, in a costume."""
        rc, _ = self.dirty_pause(note="before the landing")
        self.assertEqual(rc, 0)
        first = self.show(session.CHECKPOINT_PREFIX + session.checkpoint_name("codex"),
                          session.HANDOFF_LOG, where=self.bare)[1]
        write(os.path.join(self.repo, "a.txt"), "a landing happened\n")
        git(self.repo, "add", "-A")
        git(self.repo, "commit", "-qm", "a landing")
        rc, body = self.dirty_pause(note="after the landing")
        self.assertEqual(rc, 0)
        self.assertNotIn("THE PUSH FAILED", body)
        carried = self.show(session.CHECKPOINT_PREFIX + session.checkpoint_name("codex"),
                            session.HANDOFF_LOG, where=self.bare)[1]
        self.assertIn("after the landing", carried)
        self.assertNotEqual(carried, first)


class TestThePersonDataGuardRunsOnTheEntryFirst(CheckpointCase):
    """The ruling's last clause: *"the person-data guard runs on the entry
    first."* A pause is free prose written by a hand in a hurry, and this landing
    is the first thing in this campaign that takes such prose OFF the machine
    without a gate in between."""

    # WITNESS — drive the register itself, so the case below is not resting on
    # this hand's belief about what the shared pattern matches.
    def test_the_repositorys_own_guard_reds_the_planted_run(self):
        kinds, why = session.person_data_kinds(self.repo, "call me on " + PLANTED_RUN)
        self.assertIsNone(why)
        self.assertEqual(kinds, ["phone"])
        clean, why = session.person_data_kinds(self.repo, "reach the RA at ra@example.edu")
        self.assertIsNone(why)
        self.assertEqual(clean, [], "the fictional register is not person-data")

    def test_a_planted_run_in_the_note_refuses_the_pause_and_pushes_nothing(self):
        rc, body = self.dirty_pause(note="reach the maker on " + PLANTED_RUN)
        self.assertEqual(rc, 1, "a refusal is exit 1, as every other pause refusal is")
        self.assertIn("CARRIES PERSON-DATA (phone)", body)
        self.assertIn("NOTHING WAS COMMITTED AND NOTHING WAS PUSHED", body)
        # DRIVEN, AND IT FAILED THE FIRST TIME. `pause` echoes back the entry it
        # wrote, so the refused value went to stdout four lines above a sentence
        # promising it would not — into a terminal, a nohup capture, or a gate log
        # that must itself pass the repo-wide register scan before it can land.
        self.assertNotIn(PLANTED_RUN, body,
                         "the kinds are named and the VALUE is not, ANYWHERE in the output: "
                         "printing it would commit the leak the refusal exists to prevent")
        self.assertEqual(self.refs(), [], "no local ref")
        self.assertEqual(self.refs(where=self.bare), [], "and nothing on the remote")

    def test_the_refused_entry_is_still_in_the_log_because_the_log_is_append_only(self):
        """The files are left on disk deliberately. `session/HANDOFF_LOG.md` is
        append-only — *"a log you may edit is a log you may not trust"* — so this
        program does not take a line back out of it. What is refused is the
        TRAVEL, and the refusal says to edit the entry by hand."""
        rc, body = self.dirty_pause(note="reach the maker on " + PLANTED_RUN)
        self.assertEqual(rc, 1)
        self.assertIn(PLANTED_RUN, read(os.path.join(self.repo, session.HANDOFF_LOG)))
        self.assertIn("EDIT THAT ENTRY BY HAND", body)

    def test_running_the_guard_leaves_no_trace_in_the_tree_it_screens(self):
        """DRIVEN, AND IT FAILED. Executing a module writes `__pycache__/*.pyc`
        beside it — inside the repository being measured — and the FIRST run of
        this suite refused the very next pause with
        `the tree is dirty: 1 path ... packages/spine/__pycache__/pii.cpython-314.pyc`.
        `.gitignore` hides that artefact in the real repository and would have
        hidden the defect with it; an instrument that dirties the tree it reads
        is not excused by a line in another file."""
        before = git(self.repo, "status", "--porcelain", "--untracked-files=all").stdout
        kinds, why = session.person_data_kinds(self.repo, "ordinary prose")
        self.assertEqual((kinds, why), ([], None))
        self.assertEqual(git(self.repo, "status", "--porcelain",
                             "--untracked-files=all").stdout, before)
        self.assertFalse(os.path.isdir(os.path.join(self.repo, "packages", "spine",
                                                    "__pycache__")))
        self.assertNotIn("_session_person_data_guard", sys.modules,
                         "and nothing else in this process sees a module under that name")
        rc, _ = self.pause(note="a second pause must not be refused by the first one's litter")
        self.assertEqual(rc, 0)

    def test_the_refused_value_is_absent_from_EVERY_path_including_json(self):
        """DRIVEN BY A CODE DOOR, AND IT FOUND THE SECOND HALF. The prose path was
        cured to withhold the entry and `--json` returned ABOVE that cure, printing
        `"entry": text` — so the value the guard had just reddened was withheld
        from a terminal and handed to every machine caller, in the one field a
        caller logs. Both paths are now one branch, and this case asserts the
        value by MEMBERSHIP on each: it is never printed, here or anywhere."""
        note = "reach the maker on " + PLANTED_RUN
        for as_json in (True, False):
            with quiet() as buf:
                rc = session.cmd_pause(self.world(), Args(no_open_pr=True, harness="codex",
                                                          in_flight="a door is half-written",
                                                          kind="door", note=note, json=as_json))
            out = buf.getvalue()
            self.assertEqual(rc, 1, "--json=%s must refuse" % as_json)
            # `assertFalse` ON A MEMBERSHIP, NOT `assertNotIn`: unittest echoes the
            # whole HAYSTACK in an assertNotIn failure, so the one case whose
            # subject is "this value must never be printed" would print it in its
            # own failure message — into a gate log that must itself pass the
            # repo-wide register scan. Driven: the first draft did exactly that.
            self.assertFalse(PLANTED_RUN in out,
                             "--json=%s emitted the refused value" % as_json)
            self.assertFalse(note in out,
                             "--json=%s emitted the note that carries it" % as_json)
        # and the JSON payload says the text was WITHHELD rather than leaving a null
        # for a caller to read as "there was no entry".
        with quiet() as buf:
            session.cmd_pause(self.world(), Args(no_open_pr=True, harness="codex",
                                                 in_flight="a door is half-written",
                                                 kind="door", note=note, json=True))
        payload = json.loads(buf.getvalue())
        self.assertIsNone(payload["entry"])
        self.assertIn("NOT emitted on any path", payload["entry_withheld"])
        self.assertEqual(payload["checkpoint"]["screened"], ["phone"])
        self.assertTrue(payload["recorded"], "the entry IS on disk; only the travel is refused")
        self.assertEqual(self.refs(where=self.bare), [], "and nothing reached the remote")

    def test_a_guard_that_cannot_be_run_pushes_nothing_and_is_not_a_refusal(self):
        """A MISSING TOOL MUST NEVER READ AS A CLEAN ANSWER — this file's own
        second law, the one the open-pull-request row cost a landing to learn. An
        unscreened entry is not pushed on an unknown. But the pause itself is
        unchanged from the day before this ref existed, so it is not a refusal."""
        os.remove(os.path.join(self.repo, session.PII_GUARD))
        rc, body = self.dirty_pause(note="ordinary prose")
        self.assertEqual(rc, 0, "the pause stands: the three files are on the tree")
        self.assertIn("THE PERSON-DATA GUARD COULD NOT BE RUN", body)
        self.assertIn("NOTHING WAS COMMITTED AND NOTHING WAS PUSHED", body)
        self.assertEqual(self.refs(), [])
        self.assertEqual(self.refs(where=self.bare), [])


class TestAFailedPushIsReportedAndTheLocalRefStands(CheckpointCase):
    def test_the_push_fails_loudly_and_the_pause_is_not_refused(self):
        """A remote that cannot be reached is a fact about the machine, not a
        finding about the repository — the same call `resume` makes about a clone
        it cannot write to. Reddening on it would be finding 5 in a new costume."""
        git(self.repo, "remote", "set-url", "origin",
            os.path.join(self.tmp, "no-such-remote.git"))
        rc, body = self.dirty_pause(note="the remote is gone")
        self.assertEqual(rc, 0)
        self.assertIn("THE PUSH FAILED", body)
        self.assertIn("This is NOT a refusal", body)
        self.assertIn("git push --force origin " + session.CHECKPOINT_PREFIX, body)
        self.assertEqual(self.refs(), [session.CHECKPOINT_PREFIX
                                       + session.checkpoint_name("codex")],
                         "the local ref stands, so the hand can push it by hand")


class TestTheOtherMachineIsWarnedAndNothingIsApplied(CheckpointCase):
    """The second half of the ruling: *"resume fetches those refs and warns when a
    newer checkpoint exists."*"""

    def paused_then_cloned(self, note="the pen went down here"):
        rc, _ = self.dirty_pause(note=note)
        self.assertEqual(rc, 0)
        return self.second_clone()

    def test_resume_on_a_second_clone_warns_with_the_entry_and_the_apply_command(self):
        other = self.paused_then_cloned()
        with quiet() as buf:
            rc = session.cmd_resume(self.world(other), Args(harness="claude-code"))
        body = unwrap(buf.getvalue())
        self.assertEqual(rc, 0)
        self.assertIn("A CHECKPOINT ON ORIGIN CARRIES A HANDOFF ENTRY THIS TREE HAS NEVER SEEN",
                      body)
        self.assertIn("origin/checkpoint/" + session.checkpoint_name("codex"), body)
        self.assertIn("the pen went down here", body,
                      "the entry is printed whole up to LOG_ENTRY_MAX_LINES; this "
                      "fixture is far under the cap, so `whole` is the right word HERE "
                      "and is not a claim that the printer is uncapped")
        self.assertIn("git checkout origin/checkpoint/%s -- fix_plan.md session/HANDOFF_LOG.md "
                      "session/STATE.toml" % session.checkpoint_name("codex"), body,
                      "the exact command, spelled out")

    def test_it_applies_nothing_by_itself(self):
        """Applying OVERWRITES three files in the reader's tree. That is a
        decision, and a decision taken by an instrument at a moment nobody was
        watching is what this whole program exists to remove."""
        other = self.paused_then_cloned()
        before = read(os.path.join(other, "fix_plan.md"))
        with quiet():
            session.cmd_resume(self.world(other), Args(harness="claude-code"))
        self.assertEqual(read(os.path.join(other, "fix_plan.md")), before)
        self.assertNotIn("half a banner", read(os.path.join(other, "fix_plan.md")))
        self.assertEqual(git(other, "diff", "--cached", "--name-only").stdout.decode().strip(), "")

    def test_the_warning_survives_the_resuming_clones_OWN_newer_entry(self):
        """THE EDGE THIS TEST EXISTS FOR, and the first draft of `checkpoint_view`
        failed it. `resume` writes an entry of its own BEFORE this renders, so the
        resuming tree's newest entry is always the resume happening right now and
        a clock comparison would go silent on every checkpoint on earth. Resuming
        twice is worse: the warning would appear once and then vanish while the
        checkpoint sat unapplied. So the question asked is membership — does this
        ref carry an entry I have not got — and the elapsed time is context beside
        it, never the test."""
        other = self.paused_then_cloned()
        for _ in range(2):
            with quiet() as buf:
                session.cmd_resume(self.world(other), Args(harness="claude-code"))
            body = unwrap(buf.getvalue())
            self.assertIn("A HANDOFF ENTRY THIS TREE HAS NEVER SEEN", body)
        newest = session.read_log(self.world(other))["entries"][-1]
        self.assertEqual(newest["type"], "resume",
                         "the resuming tree's own newest entry is NEWER than the checkpoint's, "
                         "and the warning fired anyway")

    def test_a_clone_that_HAS_the_entry_is_told_nothing_about_it(self):
        """Silence is the correct answer once the entry is here. A warning that
        fires when there is nothing to do is a warning that teaches its reader to
        skip it, which is `captures()`'s lesson one file over."""
        other = self.paused_then_cloned()
        subprocess.run(["git", "fetch", "-q", "origin",
                        "+%s*:refs/remotes/origin/checkpoint/*" % session.CHECKPOINT_PREFIX],
                       cwd=other, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        subprocess.run(["git", "checkout", "origin/checkpoint/" + session.checkpoint_name("codex"),
                        "--"] + session.checkpoint_paths(self.world(other)),
                       cwd=other, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        lines, payload = session.checkpoint_view(self.world(other))
        self.assertEqual(payload["unseen"], 0)
        self.assertEqual(lines, [], "nothing is printed when there is nothing to say")

    def test_no_checkpoint_at_all_is_silent_and_never_an_error(self):
        other = self.second_clone()
        lines, payload = session.checkpoint_view(self.world(other))
        self.assertEqual(payload["refs"], [])
        self.assertEqual(lines, [])
        with quiet() as buf:
            rc = session.cmd_status(self.world(other), Args())
        self.assertEqual(rc, 0)
        self.assertNotIn("CHECKPOINT", unwrap(buf.getvalue()))

    def test_a_clone_with_no_remote_says_so_and_is_not_an_error(self):
        """A failed fetch is REPORTED, never fatal. A clone with no remote is the
        commonest shape of that and it must not redden anything."""
        git(self.repo, "remote", "remove", "origin")
        refs, why = session.fetch_checkpoints(self.world())
        self.assertEqual(refs, [])
        self.assertIn("no remote named `origin`", why)
        with quiet() as buf:
            rc = session.cmd_status(self.world(), Args())
        self.assertEqual(rc, 0)
        self.assertIn("no remote named `origin`", unwrap(buf.getvalue()))

    def test_a_json_caller_gets_the_checkpoints_on_both_paths(self):
        """`resume --json` returns above `cmd_status`, and the one time a write
        lived on one branch of two this file recorded the cost. Both renderers
        carry the payload, from one function."""
        other = self.paused_then_cloned()
        with quiet() as buf:
            session.cmd_resume(self.world(other), Args(harness="claude-code", json=True))
        payload = json.loads(buf.getvalue())["checkpoints"]
        self.assertEqual(payload["unseen"], 1)
        self.assertEqual(payload["refs"][0]["seen_here"], False)
        self.assertIn("git checkout", payload["refs"][0]["apply"])
        with quiet() as buf:
            session.cmd_status(self.world(other), Args(json=True))
        self.assertEqual(json.loads(buf.getvalue())["checkpoints"]["unseen"], 1)

    def test_pause_json_carries_what_travelled_and_what_did_not(self):
        with quiet() as buf:
            rc = session.cmd_pause(self.world(), Args(no_open_pr=True, harness="codex",
                                                      note="x", json=True))
        self.assertEqual(rc, 0)
        cp = json.loads(buf.getvalue())["checkpoint"]
        self.assertEqual(cp["screened"], [])
        self.assertTrue(cp["pushed"])
        self.assertEqual(cp["paths"], session.checkpoint_paths(self.world()))
        self.assertIsNone(cp["refusal"])
        with quiet() as buf:
            rc = session.cmd_pause(self.world(), Args(no_open_pr=True, harness="codex",
                                                      note=PLANTED_RUN, json=True))
        self.assertEqual(rc, 1, "--json refuses with the same code the prose path does")
        self.assertEqual(json.loads(buf.getvalue())["checkpoint"]["screened"], ["phone"])


class TestTheCheckpointIsNotCanon(CheckpointCase):
    """Founder ruling 6: *"Canon and the gate untouched."* The instrument must say
    so in its own text — a reader who takes a checkpoint ref for a landing has
    been told something this campaign spent eight landings making true."""

    def test_the_instrument_says_a_checkpoint_is_not_canon_and_carries_no_verdict(self):
        with quiet() as buf:
            with self.assertRaises(SystemExit):
                session.main(["pause", "--help"])
        help_text = unwrap(buf.getvalue())
        self.assertIn("NOT CANON AND CARRIES NO VERDICT", help_text)
        self.assertIn("Nothing merges it", help_text)
        self.assertIn(session.CHECKPOINT_PREFIX + "<harness>-<machine>", help_text)
        self.assertIn("ONE REF PER HARNESS PER MACHINE", help_text)

    def test_the_warning_itself_repeats_it_where_a_hand_will_read_it(self):
        rc, _ = self.dirty_pause()
        self.assertEqual(rc, 0)
        other = self.second_clone()
        lines, _ = session.checkpoint_view(self.world(other))
        text = unwrap("\n".join(lines))
        self.assertIn("it is NOT canon, it carries no verdict, and nothing merges it", text)

    def test_no_checkpoint_ref_is_ever_main(self):
        """The one thing that must be impossible. Both sides of the refspec are
        spelled in full and both sit under the checkpoint prefix."""
        src = read(os.path.join(_TOOLS, "session.py")) if os.path.isfile(
            os.path.join(_TOOLS, "session.py")) else read(session.__file__)
        pushes = [l for l in src.split("\n") if '"push"' in l]
        self.assertTrue(pushes, "the push call must be findable")
        for line in pushes:
            self.assertNotIn("main", line)
        self.assertTrue(session.CHECKPOINT_PREFIX.startswith("refs/heads/checkpoint/"))
        # THE BASELINE IS READ BEFORE THE ACT, and the first version of this case
        # read it AFTER — so it compared the remote's `main` with itself and could
        # not fail. A code door falsified it by moving `origin/main` between the
        # two reads and it still passed. A measurement taken after the thing it
        # is measuring is not a measurement.
        main_before = subprocess.run(["git", "rev-parse", "main"], cwd=self.bare,
                                     stdout=subprocess.PIPE).stdout
        self.assertTrue(main_before.strip(), "the bare remote must carry a main to compare")
        rc, _ = self.dirty_pause()
        self.assertEqual(rc, 0)
        self.assertEqual(subprocess.run(["git", "rev-parse", "main"], cwd=self.bare,
                                        stdout=subprocess.PIPE).stdout, main_before,
                         "the pause moved the remote's main")
        for ref in self.refs(where=self.bare):
            self.assertTrue(ref.startswith(session.CHECKPOINT_PREFIX))


class TestTheWarningCountsWhatDoesNotTravel(CheckpointCase):
    """WHAT DOES NOT TRAVEL counts the changed paths the checkpoint this pause
    pushed does not carry. The checkpoint carries the three record files, so a
    second pause straight after the first, or a change to `fix_plan.md` alone,
    says nothing; when the push fails, what the checkpoint already on origin
    carries byte for byte is not counted and every other changed path is."""

    DIRTY = "the working tree is DIRTY — %d path(s) whose changes no pushed commit carries"

    def test_the_warning_counts_only_what_does_not_travel(self):
        rc, first = self.pause()
        self.assertEqual(rc, 0)
        self.assertNotIn("WHAT DOES NOT TRAVEL", first)
        rc, second = self.pause()
        self.assertEqual(rc, 0)
        self.assertNotIn("WHAT DOES NOT TRAVEL", second)
        self.put("fix_plan.md", "# fix_plan\n\nhalf a banner\n")
        rc, plan = self.pause(in_flight="a banner half-written", kind="door")
        self.assertEqual(rc, 0)
        self.assertNotIn("WHAT DOES NOT TRAVEL", plan)
        self.put("half-made.txt", "half\n")
        rc, third = self.pause(in_flight="a half-made file", kind="door")
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 1, third)
        self.assertIn("?? half-made.txt", third)      # named in the entry's `tree:` rows
        os.remove(os.path.join(self.repo, "half-made.txt"))
        git(self.repo, "checkout", "-q", "-b", "stranded")
        self.put("stranded.txt", "only here\n")
        git(self.repo, "add", "stranded.txt")
        git(self.repo, "commit", "-qm", "never pushed")
        git(self.repo, "checkout", "-q", "main")
        rc, fourth = self.pause(in_flight="a banner half-written", kind="door")
        self.assertEqual(rc, 0)
        self.assertIn("1 branch(es) carry commits no remote has (stranded)", fourth)
        self.assertNotIn("the working tree is DIRTY", fourth)
        # AN ORIGIN THAT REFUSES THE PUSH, after the pushes above: the log's new entry
        # and the re-changed `fix_plan.md` count; the state file, byte for byte what
        # the checkpoint already on origin holds, does not.
        self.put("fix_plan.md", "# fix_plan\n\ntwo thirds of a banner\n")
        hook = os.path.join(self.bare, "hooks", "pre-receive")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        rc, refused = self.pause(in_flight="a banner half-written", kind="door")
        self.assertEqual(rc, 0)
        self.assertIn("THE PUSH FAILED", refused)
        self.assertIn(self.DIRTY % 2, refused)
        self.assertIn("this pause pushed no checkpoint", refused)
        self.assertIn("the other machine receives none of that work", refused)
        # NO CHECKPOINT BUILT, after the pushes above (the guard cannot run): the
        # removed guard, the log's new entry and `fix_plan.md` count; the state file
        # does not.
        os.remove(os.path.join(self.repo, "packages", "spine", "pii.py"))
        rc, unbuilt = self.pause(in_flight="a banner half-written", kind="door")
        self.assertEqual(rc, 0)
        self.assertIn("THE PERSON-DATA GUARD COULD NOT BE RUN", unbuilt)
        self.assertIn(self.DIRTY % 3, unbuilt)

    def test_a_record_file_origin_never_held_is_counted(self):
        """A record file origin's checkpoint does not hold is counted, although it
        is untracked: `git diff` against the checkpoint reads through the index and
        calls such a file equal."""
        git(self.repo, "rm", "-q", "fix_plan.md")
        git(self.repo, "commit", "-qm", "no plan yet")
        git(self.repo, "push", "-q", "origin", "main")
        rc, _ = self.pause()
        self.assertEqual(rc, 0)
        self.put("fix_plan.md", "# fix_plan\n\nwritten after the last push\n")
        hook = os.path.join(self.bare, "hooks", "pre-receive")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        rc, refused = self.pause(in_flight="a plan begun offline", kind="door")
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 3, refused)

    def test_a_record_file_the_index_hides_is_counted(self):
        """A record file the index hides from `git status` (`--skip-worktree`) and
        whose bytes differ from what origin's checkpoint holds is counted."""
        rc, _ = self.pause()
        self.assertEqual(rc, 0)
        git(self.repo, "update-index", "--skip-worktree", "fix_plan.md")
        self.put("fix_plan.md", "# fix_plan\n\nchanged where the index cannot see\n")
        hook = os.path.join(self.bare, "hooks", "pre-receive")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        rc, refused = self.pause()
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 2, refused)

    def test_a_hidden_file_outside_the_record_is_counted(self):
        """A tracked file that is not a record file, hidden from `git status` by
        `--skip-worktree`, is counted when it is changed and again when it is
        deleted, if origin refuses the push."""
        rc, _ = self.pause()
        self.assertEqual(rc, 0)
        git(self.repo, "update-index", "--skip-worktree", "a.txt")
        self.put("a.txt", "changed where the index cannot see\n")
        hook = os.path.join(self.bare, "hooks", "pre-receive")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        rc, changed = self.pause()
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 2, changed)
        os.remove(os.path.join(self.repo, "a.txt"))
        rc, deleted = self.pause()
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 2, deleted)

    def test_a_sparse_checkout_is_not_a_deletion(self):
        """Paths a sparse checkout leaves out are skip-worktree and absent on
        purpose: a clean sparse checkout says nothing."""
        self.put("docs/far.md", "far\n")
        git(self.repo, "add", "docs/far.md")
        git(self.repo, "commit", "-qm", "a path to leave out")
        git(self.repo, "push", "-q", "origin", "main")
        git(self.repo, "sparse-checkout", "set", "--cone", "session", "packages", "tools")
        self.assertFalse(os.path.exists(os.path.join(self.repo, "docs", "far.md")))
        rc, out = self.pause()
        self.assertEqual(rc, 0)
        self.assertNotIn("WHAT DOES NOT TRAVEL", out)

    def test_a_refused_first_pause_counts_what_it_wrote(self):
        """The tree is read again after the pause writes: a first pause over a
        clean tree, refused by origin, has written the log and the state file, and
        neither travelled."""
        hook = os.path.join(self.bare, "hooks", "pre-receive")
        write(hook, "#!/bin/sh\nexit 1\n")
        os.chmod(hook, 0o755)
        rc, refused = self.pause()
        self.assertEqual(rc, 0)
        self.assertIn(self.DIRTY % 2, refused)


if __name__ == "__main__":
    print("tool       = %s" % session.__file__)
    print("REAL_STATE = %s" % (REAL_STATE or "NOT FOUND — the real-file comparison will skip"))
    print("tomllib    = %s" % ("present" if HAVE_TOMLLIB else
                               "ABSENT (Python %d.%d) — only one reader exists here"
                               % sys.version_info[:2]))
    print("git        = %s" % ("present" if HAVE_GIT else "ABSENT — the git cases will skip"))
    unittest.main(verbosity=2)
