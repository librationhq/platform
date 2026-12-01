#!/usr/bin/env python3
"""road/test_what_lands_attack_a.py: issue 1114, part one, line A ("without him"). Two witnesses the change's own tests
lack: what lands is compared whatever the kind of entry, a symbolic link or a submodule pointer as well as a file. Both
are green on the head; each is red under the break "links and submodule pointers in what lands are not compared", which
every test of the change survives. Each drives road.yml's own steps through the closed harness (road/test_checks.py
`RoadRun`, by road/test_what_lands.py's `Lands`) with a pull_request_target event, and builds its trees by git's
plumbing alone (H10), asserting first that each tree holds the exact names with the exact modes. Fictional data only
(repository `o/r`, pull request #7, `the-maker`); no network, no database, no wall clock.
    python3 road/test_what_lands_attack_a.py"""
import os, sys, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness and its plumbing)
import test_what_lands as W  # noqa: E402  (the fixture's moves and the words a person reads)

LINK, GITLINK = "120000", "160000"


def entries_with_modes(repo, parent, files, message):
    """A commit on `parent` whose tree is the parent's with `files` ({name: (mode, data), or None to delete it}) put at
    their exact names: a link's data is its target, a submodule pointer's a commit id. Built by `git hash-object -w`,
    `git mktree` and `git commit-tree` only, under H10's pins."""
    entries = {}
    for e in T.plumbing(repo, "ls-tree", "-r", "-z", "--full-tree", parent).split(b"\0"):
        if e:
            meta, name = e.split(b"\t", 1)
            entries[name] = meta
    for name, spec in files.items():
        key = os.fsencode(name)
        if spec is None:
            del entries[key]
        elif spec[0] == GITLINK:
            entries[key] = f"{GITLINK} commit {spec[1]}".encode()
        else:
            entries[key] = spec[0].encode() + b" blob " + T.plumbing(repo, "hash-object", "-w", "--stdin", data=spec[1].encode()).strip()

    def tree(items):
        here, below = [], {}
        for name, meta in items.items():
            top, _, rest = name.partition(b"/")
            if rest:
                below.setdefault(top, {})[rest] = meta
            else:
                here.append(meta + b"\t" + name)
        here += [b"040000 tree " + tree(sub) + b"\t" + top for top, sub in below.items()]
        return T.plumbing(repo, "mktree", "-z", "--missing", data=b"".join(e + b"\0" for e in here)).strip()
    return T.plumbing(repo, "commit-tree", tree(entries).decode(), "-p", parent, "-m", message).decode().strip()


class WhatLandsIsComparedWhateverTheKindOfEntry(W.Lands):
    def at(self, ref, commit):
        T.git(self.work, "checkout", "-q", "--detach"); T.git(self.work, "update-ref", ref, commit)
        return commit

    def mode_of(self, commit, name):
        """-> the mode git's tree gives `name` in `commit` (H10's control: the exact name and its kind)."""
        listed = T.plumbing(self.work, "ls-tree", "-z", "--full-tree", commit, "--", name).split(b"\0")[0]
        return listed.split(b" ", 1)[0].decode() if listed.endswith(b"\t" + name.encode()) else None

    def moved_entry(self, old, new, mode, at_cut, on_branch):
        """The cut holds `old` (an entry of `mode` holding `at_cut`); the branch changes it to `on_branch`; then main moves
        it, unchanged, to `new`. -> (head, main's tip)"""
        cut = self.at("refs/heads/main", entries_with_modes(self.work, self.tip(), {old: (mode, at_cut)}, "an entry (#3)"))
        head = self.at(f"refs/pull/{self.N}/head", entries_with_modes(self.work, cut, {old: (mode, on_branch)}, "the change"))
        tip = self.at("refs/heads/main", entries_with_modes(self.work, cut, {old: None, new: (mode, at_cut)}, "main moves it (#4)"))
        self.assertEqual((self.mode_of(cut, old), self.mode_of(head, old), self.mode_of(tip, new), self.mode_of(tip, old)),
                         (mode, mode, mode, None))
        return head, tip

    def test_a_link_main_moved_into_road_is_refused_when_the_branch_retargets_it(self):
        """Main moves a symbolic link from docs/ into road/ after the cut; the branch points it elsewhere at its old name.
        Git's merge follows the move (an exact rename), so what lands changes `road/l2`, a path the pull request's own
        files do not name, and the founder's code-owner rule never saw it."""
        head, tip = self.moved_entry("docs/l2", "road/l2", LINK, "x2", "y2")
        self.refused(self.judge(head), W.REFUSAL.format(b=tip, k=1, paths="`road/l2`"))

    def test_a_submodule_pointer_main_moved_into_road_is_refused_when_the_branch_updates_it(self):
        """Main moves a submodule pointer from vendor/ into road/ after the cut; the branch points it at another commit
        at its old name. Git's merge follows the move, so what lands changes `road/lib`, which the pull request's own
        files do not name."""
        head, tip = self.moved_entry("vendor/lib", "road/lib", GITLINK, "1" * 40, "2" * 40)
        self.refused(self.judge(head), W.REFUSAL.format(b=tip, k=1, paths="`road/lib`"))


if __name__ == "__main__":
    unittest.main()
