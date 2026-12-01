#!/usr/bin/env python3
"""road/test_queue_chain.py: issue 435, part two, widened (the founder's answer 23: up to three changes tested at once,
each alone on exactly the commit it lands as). `decide.py group`, the binding of a merge group to one pull request, and
`decide.py plan --for road` on a group, each run as road.yml's tier job runs it: `python3 road/decide.py` in a checkout
of the group's base G (the programs are G's), with main's tip M fetched to refs/remotes/origin/main and the candidate C
fetched by id, from a fictional `file://` origin whose queue branches are GitHub's (refs/heads/gh-readonly-queue/main/
pr-<N>-<40 hex>). One table per decision (D1, D2, D3, D5 to D10 and the ways it can fail, F1 to F13), each row a state
and the line a person reads, written here and never read from road/decide.py; every table has a control that passes.
Every commit is built by git's plumbing (road/test_checks.py `plumb`), never through a work tree. Fictional data only
(repository `o/r`, pull requests #6 to #8, logins such as `the-maker`, emails at example.edu); no network, no database,
no wall clock. Nothing here asserts what GitHub does: what GitHub gives a run is the rehearsal's (GF1 to GF18).
    python3 road/test_queue_chain.py"""
import json, os, re, shutil, subprocess, sys, tempfile, types, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the fixtures, plumbing and the road's copy)

N = 7
MISSING = object()
TOOL = "".join(f"step {i} of the helper\n" for i in range(1, 21))
NOTES = "".join(f"line {i} of the notes\n" for i in range(1, 31))
_SETTINGS = ("The queue's settings are not what the road expects: report it on #435 with this run, and enqueue nothing "
             "until the settings are read back.")
_BINDING = ("this refusal is the road's binding, not a fault found in the change: do not enqueue again; report it on #435 "
            "with this run.")
# The words a person reads (charge, sections 5 and 8; version two, section 9), written here.
SAID = {
    "names": "The merge group names pull request #{n}.",
    "read_at": "Main's programs were read at {b}, the group's base.",
    "bound": "The candidate is pull request #{n}'s head {h}, merged onto the group's base {b}: the attack and the approval "
             "are read on {h}.",
    "branch": "Refused: the merge group's branch name does not name one pull request into main. The queue's branch names "
              "are GitHub's: report it on #435 with this run.",
    "unread": "GitHub's record of pull request #{n} could not be read: nothing about the change was judged, and enqueuing "
              "it again is fine.",
    "other": "Refused: the merge group names pull request #{n} but GitHub's record is of #{m}. Report it on #435 with this "
             "run; do not enqueue again.",
    "closed": "Refused: pull request #{n} is not open into main. The queue has dropped it. If it was closed, reopen it; if "
              "its base branch was changed, change it back to main; then enqueue it again, only if it should land into main.",
    "draft": "Refused: pull request #{n} is a draft, so it is not ready to land. If it is still in the queue, remove it; "
             "when it is ready, mark it ready for review and enqueue it again once its checks pass.",
    "draft_unread": "Refused: GitHub's record of pull request #{n} does not say whether it is a draft: the group was not "
                    "judged. Report it on #435 with this run.",
    "head": "Refused: GitHub's record of pull request #{n} names no head commit the road can read. Report it on #435 with "
            "this run.",
    "author": "Refused: pull request #{n}'s author is not a GitHub login the road can read. Report it on #435 with this run.",
    "programs": "Refused: the road's programs were read at {p}, not at the merge group's base {b}. The workflow is not what "
                "the road expects: report it on #435 with this run; do not enqueue again.",
    "nomain": "Refused: this job's fetch of main gave no main, so the merge group's base {b} was not compared with main's "
              "tip: nothing about the change was judged. Report it on #435 with this run.",
    "parents": "Refused: the candidate has {p} parents; a group holds one pull request, squashed onto its base. " + _SETTINGS,
    "parent": "Refused: the candidate's parent {p} is not the merge group's base {b}; a group holds one pull request, "
              "squashed onto its base. " + _SETTINGS,
    "chain": "Refused: the merge group's base {b} is neither main's tip {m} as this job fetched it nor at most two commits "
             "ahead of it, each with one parent. If main moved outside the queue after the group was built, GitHub is "
             "expected to build the group again on the new tip: if the pull request does not reappear in the queue, "
             "enqueue it again. Otherwise the queue's settings are not what the road expects: report it on #435 with this "
             "run, and enqueue nothing until the settings are read back.",
    "ahead": "Refused: pull request #{n}'s group is built on an entry ahead of it in the queue that has not landed and "
             "changes the road (`{c}`: {paths}): each is a path main's map, read at main's tip, asks an approval for, names "
             "by no rule, or cannot judge, and a group is judged only on a base where every such path is main's. Remove it "
             "from the queue if it is still there, and enqueue it again once that entry has landed or has left the "
             "queue.",
    "uncomputed": "Refused: what pull request #{n}'s group would land could not be computed ({why}): nothing about the "
                  "change was judged. Report it on #435 with this run.",
    "fetch": "Refused: pull request #{n}'s head {h}, as GitHub's record names it, could not be fetched by its id: nothing "
             "about the change was judged. Report it on #435 with this run, and enqueue the pull request again only once "
             "that fetch is understood.",
    "merge": "Refused: pull request #{n}'s head {h} does not merge onto the group's base {b} by git's own merge, though "
             "GitHub built a candidate. If the pull request was pushed after it entered the queue, that push removed it: "
             "resolve the conflict with main, and enqueue it again once its checks pass on the new head. If it was not "
             "pushed, " + _BINDING,
    "tree": "Refused: the candidate is not pull request #{n}'s current head {h} merged onto the group's base {b}: its tree "
            "differs. If the pull request was pushed after it entered the queue, that push removed it: enqueue it again "
            "once its checks pass on the new head. If it was not pushed, " + _BINDING,
    "outside": "Refused: what this group lands changes `{k}` path(s) that pull request #{n}'s own files do not name: "
               "{paths}. Main, or a pull request ahead of it in the queue, moved, renamed or deleted a file after its "
               "branch was cut. Remove it from the queue if it is still there, bring its branch up to date with main, and "
               "enqueue it again once its checks pass on the new head.",
    "two_bases": "Refused: pull request #{n}'s head and the group's base `{b}` have more than one merge base, so its own "
                 "files are not one list. Bring its branch up to date with main, and enqueue it again once its checks pass.",
    "landing": "What lands: pull request #{n}'s head `{h}` merged onto the group's base `{b}` is the candidate `{c}`, tree "
               "`{t}` (git `{version}`); {where}",
    "tip": "`{b}` is main's tip.",
    "entries": "`{b}` is {k} entr{y} ahead of main's tip `{m}` ({ids}, from main's tip outward), none of which changes the "
               "road.",
    "founder": "`founder`: GitHub's code-owner rule read this pull request's own files when it entered the queue, and the "
               "binding checked that this group changes only those paths; nothing here reads whether he approved. "
               "`approval` is asked by the `approval` job: an approver's status on the head commit (APPROVAL.md).",
    "mains_founder": "`founder` is asked by GitHub through the code-owner file, not by a job; `approval` is asked by the "
                     "`approval` job: an approver's status on the head commit (APPROVAL.md).",
}
REFUSALS = ("Refused:", "GitHub's record")
# D3 BY CLASS (round two, line A's first finding: a workflow whose name a founder's glob also matches was let through).
# Which paths an entry ahead may not change is derived in road/decide.py from what main's map asks of each path, never
# from a list of classes. Here each class the map declares is decided, one row each: does an entry ahead that adds one
# path of it refuse the group behind? The classes are read (road/tier.py's NEEDS, the table the map's header names, and
# every class a rule of main's map uses), never retyped: a class added later fails the table until its row is decided.
DECIDED = {  # class -> refused, with the reason
    "WALL-FOUNDER": True,  # asks for the founder: his own paths, and a workflow named like one of them
    "WALL-LAW": True,      # asks for the founder: the law, the entry files, who approves
    "WALL-RULE": True,     # asks for the founder: the programs, the map, every workflow
    "WALL-CHECKS": True,   # asks an approver: the other checks
    "WALL-WORDS": True,    # asks an approver: his words as implemented
    "FLOOR-TEST": True,    # asks an approver: the floors' own probes
    "UNKNOWN": True,       # no rule of main's map names it, so the map cannot say what it is
    "FLOOR": False,        # the suite and an attack, run on the candidate that lands: nothing a later group is judged by
    "PRODUCT": False,
    "TEST": False,
    "INSTRUMENT": False,
    "PROSE": False,
    "TOOL": False,
}
UNNAMED = "unnamed-by-the-map/x.bin"  # the path of the row of no rule (checked to be one, never assumed)


