#!/usr/bin/env python3
"""road/test_published_checkout.py: the checks batch (the founder's answer 24 of 1 December 2026), decisions 6 to 8 and 12.

THE PUBLISHER: every job of checks.yml that checks out the repository prints, as its first script, one notice
`::notice title=checkout-published::commit=<C> parents=<P1>,<P2> tree=<T>` naming HEAD of the checkout whose code it
runs. Its script is read from checks.yml (road/test_checks.py `steps`, `run_of`), written to a file and run as
`bash -e <file>`, as GitHub runs a step that names no shell, in an environment of named variables only (STEP_ENV,
`step_path`), in checkouts this test makes: a depth-1 `file://` clone of a merge, a names-only clone, a sparse one, the
fast job's three folders, a merge whose message holds `parent <hex>` lines, an octopus, a root commit, a folder that is
no repository, and a `git` that answers values of the wrong form.

THE READER: `road/landing_guard.py checkout --repo R --run ID --main M --head H --tree T` over GitHub's answers,
served through its `run=` seam (as LandingGuard's `gh_with` does) or from a FILE (`--answers`). Its words are written
here, never read from the program, and asserted whole.

Fictional data only (repository `o/r`, emails at example.edu); no network, no database, no wall clock.
    python3 road/test_published_checkout.py"""
import contextlib, copy, io, json, os, re, shutil, subprocess, sys, tempfile, types, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import test_checks as T  # noqa: E402  (the harness)

# The one line the step prints, as the bounded claim words it.
LINE = "::notice title=checkout-published::commit={c} parents={p} tree={t}\n"

# The reader's words (the checks batch, decision 8), written here.
LAND = ("checkout: every job of checks run {run} (attempt {a}) that succeeded published one checkout, all of commit `{c}`, "
        "whose parents are main's tip `{m}` and the head `{h}` and whose tree is the integration's `{t}`; GitHub's record "
        "of that commit agrees.")
SELF = ("checkout: the publications match, but this landing changes .github/workflows/, where the workflow that publishes "
        "them lives, so they are this change's own word: the independent checkout receipt decides.")
MERGE_GROUP = ("checkout: run {run} is a merge_group run: this reader judges pull_request runs only; the rule for a merge "
               "group's candidate belongs to the queue's part two.")
RUN_FILE = "checkout: run {run} is not a run of .github/workflows/checks.yml (its workflow file: {x})."
RUN_EVENT = "checkout: run {run} was not started by a pull_request event (its event: {x})."
RUN_STATUS = "checkout: run {run} has not completed (its status: {x})."
RUN_CONCLUSION = "checkout: run {run} did not conclude success (its conclusion: {x})."
RUN_HEAD = "checkout: run {run} did not test the head `{h}` (its head: {x})."
CHECKS_NONE = "checkout: no check run named `checks` stands on the head `{h}`."
CHECKS_FOREIGN = ("checkout: {k} check run(s) named `checks` on the head are not GitHub Actions' own, from a pull_request "
                  "run of .github/workflows/checks.yml.")
CHECKS_PENDING = "checkout: {k} check run(s) named `checks` on the head have not completed."
CHECKS_NEWEST = "checkout: the newest check run named `checks` on the head, by its start, is not run {run}'s."
JOB_MISSING = "checkout: the latest attempt ({a}) of run {run} has no job named {job}."
JOB_FAILED = "checkout: job {job} of the latest attempt ({a}) concluded {x}, not success."
PUB_NONE = "checkout: job {job} succeeded and published no checkout."
PUB_MANY = "checkout: job {job} carries {k} annotations that read as a publication; exactly one may."
PUB_FORM = ("checkout: job {job}'s publication is not a notice titled checkout-published of the form commit=<40 hex> "
            "parents=<40 hex>,... tree=<40 hex>.")
PUB_CAP = ("checkout: job {job} carries {k} annotations, at or above GitHub's cap of {cap} for one job: an annotation may "
           "have been dropped.")
PUB_PARENTS = "checkout: job {job} published a commit whose parents are {x}, not main's tip `{m}` and the head `{h}`."
PUB_TREE = "checkout: job {job} published the tree {x}, not the integration's `{t}`."
PUB_COMMITS = "checkout: the jobs published {k} different commits, so they did not all check out one."
RECORD_PARENTS = ("checkout: GitHub's record of the published commit `{c}` has the parents {x}, not main's tip `{m}` and the "
                  "head `{h}`.")
RECORD_TREE = "checkout: GitHub's record of the published commit `{c}` has the tree {x}, not the integration's `{t}`."
COULD_NOT = "HOLD: landing_guard.py could not read what it needs ("
CAP = 50  # GitHub's per-job cap as the reader names it; the rehearsal (S10) confirms or corrects it

R, RUN = "o/r", 4242
M, H, C, TREE = "1a" * 20, "2b" * 20, "3c" * 20, "4d" * 20
M_TREE, GH_T, GH_M, WF, WF2 = "5e" * 20, "6f" * 20, "70" * 20, "81" * 20, "82" * 20
OLD_MAIN, AHEAD, OTHER_C, OTHER_T = "92" * 20, "a3" * 20, "b4" * 20, "c5" * 20
LIGHT = ["tier", "fast", "checks"]
FULL = ["tier", "fast"] + [f"suite {k} of 8" for k in range(1, 9)] + ["fixed", "checks"]


def shown(text):
    """road/scan.py's `shown`, as the reader prints an author's text."""
    import scan  # noqa: E402
    return scan.shown(text)


def publication(c=C, parents=(M, H), t=TREE, level="notice", title="checkout-published", message=None):
    return {"path": ".github", "start_line": 1, "end_line": 1, "annotation_level": level, "title": title,
            "message": message if message is not None else f"commit={c} parents={','.join(parents)} tree={t}",
            "raw_details": None, "blob_href": "https://example.edu/not-read"}


def other(level="warning", title="a step", message="a word of a test"):
    return {"path": ".github", "start_line": 1, "end_line": 1, "annotation_level": level, "title": title,
            "message": message, "raw_details": None}