def drop_road_rules(text):
    """An entry ahead's road/path_map.toml that drops every rule for road/ (its own included): under it, road/ is a
    path no rule names (UNKNOWN)."""
    kept = [l for l in text.split("\n") if not re.match(r'\s*\{ glob = "road/', l)]
    assert len(kept) < len(text.split("\n"))
    return "\n".join(kept)


class Chain(T.Tmp):
    """A fictional main (the start, the road's programs with a reviewer and an approver named, then main moves), pull
    request #7's head cut before main moved, and `bind` running the binding as the tier job does."""

    def setUp(self):
        super().setUp()
        self.work = os.path.join(self.dir, "work")
        os.makedirs(self.work); T.git(self.work, "init", "-q", "-b", "main")
        start = T.commit(self.work, "the start", **{"README.md": "a\n", "packages/spine/x.py": "1\n", "tools/x.py": TOOL,
                                                    "road/notes.md": NOTES, "docs/f/a.md": "a\n"})
        road = T.road_copy(os.path.join(self.dir, "copy"), start)
        T.put(road, "attack_identity.toml", T.IDENTITIES["named"][0])
        T.put(road, "approval_identity.toml", T.IDENTITIES["named"][1])
        for name in os.listdir(road):
            shutil.copy(os.path.join(road, name), os.path.join(self.work, "road", name))
        self.cut = T.commit(self.work, "the road (#1)")
        self.m0 = T.commit(self.work, "main moves after the cut (#2)", **{"docs/a.md": "a\n"})
        with open(os.path.join(road, "path_map.toml"), encoding="utf-8") as fh:
            self.map_text = fh.read()

    # -- the states ------------------------------------------------------------------------------------------------
    def plumbed(self, parent, files, message="a commit", *more):
        made = T.plumb(self.work, parent, files, message)
        if more:  # more parents: the same tree, the parents in order
            tree = T.git(self.work, "rev-parse", made + "^{tree}")
            made = T.git(self.work, "commit-tree", tree, *[x for p in (parent, *more) for x in ("-p", p)], "-m", message)
        return made

    def head(self, files=None, parent=None, n=N):
        """Pull request n's head, cut from `parent` (main's commit with the road), kept at refs/pull/n/head."""
        made = self.plumbed(parent or self.cut, files or {"packages/spine/x.py": "2\n"}, "the change")
        T.git(self.work, "update-ref", f"refs/pull/{n}/head", made)
        return made

    def squash(self, base, head, *more):
        """GitHub's candidate as the rehearsal is to prove it (GF3): the head's change merged onto `base`, one new commit
        whose only parent is `base` (and `more`, for the states that are not GitHub's)."""
        tree = T.git(self.work, "merge-tree", "--write-tree", base, head).split("\n")[0]
        return T.git(self.work, "commit-tree", tree, "-p", base, *[x for p in more for x in ("-p", p)], "-m", f"the change (#{N})")

    def queue(self, base, cand, n=N):
        """The candidate at its queue branch, as GitHub keeps it (GF1). -> the branch name."""
        ref = f"refs/heads/gh-readonly-queue/main/pr-{n}-{base}"
        T.git(self.work, "update-ref", ref, cand)
        return ref

    def ahead(self, parent, files, n=6):
        """An entry ahead of #7, not landed: its candidate, one commit on `parent`, on its own queue branch."""
        made = self.plumbed(parent, files, f"another change (#{n})")
        self.queue(parent, made, n)
        return made

    def main_at(self, commit):
        T.git(self.work, "update-ref", "refs/heads/main", commit)
        return commit

    def record(self, sha, **over):
        pull = {"number": N, "state": "open", "draft": False, "base": {"ref": "main"}, "head": {"sha": sha},
                "user": {"login": "the-maker"}}
        pull.update(over)
        return {k: v for k, v in pull.items() if v is not MISSING}

    # -- the run ---------------------------------------------------------------------------------------------------
    def checkout(self, at):
        """The tier job's checkout at `at`: the whole history without contents, then its fetch step (the change by id,
        and main's tip to refs/remotes/origin/main)."""
        origin = os.path.join(tempfile.mkdtemp(dir=self.dir), "origin.git")
        T.git(self.dir, "clone", "-q", "--mirror", self.work, origin)
        T.git(origin, "config", "uploadpack.allowFilter", "true"); T.git(origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        here = os.path.join(tempfile.mkdtemp(dir=self.dir), "clone")
        T.git(self.dir, "clone", "-q", "--no-checkout", "--filter=blob:none", "file://" + origin, here)
        T.git(here, "-c", "core.ignorecase=false", "checkout", "-q", "--detach", at)
        return here

    def bind(self, base, cand, pull=None, ref=None, at=None, nomain=False, env=None, n=N):
        """`python3 road/decide.py group` as road.yml's tier job runs it, in a checkout of `at` (the base by default).
        pull: GitHub's record (None: the read failed and left no file). -> SimpleNamespace(code, lines, out, here, err)"""
        here = self.checkout(at or base)
        if nomain:
            T.git(here, "update-ref", "-d", "refs/remotes/origin/main")
        temp = tempfile.mkdtemp(dir=self.dir)
        path = os.path.join(temp, "pull.json")
        if pull is not None:
            T.put(temp, "pull.json", json.dumps(pull))
        out = T.put(temp, "out")
        done = subprocess.run([sys.executable, os.path.join("road", "decide.py"), "group", "--ref",
                               self.queue(base, cand, n) if ref is None else ref, "--pull", path, "--base", base, "--head", cand],
                              cwd=here, capture_output=True, text=True,
                              env=dict(T.own_env(), GITHUB_OUTPUT=out, RUNNER_TEMP=temp, **(env or {})))
        with open(out, encoding="utf-8") as fh:
            written = dict(l.split("=", 1) for l in fh.read().splitlines())
        return types.SimpleNamespace(code=done.returncode, lines=done.stdout.splitlines(), out=written, here=here, err=done.stderr)

    def refused(self, r, key, **values):
        """Exit 1 with exactly that one routine line, and no head or author written."""
        line = SAID[key].format(n=N, **values)
        self.assertEqual((r.code, r.lines, r.out), (1, [line], {}), r.err)

    def passes(self, r, head, base, cand, ahead=(), m=None):
        """Exit 0; head and author written; the landing line names git's own answers in the checkout (F9)."""
        self.assertEqual(r.code, 0, "\n".join(r.lines) + r.err)
        self.assertEqual(r.out, {"head": head, "author": "the-maker"})
        here = lambda *a: T.git(r.here, *a)  # noqa: E731  (git's answers, in the tier's checkout)
        self.assertEqual(here("rev-parse", "HEAD"), base)
        tip = here("rev-parse", "refs/remotes/origin/main")
        where = (SAID["tip"].format(b=base) if not ahead else
                 SAID["entries"].format(b=base, k=len(ahead), y="y" if len(ahead) == 1 else "ies", m=tip,
                                        ids=", ".join(f"`{c}`" for c in ahead)))
        landing = SAID["landing"].format(n=N, h=head, b=base, c=cand, t=here("rev-parse", cand + "^{tree}"),
                                         version=here("--version").split(" ", 2)[2], where=where)
        self.assertEqual(r.lines, [SAID["names"].format(n=N), SAID["read_at"].format(b=base),
                                   SAID["bound"].format(n=N, h=head, b=base), landing])
        self.assertEqual(tip, m or tip)


class TheBinding(Chain):
    def test_DEPTH_is_the_build_concurrency_less_one(self):
        self.assertEqual(T.decide.DEPTH, 2)

    def test_D1_a_group_holds_one_pull_request_squashed_onto_its_base(self):
        head = self.head()
        child = self.plumbed(self.m0, {"docs/c.md": "c\n"}, "a commit of no queue")
        rows = (("the control", lambda: self.squash(self.m0, head), None),
                ("two parents", lambda: self.squash(self.m0, head, head), ("parents", {"p": 2})),
                ("three parents", lambda: self.squash(self.m0, head, head, self.cut), ("parents", {"p": 3})),
                ("a parent other than the base", lambda: self.squash(self.cut, head), ("parent", {"p": self.cut, "b": self.m0})),
                ("a parent that descends from the base (F5)", lambda: self.squash(child, head), ("parent", {"p": child, "b": self.m0})))
        for name, build, want in rows:
            with self.subTest(name):
                cand = build()
                r = self.bind(self.m0, cand, self.record(head))
                if want:
                    self.refused(r, want[0], **want[1])
                else:
                    self.passes(r, head, self.m0, cand)

    def test_D2_the_base_is_mains_tip_or_one_or_two_single_parent_commits_ahead_of_it(self):
        head, m = self.head(), self.m0
        a1 = self.ahead(m, {"docs/b.md": "b\n"}, 5)
        a2 = self.ahead(a1, {"docs/c.md": "c\n"}, 6)
        a3 = self.ahead(a2, {"docs/d.md": "d\n"}, 8)
        sibling = self.plumbed(m, {"docs/s.md": "s\n"}, "a sibling")
        merged = self.plumbed(m, {"docs/s.md": "s\n", "docs/b.md": "b\n"}, "merges main and a sibling", sibling)
        off = self.plumbed(self.cut, {"docs/o.md": "o\n"}, "off main's line")
        on_two = self.ahead(merged, {"docs/c.md": "c\n"}, 6)
        moved = self.plumbed(m, {"docs/m.md": "m\n"}, "main moves outside the queue (#9)")
        self.assertEqual(T.git(self.work, "rev-list", "--count", f"{m}..{merged}"), "2")  # F5: a count would read 2
        rows = (("the base is main's tip", m, m, ()),
                ("one entry ahead", a1, m, (a1,)),
                ("two entries ahead", a2, m, (a1, a2)),
                ("three deep", a3, m, None),
                ("the base behind main's tip (F1)", m, moved, None),
                ("the base off main's line", off, m, None),
                ("a link with two parents, its count 2 (F5)", merged, m, None),
                ("a link with two parents at the far link", on_two, m, None))
        for name, base, tip, ahead in rows:
            with self.subTest(name):
                self.main_at(tip)
                cand = self.squash(base, head)
                r = self.bind(base, cand, self.record(head))
                if ahead is None:
                    self.refused(r, "chain", b=base, m=tip)
                else:
                    self.passes(r, head, base, cand, ahead, m=tip)
        self.main_at(m)

    def test_D3_an_entry_ahead_that_changes_the_road_is_refused_at_the_near_and_the_far_link(self):
        head, m = self.head(), self.m0
        gone = {"road/notes.md": None, "docs/notes.md": NOTES}
        rows = (("road/notes.md", {"road/notes.md": NOTES + "x\n"}, ["road/notes.md"]),
                ("the law's identity file", {"road/attack_identity.toml": T.IDENTITIES["unbound"][0]}, ["road/attack_identity.toml"]),
                ("the map", {"road/path_map.toml": self.map_text + "\n"}, ["road/path_map.toml"]),
                ("road/suite.py", {"road/suite.py": "x\n"}, ["road/suite.py"]),
                ("road/suite_weights.tsv", {"road/suite_weights.tsv": "x\n"}, ["road/suite_weights.tsv"]),
                ("road.yml", {".github/workflows/road.yml": "name: road\n"}, [".github/workflows/road.yml"]),
                ("road.yml's copy, as the founder pastes it", {"road/proposed-road.yml.txt": "name: road\n"},
                 ["road/proposed-road.yml.txt"]),
                ("a new workflow", {".github/workflows/x.yml": "name: x\n"}, [".github/workflows/x.yml"]),
                ("a check of .github/", {".github/rehearsal/x.md": "x\n"}, [".github/rehearsal/x.md"]),
                ("a .gitattributes", {"docs/.gitattributes": "* -text\n"}, ["docs/.gitattributes"]),
                ("a twin of road/", {"Road/x.py": "x\n"}, ["Road/x.py"]),
                ("a rename out of road/", gone, ["road/notes.md"]),
                ("a name the map cannot judge", {"docs/y\u1c89.md": "y\n"}, None),
                ("a name an author chose, printed through shown", {"road/a`b|c.md": "x\n"}, ["road/a\\x60b\\x7cc.md"]),
                ("the control", {"docs/b.md": "b\n"}, []))
        for name, files, named in rows:
            for at in ("near", "far"):
                with self.subTest(name, at=at):
                    other = {"docs/z.md": at + "\n"}
                    a1 = self.ahead(m, files if at == "far" else other, 5)
                    a2 = self.ahead(a1, other if at == "far" else files, 6)
                    cand = self.squash(a2, head)
                    r = self.bind(a2, cand, self.record(head))
                    culprit = a1 if at == "far" else a2
                    if named == []:
                        self.passes(r, head, a2, cand, (a1, a2))
                        continue
                    paths = "path 1 of 1 of that commit" if named is None else ", ".join(f"`{p}`" for p in named)
                    self.refused(r, "ahead", c=culprit, paths=paths)

    def written_ahead(self, klass, m):
        """-> (path, rule): the path of `klass` an entry ahead adds in DECIDED's table, read from main's map `m`: the first
        rule of the class whose glob, written out (`**/` as nothing, any other wildcard as `x`), is weighed as that
        class by that rule and is not on main yet; for the class of no rule, UNNAMED, once `measure` says so."""
        for r in m["rules"]:
            if r["class"] != klass:
                continue
            path = re.sub(r"\*\*/|\*\*|\*|\?", lambda w: "" if w.group() == "**/" else "x", r["glob"])
            on_main = subprocess.run(["git", "-C", self.work, "cat-file", "-e", f"{self.m0}:{path}"], capture_output=True)
            if T.tier.measure(path, m)[:2] == (klass, r) and on_main.returncode:
                return path, r
        self.assertEqual(T.tier.measure(UNNAMED, m)[:2], (klass, None), f"no path of {klass} is written out of main's map")
        return UNNAMED, None

    def test_D3_every_class_the_map_declares_has_a_decided_row_at_the_near_and_the_far_link(self):
        m = T.tier.load_map(os.path.join(self.work, "road", "path_map.toml"))  # main's map, as the binding reads it at M
        declared = set(T.tier.NEEDS) | {r["class"] for r in m["rules"]}
        self.assertEqual(set(DECIDED), declared, "every class the map declares has one decided row, and no row more")
        head = self.head()
        for klass in sorted(declared):
            path, rule = self.written_ahead(klass, m)
            for at in ("near", "far"):
                with self.subTest(klass, at=at):
                    other = {"docs/z.md": at + "\n"}
                    a1 = self.ahead(self.m0, {path: "x\n"} if at == "far" else other, 5)
                    a2 = self.ahead(a1, other if at == "far" else {path: "x\n"}, 6)
                    cand = self.squash(a2, head)
                    r = self.bind(a2, cand, self.record(head))
                    if not DECIDED[klass]:
                        self.passes(r, head, a2, cand, (a1, a2))
                        continue
                    named = f"`<founder's path: {T.scan.shown(rule['glob'])}>`" if klass == "WALL-FOUNDER" else f"`{path}`"
                    self.refused(r, "ahead", c=a1 if at == "far" else a2, paths=named)

    def test_F7_a_map_only_change_ahead_is_classed_by_mains_map(self):
        head, m = self.head(), self.m0
        a1 = self.ahead(m, {"road/path_map.toml": drop_road_rules(self.map_text), "road/notes.md": NOTES + "x\n"}, 6)
        cand = self.squash(a1, head)
        self.refused(self.bind(a1, cand, self.record(head)), "ahead", c=a1, paths="`road/notes.md`, `road/path_map.toml`")
        # round three (line A's gap A5): an entry ahead whose own map weighs road/** as PROSE, a class that asks nothing
        self.assertEqual(self.map_text.count("\nrules = [\n"), 1)
        prose = drop_road_rules(self.map_text).replace("\nrules = [\n", '\nrules = [\n  { glob = "road/**", class = "PROSE" },\n')
        weighed = T.tier.load_map(T.put(self.dir, "prose-map.toml", prose))
        self.assertEqual(T.tier.classify("road/notes.md", weighed)[0], "PROSE")  # under its own map, road/ asks nothing
        a1 = self.ahead(m, {"road/path_map.toml": prose, "road/notes.md": NOTES + "y\n"}, 6)
        cand = self.squash(a1, head)
        self.refused(self.bind(a1, cand, self.record(head)), "ahead", c=a1, paths="`road/notes.md`, `road/path_map.toml`")
        control = self.ahead(m, {"docs/b.md": "b\n"}, 6)                       # the control: a document ahead passes
        cand = self.squash(control, head)
        self.passes(self.bind(control, cand, self.record(head)), head, control, cand, (control,))

    def test_B1_the_queues_branch_name_names_one_pull_request_into_main(self):
        head = self.head()
        cand = self.squash(self.m0, head)
        good = f"gh-readonly-queue/main/pr-{N}-{self.m0}"
        rows = (("the control", good, None), ("with refs/heads/", "refs/heads/" + good, None),
                ("a leading zero", good.replace(f"pr-{N}-", f"pr-0{N}-"), "branch"),
                ("into another branch", good.replace("/main/", "/release/"), "branch"),
                ("39 hex", good[:-1], "branch"), ("41 hex", good + "0", "branch"), ("upper case", good.upper(), "branch"),
                ("another prefix", "x/" + good, "branch"), ("a line feed", good + "\n", "branch"), ("empty", "", "branch"))
        for name, ref, want in rows:
            with self.subTest(name):
                r = self.bind(self.m0, cand, self.record(head), ref=ref)
                if want:
                    self.refused(r, want)
                else:
                    self.passes(r, head, self.m0, cand)
        r = self.bind(self.m0, cand, self.record(head), ref=good.replace(f"pr-{N}-", "pr-8-"))  # the record is of #7
        self.assertEqual((r.code, r.lines, r.out), (1, [SAID["other"].format(n=8, m=N)], {}), r.err)

    def test_D5_the_record_open_into_main_not_a_draft_a_head_and_a_login(self):
        head = self.head()
        cand = self.squash(self.m0, head)
        rows = (("the control", {}, None),
                ("another pull request", {"number": 8}, ("other", {"m": 8})),
                ("its number as text", {"number": str(N)}, ("other", {"m": f'"{N}"'})),
                ("closed", {"state": "closed"}, ("closed", {})),
                ("into another branch", {"base": {"ref": "release"}}, ("closed", {})),
                ("a draft", {"draft": True}, ("draft", {})),
                ("draft missing", {"draft": MISSING}, ("draft_unread", {})),
                ("draft as text", {"draft": "false"}, ("draft_unread", {})),
                ("draft as 0", {"draft": 0}, ("draft_unread", {})),
                ("draft null", {"draft": None}, ("draft_unread", {})),
                ("head missing", {"head": MISSING}, ("head", {})),
                ("head of 39 hex", {"head": {"sha": head[:39]}}, ("head", {})),
                ("login missing", {"user": MISSING}, ("author", {})),
                ("a login with a space", {"user": {"login": "the maker"}}, ("author", {})))
        for name, over, want in rows:
            with self.subTest(name):
                r = self.bind(self.m0, cand, self.record(head, **over))
                if want:
                    self.refused(r, want[0], **want[1])
                else:
                    self.passes(r, head, self.m0, cand)

    def test_F10_a_missing_value_refuses_or_fails_the_job_and_writes_no_head(self):
        head = self.head()
        cand = self.squash(self.m0, head)
        self.refused(self.bind(self.m0, cand, None), "unread")                 # no pull.json
        self.refused(self.bind(self.m0, cand, self.record(head), nomain=True), "nomain", b=self.m0)
        here, pull = self.checkout(self.m0), T.put(self.dir, "pull.json", json.dumps(self.record(head)))
        for base, c in (("", cand), (self.m0, ""), (self.m0[:39], cand)):     # an argument that is not 40 hex
            done = subprocess.run([sys.executable, os.path.join("road", "decide.py"), "group", "--ref", self.queue(self.m0, cand),
                                   "--pull", pull, "--base", base, "--head", c], cwd=here,
                                  capture_output=True, text=True, env=dict(T.own_env(), GITHUB_OUTPUT=T.put(self.dir, "o")))
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
            with open(os.path.join(self.dir, "o"), encoding="utf-8") as fh:
                self.assertEqual(fh.read(), "")
        lost = "e" * 40                                                         # C not in the checkout
        r = self.bind(self.m0, lost, self.record(head), ref=f"refs/heads/gh-readonly-queue/main/pr-{N}-{self.m0}")
        self.assertEqual((r.code, r.out), (2, {}), r.err)
        for argv in (["attack", "--attack", "true", "--after", "false", "--head", ""],              # the tier's head empty
                     ["approval", "--approval", "true", "--head", ""]):
            statuses = T.put(self.dir, "s.json", "[]")
            done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), *argv, "--statuses", statuses,
                                   "--author", "the-maker", "--event", "merge_group"], capture_output=True, text=True, env=T.own_env())
            self.assertEqual(done.returncode, 2, done.stdout + done.stderr)

    def test_F10_mains_map_unreadable_is_the_could_not_compute_line_naming_only_the_command(self):
        head = self.head()
        tip = self.main_at(self.plumbed(self.m0, {"road/path_map.toml": None}, "main without a map"))
        a1 = self.ahead(tip, {"docs/b.md": "b\n"}, 6)
        cand = self.squash(a1, head)
        self.refused(self.bind(a1, cand, self.record(head)), "uncomputed", why="`show` exited `128`")
        self.main_at(self.m0)

    def test_D4_the_programs_are_read_at_the_groups_base(self):
        head = self.head()
        cand = self.squash(self.m0, head)
        self.refused(self.bind(self.m0, cand, self.record(head), at=self.cut), "programs", p=self.cut, b=self.m0)

    def test_D6_the_candidate_is_gits_own_merge_of_the_present_head(self):
        tip = self.main_at(self.plumbed(self.m0, {"README.md": "b\n"}, "main changes the line (#3)"))
        head = self.head({"README.md": "c\n", "packages/spine/x.py": "2\n"})
        by_hand = self.plumbed(tip, {"README.md": "b and c\n", "packages/spine/x.py": "2\n"}, "resolved by hand")
        self.refused(self.bind(tip, by_hand, self.record(head)), "merge", h=head, b=tip)
        self.main_at(self.m0)
        head = self.head()
        cand = self.squash(self.m0, head)
        pushed = self.head({"packages/spine/x.py": "3\n"})                      # F2: pushed after entry, another tree
        self.refused(self.bind(self.m0, cand, self.record(pushed)), "tree", h=pushed, b=self.m0)
        same = T.git(self.work, "commit-tree", head + "^{tree}", "-p", head, "-m", "pushed again, the same tree")
        T.git(self.work, "update-ref", f"refs/pull/{N}/head", same)              # F2: the same tree, a new commit
        self.passes(self.bind(self.m0, cand, self.record(same)), same, self.m0, cand)
        self.refused(self.bind(self.m0, cand, self.record("e" * 40)), "fetch", h="e" * 40)
        spy = os.path.join(self.dir, "spy")                                     # an error of git's merge
        T.put(spy, "git", f"#!{sys.executable}\nimport os, sys\nif 'merge-tree' in sys.argv:\n    print('git says fictional-secret')\n"
                          f"    sys.exit(129)\nos.execv({shutil.which('git')!r}, [{shutil.which('git')!r}] + sys.argv[1:])\n")
        os.chmod(os.path.join(spy, "git"), 0o755)
        moved = self.main_at(self.plumbed(self.m0, {"docs/m.md": "m\n"}, "main moves"))
        cand = self.squash(moved, head)
        r = self.bind(moved, cand, self.record(head), env={"PATH": spy + os.pathsep + os.environ["PATH"]})
        self.refused(r, "uncomputed", why="`merge-tree` exited `129`")
        self.assertNotIn("fictional-secret", "\n".join(r.lines) + r.err)
        self.main_at(self.m0)

    def test_F12_gits_configuration_does_not_reach_the_merge_and_both_paths_refuse(self):
        tip = self.main_at(self.plumbed(self.m0, {"docs/f/a.md": None, "docs/g/a.md": "a\n"}, "main renames a folder (#3)"))
        head = self.head({"docs/f/b.md": "b\n"})
        config = T.put(self.dir, "global.gitconfig", "[merge]\n\tdirectoryRenames = true\n")
        tree = subprocess.run(["git", "-C", self.work, "-c", "merge.directoryRenames=true", "merge-tree", "--write-tree", tip, head],
                              capture_output=True, text=True, env=T.own_env()).stdout.split("\n")[0]
        cand = T.git(self.work, "commit-tree", tree, "-p", tip, "-m", f"the change (#{N})")   # a candidate that renames it
        log, spy = os.path.join(self.dir, "git.log"), os.path.join(self.dir, "spy")   # a `git` that records each merge
        T.put(spy, "git", f"#!{sys.executable}\nimport json, os, sys\nif 'merge-tree' in sys.argv:\n    with open({log!r}, 'a') as fh:\n"
                          "        fh.write(json.dumps([sys.argv[1:], {k: v for k, v in os.environ.items() if k.startswith('GIT_CONFIG')}]) + '\\n')\n"
                          f"os.execv({shutil.which('git')!r}, [{shutil.which('git')!r}] + sys.argv[1:])\n")
        os.chmod(os.path.join(spy, "git"), 0o755)
        r = self.bind(tip, cand, self.record(head), env={"GIT_CONFIG_GLOBAL": config, "PATH": spy + os.pathsep + os.environ["PATH"]})
        self.refused(r, "merge", h=head, b=tip)
        with open(log, encoding="utf-8") as fh:
            merges = [json.loads(l) for l in fh]
        self.assertTrue(merges)                                                 # every merge the binding ran is part one's
        for args, env in merges:
            self.assertEqual((args[-5:-2], args[:6], env), (["merge-tree", "--write-tree", "--no-messages"],
                             ["-C", ".", "-c", "merge.renames=true", "-c", "merge.directoryRenames=conflict"],
                             {"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null"}))
        done = subprocess.run([sys.executable, os.path.join("road", "decide.py"), "plan", "--event", "pull_request_target",
                               "--base", "HEAD", "--head", head], cwd=r.here, capture_output=True, text=True,
                              env=dict(T.own_env(), GIT_CONFIG_GLOBAL=config))
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("does not merge onto main's tip", done.stdout)
        self.main_at(self.m0)

    def test_D7_F11_rule_1_on_a_group_names_main_or_an_entry_ahead(self):
        head = self.head({"tools/x.py": TOOL.replace("step 7 of", "step seven of")})
        tip = self.main_at(self.plumbed(self.m0, {"tools/x.py": None, "docs/x.py": TOOL}, "main moves it (#3)"))
        cand = self.squash(tip, head)
        self.refused(self.bind(tip, cand, self.record(head)), "outside", k=1, paths="`docs/x.py`")
        self.main_at(self.m0)                                                   # an entry ahead moved it
        a1 = self.ahead(self.m0, {"tools/x.py": None, "docs/x.md": TOOL}, 6)  # to a path main's map names (a path
        cand = self.squash(a1, head)                                           # of no rule ahead is D3's: DECIDED)
        self.refused(self.bind(a1, cand, self.record(head)), "outside", k=1, paths="`docs/x.md`")
        a1 = self.ahead(self.m0, {"tools/x.py": None, ".github/workflows/x.py": TOOL}, 6)    # F8: onto a workflow path,
        cand = self.squash(a1, head)                                                         # a path D3 refuses first
        self.refused(self.bind(a1, cand, self.record(head)), "ahead", c=a1, paths="`.github/workflows/x.py`")
        tip = self.main_at(self.plumbed(self.m0, {"tools/x.py": None, ".github/workflows/x.py": TOOL}, "main moves it (#3)"))
        cand = self.squash(tip, head)                                           # F8: main moved it there: rule 1
        self.refused(self.bind(tip, cand, self.record(head)), "outside", k=1, paths="`.github/workflows/x.py`")
        self.main_at(self.m0)
        up = self.head({"docs/up.md": "up\n"}, parent=self.m0)                  # the control: up to date on G
        cand = self.squash(self.m0, up)
        self.passes(self.bind(self.m0, cand, self.record(up)), up, self.m0, cand)

    def test_F11_the_same_base_and_head_give_the_same_verdict_on_both_paths(self):
        moved_head = self.head({"tools/x.py": TOOL.replace("step 7 of", "step seven of")})
        tip = self.main_at(self.plumbed(self.m0, {"tools/x.py": None, "docs/x.py": TOOL}, "main moves it (#3)"))
        for head, holds in ((moved_head, False), (self.head({"docs/up.md": "up\n"}, parent=tip), True)):
            with self.subTest(holds=holds):
                r = self.bind(tip, self.squash(tip, head), self.record(head))
                done = subprocess.run([sys.executable, os.path.join("road", "decide.py"), "plan", "--event", "pull_request_target",
                                       "--base", "HEAD", "--head", head], cwd=r.here, capture_output=True, text=True, env=T.own_env())
                self.assertEqual((r.code, done.returncode), (0, 0) if holds else (1, 1), r.lines + [done.stdout])
        self.main_at(self.m0)

    def test_F13_two_merge_bases_on_a_group(self):
        a1 = self.plumbed(self.m0, {"docs/a1.md": "a\n"}, "a1")
        b1 = self.plumbed(self.m0, {"docs/b1.md": "b\n"}, "b1")
        both = T.git(self.work, "merge-tree", "--write-tree", a1, b1).split("\n")[0]
        merged = T.git(self.work, "commit-tree", both, "-p", a1, "-p", b1, "-m", "main merges (#3)")
        crossed = T.git(self.work, "commit-tree", both, "-p", b1, "-p", a1, "-m", "the branch merges")
        tip = self.main_at(self.plumbed(merged, {}, "main (#4)"))
        head = self.head({"docs/c.md": "c\n"}, parent=crossed)
        self.assertEqual(len(T.git(self.work, "merge-base", "--all", tip, head).split()), 2)
        cand = self.squash(tip, head)
        self.refused(self.bind(tip, cand, self.record(head)), "two_bases", b=tip)
        self.main_at(self.m0)

    def test_D8_the_first_refusal_that_applies_is_the_one_printed(self):
        head = self.head()
        cand = self.squash(self.m0, head)
        two = self.squash(self.m0, head, head)
        behind = self.main_at(self.plumbed(self.m0, {"docs/m.md": "m\n"}, "main moves (#9)"))
        a1 = self.ahead(self.m0, {"road/notes.md": "x\n"}, 6)
        on_road = self.squash(a1, head)
        rows = (("the branch name before the record", dict(base=self.m0, cand=cand, pull=self.record(head, draft=True), ref="x"), ("branch", {})),
                ("the record before the programs", dict(base=self.m0, cand=cand, pull=self.record(head, draft=True), at=self.cut), ("draft", {})),
                ("the programs before main", dict(base=self.m0, cand=cand, pull=self.record(head), at=self.cut, nomain=True),
                 ("programs", {"p": self.cut, "b": self.m0})),
                ("main fetched before the parents", dict(base=self.m0, cand=two, pull=self.record(head), nomain=True), ("nomain", {"b": self.m0})),
                ("the parents before the chain", dict(base=self.m0, cand=two, pull=self.record(head)), ("parents", {"p": 2}), behind),
                ("the chain before the road", dict(base=a1, cand=on_road, pull=self.record(head)), ("chain", {"b": a1, "m": behind})),
                ("the road before the fetch", dict(base=a1, cand=on_road, pull=self.record("e" * 40)), ("ahead", {"c": a1, "paths": "`road/notes.md`"})))
        for name, kw, (key, values), *tip in rows:
            with self.subTest(name):
                self.main_at(tip[0] if tip else behind if key == "chain" else self.m0)
                self.refused(self.bind(**kw), key, **values)
        self.main_at(self.m0)

    def test_F3_F4_a_rerun_and_an_entry_ahead_that_fails(self):
        head = self.head()
        bad = self.head({"tools/x.py": TOOL.replace("step 7 of", "step seven of")}, n=6)   # entry 1: refused by rule 1 ...
        a1 = self.ahead(self.m0, {"docs/b.md": "b\n"}, 5)
        cand = self.squash(a1, head)
        self.passes(self.bind(a1, cand, self.record(head)), head, a1, cand, (a1,))   # ... entry 2 is judged on its own
        self.main_at(a1)                                                             # F3: the entry ahead landed
        self.passes(self.bind(a1, cand, self.record(head)), head, a1, cand)
        self.main_at(cand)                                                           # F3: this candidate landed
        self.refused(self.bind(a1, cand, self.record(head)), "chain", b=a1, m=cand)
        self.main_at(self.m0)
        self.assertTrue(bad)


class ThePlan(Chain):
    def plan(self, base, head, *more, code=0, event="merge_group"):
        here = self.checkout(base)
        out = T.put(self.dir, "plan-out")
        done = subprocess.run([sys.executable, os.path.join("road", "decide.py"), "plan", "--event", event, *more, "--base", "HEAD",
                               "--head", head], cwd=here, capture_output=True, text=True, env=dict(T.own_env(), GITHUB_OUTPUT=out))
        self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        with open(out, encoding="utf-8") as fh:
            return dict(l.split("=", 1) for l in fh.read().splitlines()), done.stdout.splitlines()

    def test_D10_a_groups_plan_is_its_base_to_candidate_diff_with_the_groups_founder_sentence(self):
        head = self.head({"packages/spine/x.py": "2\n"})
        cand = self.squash(self.m0, head)
        got, said = self.plan(self.m0, cand, "--for", "road")
        self.assertEqual((got["run_attack"], got["run_fast"]), ("true", "false"))
        self.assertIn(SAID["founder"], said); self.assertNotIn(SAID["mains_founder"], said)
        got, said = self.plan(self.m0, head, event="pull_request_target")      # the control: a pull request's words
        self.assertIn(SAID["mains_founder"], said); self.assertNotIn(SAID["founder"], said)
        docs = self.squash(self.m0, self.head({"docs/q.md": "q\n"}))          # the tier on G..C alone
        got, _ = self.plan(self.m0, docs, "--for", "road")
        self.assertEqual((got["run_attack"], got["run_approval"]), ("false", "false"))
        twin = self.plumbed(self.m0, {"Road/Tier.py": "1\n"}, "a twin")         # the twin guard judges a group
        _, said = self.plan(self.m0, twin, "--for", "road", code=1)
        self.assertIn("the code-owner file cannot see 1 changed path(s)", "\n".join(said))

    def test_D11_an_empty_author_on_a_group_is_refused(self):
        statuses = T.put(self.dir, "s.json", "[]")
        for verb, flag in (("attack", ["--attack", "true", "--after", "false"]), ("approval", ["--approval", "true"])):
            for author, event, want in (("", "merge_group", 2), (" ", "merge_group", 2), ("the-maker", "merge_group", 1),
                                        ("", "pull_request_target", 1)):
                done = subprocess.run([sys.executable, os.path.join(HERE, "decide.py"), verb, *flag, "--statuses", statuses,
                                       "--head", T.SHA, "--author", author, "--event", event], capture_output=True, text=True,
                                      env=T.own_env())
                self.assertEqual(done.returncode, want, (verb, author, event, done.stdout + done.stderr))


if __name__ == "__main__":
    unittest.main()