class World:
    """GitHub's answers for one pull request's `checks` run, as dicts the tests change row by row."""

    def __init__(self, names=LIGHT, attempt=1):
        self.attempt = attempt
        self.run = {"id": RUN, "path": ".github/workflows/checks.yml", "event": "pull_request", "status": "completed",
                    "conclusion": "success", "head_sha": H, "run_attempt": attempt}
        self.jobs, self.annotations, self.counts = [], {}, {}
        every = names if names is FULL else names + [n for n in FULL if n not in names]
        for i, name in enumerate(every):
            ran = name in names
            self.jobs.append({"id": 600 + i, "name": name, "conclusion": "success" if ran else "skipped",
                              "check_run_url": f"https://api.github.com/repos/{R}/check-runs/{700 + i}",
                              "html_url": f"https://github.com/{R}/actions/runs/{RUN}/job/{800 + i}"})
            self.annotations[700 + i] = [publication()] if ran else []
        self.checks = [{"id": 900, "name": "checks", "app": {"slug": "github-actions"}, "status": "completed",
                        "conclusion": "success", "started_at": "2026-11-30T10:05:00Z", "check_suite": {"id": 77}}]
        self.suites = {77: [{"id": RUN, "path": ".github/workflows/checks.yml", "event": "pull_request", "run_attempt": attempt}]}
        self.commits = {C: {"sha": C, "parents": [{"sha": M}, {"sha": H}], "tree": {"sha": TREE}},
                        M: {"sha": M, "parents": [{"sha": OLD_MAIN}], "tree": {"sha": M_TREE}}}
        self.trees = {TREE: [self.entry(".github", GH_T), self.entry("road", "d6" * 20)],
                      GH_T: [self.entry("workflows", WF), self.entry("CODEOWNERS", "e7" * 20, "blob")],
                      M_TREE: [self.entry(".github", GH_M), self.entry("road", "f8" * 20)],
                      GH_M: [self.entry("workflows", WF), self.entry("CODEOWNERS", "e8" * 20, "blob")],
                      WF: [self.entry("checks.yml", "c1" * 20, "blob"), self.entry("road.yml", "c2" * 20, "blob")],
                      WF2: [self.entry("checks.yml", "c1" * 20, "blob"), self.entry("road.yml", "c2" * 20, "blob"),
                            self.entry("lint.yml", "c3" * 20, "blob")]}
        self.refused = set()

    @staticmethod
    def entry(path, sha, kind="tree"):
        return {"path": path, "mode": "040000" if kind == "tree" else "100644", "type": kind, "sha": sha}

    def job(self, name):
        return [j for j in self.jobs if j["name"] == name][0]

    def run_of(self, name):
        return int(self.job(name)["check_run_url"].rsplit("/", 1)[1])

    def publish_all(self, **values):
        for job in self.jobs:
            if job["conclusion"] == "success":
                self.annotations[int(job["check_run_url"].rsplit("/", 1)[1])] = [publication(**values)]

    def answers(self):
        out = {f"repos/{R}/actions/runs/{RUN}": self.run,
               f"repos/{R}/commits/{H}/check-runs?check_name=checks&filter=all&per_page=100":
                   {"total_count": len(self.checks), "check_runs": self.checks[:100]},  # one page, as GitHub gives it
               f"repos/{R}/actions/runs/{RUN}/attempts/{self.attempt}/jobs?per_page=100":
                   {"total_count": len(self.jobs), "jobs": self.jobs[:100]}}
        for suite, runs in self.suites.items():
            out[f"repos/{R}/actions/runs?check_suite_id={suite}&per_page=100"] = {"total_count": len(runs), "workflow_runs": runs}
        for cid, notes in self.annotations.items():
            count = self.counts.get(cid, len(notes))
            out[f"repos/{R}/check-runs/{cid}"] = {"id": cid, "output": {"annotations_count": count}}
            for page in range(1, len(notes) // 100 + 2):
                out[f"repos/{R}/check-runs/{cid}/annotations?per_page=100&page={page}"] = notes[(page - 1) * 100:page * 100]
        for sha, body in self.commits.items():
            out[f"repos/{R}/git/commits/{sha}"] = body
        for sha, entries in self.trees.items():
            out[f"repos/{R}/git/trees/{sha}"] = {"sha": sha, "tree": entries, "truncated": False}
        for path in self.refused:
            out.pop(path, None)
        return out


def read(world, run=RUN, main=M, head=H, tree=TREE):
    """-> (exit code, what it printed, the calls it made), through the `run=` seam."""
    import landing_guard  # noqa: E402
    answers, calls = world.answers(), []

    def seam(call):
        calls.append(list(call))
        if len(call) != 3 or call[:2] != ["gh", "api"] or call[2] not in answers:
            return types.SimpleNamespace(returncode=1, stdout="")
        return types.SimpleNamespace(returncode=0, stdout=json.dumps(answers[call[2]]))
    with contextlib.redirect_stdout(io.StringIO()) as out:
        code = landing_guard.main(["checkout", "--repo", R, "--run", str(run), "--main", main, "--head", head,
                                   "--tree", tree], run=seam)
    return code, out.getvalue(), calls


def held(*lines):
    return "HOLD\n" + "".join(line + "\n" for line in lines)


def landed(attempt=1):
    return "LAND\n" + LAND.format(run=RUN, a=attempt, c=C, m=M, h=H, t=TREE) + "\n"


class Publisher(T.Tmp):
    """The step 'Publish what this job checked out', run as GitHub runs it, in checkouts made here."""

    def setUp(self):
        super().setUp()
        found = {}
        text = T.workflow("checks.yml")
        for job, lines in T.jobs_of(text).items():
            for step in T.steps("\n".join(lines)):
                if step[0] == f"      - name: {T.PUBLISH}":
                    where = [l.split(":", 1)[1].strip() for l in step if l.strip().startswith("working-directory:")]
                    found[job] = (T.run_of(step), where[0] if where else None)
        self.assertEqual(sorted(found), ["checks", "fast", "fixed", "suite", "tier"], "checks.yml has no publication step")
        self.script = found["tier"][0]
        self.fast_folder = found["fast"][1]
        self.origin = os.path.join(self.dir, "origin")
        os.makedirs(self.origin)
        T.git(self.origin, "init", "-q", "-b", "main")
        T.git(self.origin, "config", "uploadpack.allowFilter", "true")
        T.git(self.origin, "config", "uploadpack.allowAnySHA1InWant", "true")
        self.base = T.plumb(self.origin, None, {"README.md": "fictional\n", "road/x.py": "x = 1\n", "web/a.ts": "1\n"}, "base")
        self.main = T.plumb(self.origin, self.base, {"road/x.py": "x = 2\n"}, "main moves")
        self.head = T.plumb(self.origin, self.base, {"web/a.ts": "2\n"}, "the head")
        tree = T.plumbing(self.origin, "merge-tree", "--write-tree", self.main, self.head).decode().split("\n")[0]
        self.merge = T.plumbing(self.origin, "commit-tree", tree, "-p", self.main, "-p", self.head, "-m",
                                f"Merge {self.head} into {self.main}").decode().strip()
        self.point(self.merge)

    def point(self, commit):
        T.git(self.origin, "update-ref", "refs/heads/main", commit)
        T.git(self.origin, "reset", "-q", "--hard", commit)

    def clone(self, name, *args):
        folder = os.path.join(self.dir, name)
        T.git(self.dir, "clone", "-q", *args, "file://" + self.origin, folder)
        return folder

    def expected(self, commit):
        parents = T.git(self.origin, "rev-list", "--parents", "-n", "1", commit).split()[1:]
        return LINE.format(c=commit, p=",".join(parents), t=T.git(self.origin, "rev-parse", commit + "^{tree}"))

    def publish(self, cwd, first=None, **more):
        """-> (exit code, stdout, stderr) of the script run as `bash -e <file>` in `cwd`; `first`: a folder put first on
        PATH (where the harness puts its `gh`)."""
        temp = tempfile.mkdtemp(dir=self.dir)
        log = T.put(temp, "log")
        env = {"PATH": T.step_path(first or tempfile.mkdtemp(dir=self.dir)), "HOME": tempfile.mkdtemp(dir=self.dir),
               "RUNNER_TEMP": temp, "GITHUB_OUTPUT": T.put(temp, "out"), "GITHUB_STEP_SUMMARY": T.put(temp, "summary"),
               "LANG": "C.UTF-8", "FAKE_GH_DIR": temp, "FAKE_GH_LOG": log}
        self.assertEqual(set(env), set(T.STEP_ENV))
        env.update(more)
        done = subprocess.run([shutil.which("bash"), "-e", T.put(temp, "step.sh", self.script)], cwd=cwd, env=env,
                              capture_output=True, text=True)
        return done.returncode, done.stdout, done.stderr

    def assert_publishes(self, cwd, commit, **more):
        code, out, err = self.publish(cwd, **more)
        self.assertEqual((code, out), (0, self.expected(commit)), err)
        self.assertEqual(len(out.splitlines()), 1)

    def test_the_merge_it_checked_out_in_every_shape_of_clone(self):
        """A full clone, a depth-1 `file://` clone of the two-parent merge (whose `%P` is empty and whose `HEAD^1` does
        not resolve), a names-only clone with the whole history, and a sparse one (the tree is the commit's whole tree)."""
        self.assertEqual(T.git(self.origin, "rev-list", "--parents", "-n", "1", self.merge).split()[1:], [self.main, self.head])
        shapes = {"full": self.clone("full"), "depth 1": self.clone("depth1", "--depth", "1"),
                  "names only": self.clone("blobless", "--filter=blob:none")}
        sparse = self.clone("sparse", "--filter=blob:none", "--sparse")
        T.git(sparse, "sparse-checkout", "set", "--no-cone", "/road/")
        self.assertFalse(os.path.exists(os.path.join(sparse, "web")))
        shapes["sparse"] = sparse
        self.assertEqual(T.git(shapes["depth 1"], "log", "-1", "--format=%P"), "")
        for name, folder in shapes.items():
            with self.subTest(shape=name):
                self.assert_publishes(folder, self.merge)

    def test_head_of_the_checkout_it_runs_in_never_the_events_sha(self):
        """GITHUB_SHA naming another commit changes nothing; in the fast job's three folders, with `history` and
        `base-tests` at other commits, it publishes `tree`'s, reached by the step's own working-directory."""
        work = self.clone("work")
        self.assert_publishes(work, self.merge, GITHUB_SHA=self.head)
        job = os.path.join(self.dir, "job")
        os.makedirs(job)
        tree = os.path.join(job, "tree")
        T.git(self.dir, "clone", "-q", "--depth", "1", "file://" + self.origin, tree)
        history = os.path.join(job, "history")
        T.git(self.dir, "clone", "-q", "--filter=blob:none", "--no-checkout", "file://" + self.origin, history)
        T.git(history, "checkout", "-q", "--detach", self.main)
        base_tests = os.path.join(job, "base-tests")
        T.git(self.dir, "clone", "-q", "file://" + self.origin, base_tests)
        T.git(base_tests, "checkout", "-q", "--detach", self.base)
        self.assertEqual(self.fast_folder, "tree")
        self.assert_publishes(os.path.join(job, self.fast_folder), self.merge, GITHUB_SHA=self.base)
        code, out, _err = self.publish(job)  # the job's own folder is no repository: the step fails, publishes nothing
        self.assertNotEqual(code, 0)
        self.assertNotIn("::notice", out)

    def test_the_parents_are_the_headers_own_lines_in_order(self):
        """A merge whose message holds `parent <40 hex>` lines, an octopus, and a root commit (no parent: empty)."""
        tree = T.git(self.origin, "rev-parse", self.merge + "^{tree}")
        forged = T.plumbing(self.origin, "commit-tree", tree, "-p", self.main, "-p", self.head, "-m",
                            f"a merge\n\nparent {self.base}\nparent {OTHER_C}\n").decode().strip()
        third = T.plumb(self.origin, self.base, {"README.md": "third\n"}, "a third line")
        octopus = T.plumbing(self.origin, "commit-tree", tree, "-p", self.main, "-p", self.head, "-p", third,
                             "-m", "an octopus").decode().strip()
        root = T.plumbing(self.origin, "commit-tree", tree, "-m", "a root").decode().strip()
        for name, commit, parents in (("a message with parent lines", forged, [self.main, self.head]),
                                      ("an octopus", octopus, [self.main, self.head, third]), ("a root", root, [])):
            with self.subTest(shape=name):
                self.point(commit)
                folder = self.clone(name.replace(" ", "-"), "--depth", "1")
                self.assertEqual(self.expected(commit), LINE.format(c=commit, p=",".join(parents),
                                                                    t=T.git(self.origin, "rev-parse", commit + "^{tree}")))
                self.assert_publishes(folder, commit)

    def test_a_value_of_any_other_form_fails_the_step_and_publishes_nothing(self):
        """Each value is 40 lowercase hex characters, or the step exits non-zero: a `git` first on PATH answering an
        uppercase, a 39- or 41-character value or a parent of another form; a repository of 64-character ids; a folder
        that is no repository."""
        work = self.clone("work")
        good = T.git(work, "rev-parse", "HEAD")
        header = T.git(work, "cat-file", "commit", "HEAD")
        rows = {"an uppercase commit": (good.upper(), header), "a 39-character commit": (good[:39], header),
                "a 41-character commit": (good + "0", header),
                "an uppercase parent": (good, header.replace(f"parent {self.head}", f"parent {self.head.upper()}")),
                "a short parent": (good, header.replace(f"parent {self.head}", f"parent {self.head[:39]}")),
                "a parent with a space": (good, header.replace(f"parent {self.head}", f"parent {self.head[:20]} {self.head[20:]}"))}
        for name, (value, said) in rows.items():
            with self.subTest(row=name):
                fake = tempfile.mkdtemp(dir=self.dir)
                T.put(fake, "header.txt", said + "\n")
                T.put(fake, "git", f"#!/bin/sh\ncase \"$1\" in\n  rev-parse) echo {value} ;;\n"
                                   f"  cat-file) cat {fake}/header.txt ;;\n  *) exit 1 ;;\nesac\n")
                os.chmod(os.path.join(fake, "git"), 0o755)
                code, out, _err = self.publish(work, first=fake)
                self.assertNotEqual(code, 0)
                self.assertNotIn("::notice", out)
        wide = os.path.join(self.dir, "wide")
        os.makedirs(wide)
        T.git(wide, "init", "-q", "--object-format=sha256", "-b", "main")
        T.put(wide, "a.txt", "fictional\n"); T.git(wide, "add", "-A"); T.git(wide, "commit", "-qm", "one")
        code, out, _err = self.publish(wide)
        self.assertNotEqual(code, 0); self.assertNotIn("::notice", out)
        nowhere = tempfile.mkdtemp(dir=self.dir)
        code, out, _err = self.publish(nowhere)
        self.assertNotEqual(code, 0); self.assertNotIn("::notice", out)


class Reader(T.Tmp):
    """`landing_guard.py checkout` over GitHub's answers."""

    def test_it_lands_when_every_succeeded_job_published_the_integration(self):
        for name, world, attempt in (("the light shape", World(LIGHT), 1), ("the full shape", World(FULL), 1)):
            with self.subTest(shape=name):
                code, out, calls = read(world)
                self.assertEqual((code, out), (0, landed(attempt)))
                self.assertLessEqual(len(out.splitlines()), 2)
                for call in calls:  # read only: every call `gh api <path>`, a GET
                    self.assertEqual(call[:2], ["gh", "api"])
                    self.assertEqual(len(call), 3, call)
                    self.assertFalse({"-X", "--method", "-f", "-F", "--input"} & set(call), call)
                read_paths = {c[2] for c in calls}
                self.assertIn(f"repos/{R}/git/commits/{C}", read_paths)
                self.assertIn(f"repos/{R}/git/trees/{M_TREE}", read_paths)
        with open(os.path.join(HERE, "landing_guard.py"), encoding="utf-8") as fh:
            text = fh.read()
        for word in ("details_url", "html_url"):
            self.assertNotIn(word, text)

    def test_the_suite_receipt_is_never_read_as_a_publication(self):
        """Composed with #883: each suite job also carries the receipt's notices (its header names a commit, as
        `--commit "$GITHUB_SHA"` gives it) and may carry its progress checkpoint (a JSON message with a "commit"
        field). The reader reads the checkout publication only: receipts naming another commit change nothing."""
        import suite_annotations as receipts  # noqa: E402
        receipt = {"commit": OTHER_C, "version": 1, "lanes": [
            {"worker": 1, "state": "completed", "activity": None, "failures": [], "result": {"tests": 3, "success": True},
             "exit": 0}]}
        progress = receipts.command("notice", receipts.CHECKPOINT_TITLE, json.dumps(
            {"commit": OTHER_C, "observed_at": 1, "lanes": [{"worker": 1, "state": "completed", "activity": None}]}))
        notes = []
        for line in [*receipts.publish(receipt), progress]:
            level, rest = line[2:].split(" ", 1)
            title, message = rest.split("::", 1)
            notes.append(other(level=level, title=title[len("title="):], message=message))
        self.assertEqual([n["title"] for n in notes], [receipts.TRANSPORT_TITLE] * 2 + [receipts.CHECKPOINT_TITLE])
        self.assertTrue(notes[0]["message"].startswith(f"header {OTHER_C} json 1 "), notes[0])
        world = World(FULL)
        for k in range(1, 9):
            world.annotations[world.run_of(f"suite {k} of 8")] += notes
        self.assertEqual(read(world)[:2], (0, landed()))

    def test_a_rerun_that_publishes_the_same_values_lands_and_one_that_differs_holds(self):
        world = World(LIGHT, attempt=2)
        world.job("fast")["check_run_url"] = f"https://api.github.com/repos/{R}/check-runs/950"
        world.annotations[950] = [publication()]
        world.checks.append({**world.checks[0], "id": 901, "started_at": "2026-11-30T11:00:00Z"})
        self.assertEqual(read(world)[:2], (0, landed(2)))
        world.annotations[950] = [publication(c=OTHER_C, parents=(OLD_MAIN, H), t=OTHER_T)]
        self.assertEqual(read(world)[:2], (1, held(
            PUB_PARENTS.format(job="fast", x=f"{OLD_MAIN},{H}", m=M, h=H), PUB_TREE.format(job="fast", x=OTHER_T, t=TREE),
            PUB_COMMITS.format(k=2))))
        for gone in ("tier", "fast", "checks"):
            with self.subTest(missing=gone):
                world = World(LIGHT, attempt=2)
                world.jobs = [j for j in world.jobs if j["name"] != gone]
                self.assertEqual(read(world)[:2], (1, held(JOB_MISSING.format(a=2, run=RUN, job=gone))))
        world = World(LIGHT)
        world.job("fast")["conclusion"] = "failure"
        self.assertEqual(read(world)[:2], (1, held(JOB_FAILED.format(job="fast", a=1, x="failure"))))

    def test_a_stale_merge_or_an_entry_ahead_holds_naming_each_job(self):
        for name, first in (("main moved after the fire", OLD_MAIN), ("an entry ahead that never landed", AHEAD)):
            with self.subTest(row=name):
                world = World(FULL)
                world.publish_all(c=OTHER_C, parents=(first, H), t=OTHER_T)
                world.commits[OTHER_C] = {"sha": OTHER_C, "parents": [{"sha": first}, {"sha": H}], "tree": {"sha": OTHER_T}}
                want = []
                for job in FULL:
                    want += [PUB_PARENTS.format(job=shown(job), x=f"{first},{H}", m=M, h=H),
                             PUB_TREE.format(job=shown(job), x=OTHER_T, t=TREE)]
                self.assertEqual(read(world)[:2], (1, held(*want)))

    def test_a_merge_group_run_is_refused_with_its_own_sentence(self):
        world = World(LIGHT)
        world.run["event"] = "merge_group"
        self.assertEqual(read(world)[:2], (1, held(MERGE_GROUP.format(run=RUN))))

    def test_the_run_must_be_a_completed_successful_pull_request_run_of_checks_yml_on_the_head(self):
        rows = (("path", ".github/workflows/lint.yml", RUN_FILE), ("event", "push", RUN_EVENT),
                ("status", "in_progress", RUN_STATUS), ("conclusion", "failure", RUN_CONCLUSION),
                ("head_sha", OTHER_C, RUN_HEAD))
        for field, value, sentence in rows:
            with self.subTest(field=field):
                world = World(LIGHT)
                world.run[field] = value
                self.assertEqual(read(world)[:2], (1, held(sentence.format(run=RUN, x=value, h=H))))

    def test_every_checks_check_run_on_the_head_is_this_workflows_and_the_newest_is_this_runs(self):
        foreign = {"another app": ({"app": {"slug": "someone-else"}}, None),
                   "another workflow": ({"check_suite": {"id": 78}}, {"path": ".github/workflows/lint.yml"}),
                   "another event": ({"check_suite": {"id": 78}}, {"event": "pull_request_target"}),
                   "no workflow run": ({"check_suite": {"id": 79}}, "none")}
        for name, (change, run) in foreign.items():
            with self.subTest(row=name):
                world = World(LIGHT)
                world.checks.append({**world.checks[0], "id": 905, "started_at": "2026-11-30T09:00:00Z", **change})
                if isinstance(run, dict):
                    world.suites[78] = [{**world.suites[77][0], "id": 5151, **run}]
                elif run == "none":
                    world.suites[79] = []
                self.assertEqual(read(world)[:2], (1, held(CHECKS_FOREIGN.format(k=1))))
        world = World(LIGHT)  # an older run's `checks`, newest by its start
        world.checks.append({**world.checks[0], "id": 906, "started_at": "2026-11-30T12:00:00Z", "check_suite": {"id": 80}})
        world.suites[80] = [{**world.suites[77][0], "id": 4000}]
        self.assertEqual(read(world)[:2], (1, held(CHECKS_NEWEST.format(run=RUN))))
        world = World(LIGHT)  # a pending one
        world.checks.append({**world.checks[0], "id": 907, "status": "in_progress", "conclusion": None,
                             "started_at": "2026-11-30T09:00:00Z"})
        self.assertEqual(read(world)[:2], (1, held(CHECKS_PENDING.format(k=1))))
        world = World(LIGHT)
        world.checks = []
        self.assertEqual(read(world)[:2], (1, held(CHECKS_NONE.format(h=H))))

    def test_a_job_that_names_another_commit_or_a_record_that_differs_holds(self):
        world = World(LIGHT)
        world.annotations[world.run_of("fast")] = [publication(c=OTHER_C)]
        self.assertEqual(read(world)[:2], (1, held(PUB_COMMITS.format(k=2))))
        world = World(LIGHT)
        world.commits[C] = {"sha": C, "parents": [{"sha": M}, {"sha": AHEAD}], "tree": {"sha": OTHER_T}}
        self.assertEqual(read(world)[:2], (1, held(RECORD_PARENTS.format(c=C, x=f"{M},{AHEAD}", m=M, h=H),
                                                   RECORD_TREE.format(c=C, x=OTHER_T, t=TREE))))
        world = World(LIGHT)
        world.commits[C] = {"sha": C, "parents": [{"sha": H}, {"sha": M}], "tree": {"sha": TREE}}
        self.assertEqual(read(world)[:2], (1, held(RECORD_PARENTS.format(c=C, x=f"{H},{M}", m=M, h=H))))

    def test_a_missing_malformed_or_doubled_publication_holds(self):
        good = f"commit={C} parents={M},{H} tree={TREE}"
        malformed = {"39 hex": f"commit={C[:39]} parents={M},{H} tree={TREE}",
                     "uppercase": f"commit={C.upper()} parents={M},{H} tree={TREE}",
                     "an extra field": good + " ref=main", "no tree": f"commit={C} parents={M},{H}",
                     "parents separated by a space": f"commit={C} parents={M} {H} tree={TREE}",
                     "a word after it": good + "\n::warning::a word of the forger"}
        for name, message in malformed.items():
            with self.subTest(row=name):
                world = World(LIGHT)
                world.annotations[world.run_of("fast")] = [publication(message=message)]
                code, out, _ = read(world)
                self.assertEqual((code, out), (1, held(PUB_FORM.format(job="fast"))))
                self.assertNotIn("forger", out)
        for name, note in (("a warning with the title", publication(level="warning")),
                           ("a failure with the title", publication(level="failure")),
                           ("the title in other letters, alone", publication(title="Checkout-Published")),
                           ("another title, the exact message, alone", publication(title="tests"))):
            with self.subTest(row=name):
                world = World(LIGHT)
                world.annotations[world.run_of("tier")] = [note]
                self.assertEqual(read(world)[:2], (1, held(PUB_FORM.format(job="tier"))))
        world = World(LIGHT)
        world.annotations[world.run_of("tier")] = [other(), other("notice", "tests", "ran 5")]
        self.assertEqual(read(world)[:2], (1, held(PUB_NONE.format(job="tier"))))
        doubles = {"a forged second notice": publication(c=OTHER_C), "the same at warning level": publication(level="warning"),
                   "the title in other letters": publication(title="Checkout-Published"),
                   "the title with spaces": publication(title=" checkout-published "),
                   "the title in other letters, a message of no form": publication(title="CHECKOUT-published", message="x"),
                   "the title with spaces, a message of no form": publication(title="\tcheckout-published ", message="x"),
                   "another title, commit= in its message": other("notice", "tests", f"commit={OTHER_C}"),
                   "another title, tree= in its message": other("warning", "tests", "tree=x")}
        for name, second in doubles.items():
            with self.subTest(row=name):
                world = World(LIGHT)
                world.annotations[world.run_of("checks")] = [publication(), other(), second]
                self.assertEqual(read(world)[:2], (1, held(PUB_MANY.format(job="checks", k=2))))

    def test_what_cannot_be_read_whole_is_exit_two_and_the_cap_holds(self):
        world = World(LIGHT)
        world.annotations[world.run_of("fast")] = [publication()] + [other()] * (CAP - 1)
        self.assertEqual(read(world)[:2], (1, held(PUB_CAP.format(job="fast", k=CAP, cap=CAP))))
        world.annotations[world.run_of("fast")] = [publication()] + [other()] * (CAP - 2)
        self.assertEqual(read(world)[:2], (0, landed()))
        rows = {}
        w = World(LIGHT); w.counts[w.run_of("fast")] = 2; rows["a count above what was read"] = w
        w = World(LIGHT); w.counts[w.run_of("fast")] = 0; rows["a count below what was read"] = w
        w = World(LIGHT); w.annotations[w.run_of("tier")] = [publication()] + [other()] * 119
        w.refused.add(f"repos/{R}/check-runs/{w.run_of('tier')}/annotations?per_page=100&page=2")
        rows["a full page whose next page cannot be read"] = w
        w = World(LIGHT); w.refused.add(f"repos/{R}/actions/runs/{RUN}/attempts/1/jobs?per_page=100"); rows["a 403"] = w
        w = World(LIGHT); w.job("fast")["check_run_url"] = f"https://api.github.com/repos/{R}/check-runs/7x"
        rows["a check run named by no number"] = w
        w = World(LIGHT); w.checks = w.checks * 101; rows["more check runs than one page"] = w
        w = World(LIGHT); w.jobs = w.jobs * 30; rows["more jobs than one page"] = w
        w = World(LIGHT); w.refused.add(f"repos/{R}/git/commits/{C}"); rows["GitHub's record cannot be read"] = w
        w = World(LIGHT); w.refused.add(f"repos/{R}/git/trees/{GH_M}"); rows["main's tree cannot be walked"] = w
        for name, world in rows.items():
            with self.subTest(row=name):
                code, out, _ = read(world)
                self.assertEqual(code, 2, out)
                self.assertTrue(out.startswith(COULD_NOT), out)

    def test_a_change_to_the_workflows_folder_is_its_own_word(self):
        """Exit 3 when the publications match and the tree of .github/workflows differs from main's (checks.yml edited,
        another workflow added, or the folder missing on either side); exit 1 when they do not match."""
        for name, change in (("another workflow added, checks.yml as it was",
                              lambda w: w.trees[GH_T].__setitem__(0, w.entry("workflows", WF2))),
                             ("checks.yml edited", lambda w: w.trees.update({WF2: [w.entry("checks.yml", "c4" * 20, "blob")]})
                              or w.trees[GH_T].__setitem__(0, w.entry("workflows", WF2))),
                             ("the folder missing in the integration", lambda w: w.trees[GH_T].pop(0)),
                             ("the folder missing on main", lambda w: w.trees[GH_M].pop(0)),
                             ("no .github on main", lambda w: w.trees[M_TREE].pop(0))):
            with self.subTest(row=name):
                world = World(FULL)
                change(world)
                self.assertEqual(read(world)[:2], (3, SELF + "\n"))
                world.annotations[world.run_of("suite 3 of 8")] = [publication(t=OTHER_T)]
                self.assertEqual(read(world)[:2], (1, held(PUB_TREE.format(job="suite 3 of 8", x=OTHER_T, t=TREE))))

    def test_it_prints_no_raw_name_or_message(self):
        """Every job name it prints goes through `shown`: a name that would start a runner command or end its line."""
        world = World(LIGHT)
        name = "lint `x`\x1b[31m\n::error::a forged line"
        world.jobs.append({**world.jobs[0], "name": name, "check_run_url": f"https://api.github.com/repos/{R}/check-runs/990"})
        world.annotations[990] = [other("notice", "x", "::error::raw words")]
        code, out, _ = read(world)
        self.assertEqual((code, out), (1, held(PUB_NONE.format(job=shown(name)))))
        self.assertNotIn("\n::error::", out)
        self.assertNotIn("raw words", out)
        self.assertNotEqual(shown(name), name)

    def test_the_answers_can_come_from_a_file(self):
        """`--answers FILE`: GitHub's answers by path, as a record keeps them; no `gh` on PATH."""
        for world, want in ((World(LIGHT), (0, landed())), (World(LIGHT), None)):
            if want is None:
                world.run["head_sha"] = OTHER_C
                want = (1, held(RUN_HEAD.format(run=RUN, x=OTHER_C, h=H)))
            path = T.put(self.dir, "answers.json", json.dumps(world.answers()))
            done = subprocess.run([sys.executable, "-I", "-B", os.path.join(HERE, "landing_guard.py"), "checkout", "--repo", R,
                                   "--run", str(RUN), "--main", M, "--head", H, "--tree", TREE, "--answers", path],
                                  capture_output=True, text=True, env=dict(os.environ, PATH=""))
            self.assertEqual((done.returncode, done.stdout), want, done.stderr)
        for bad in (["--run", "x"], ["--main", M[:39]], ["--tree", TREE.upper()]):
            with self.subTest(bad=bad):
                import landing_guard  # noqa: E402
                args = dict(zip(["--run", "--main", "--head", "--tree"], [str(RUN), M, H, TREE]))
                args[bad[0]] = bad[1]
                with contextlib.redirect_stdout(io.StringIO()) as out:
                    code = landing_guard.main(["checkout", "--repo", R, *[x for kv in args.items() for x in kv]],
                                              run=lambda call: types.SimpleNamespace(returncode=1, stdout=""))
                self.assertEqual(code, 2, out.getvalue())


if __name__ == "__main__":
    unittest.main()
