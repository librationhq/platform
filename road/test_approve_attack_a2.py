"""The second attack of #959, line A ("without him"): a path of his inside `road/runner/` that the code-owner file,
read as GitHub reads it, leaves to nobody, and that the twin guard in `road` lets through.
    python3 road/test_approve_attack_a2.py"""
import os, re, shutil, subprocess, sys, tempfile, unittest

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import tier  # noqa: E402

# (git mode, path, bytes): an entry file in another letter case, and a link where a harness's settings folder stands,
# each inside the folder the map hands over, `road/runner/`. On main every one asked for him (`/road/`).
CASES = (("100644", "road/runner/claude.md", b"# an entry file nobody of his read (fictional)\n"),
         ("100644", "road/runner/agents.md", b"# an entry file nobody of his read (fictional)\n"),
         ("100644", "road/runner/a/b/agents.override.md", b"# an entry file nobody of his read (fictional)\n"),
         ("120000", "road/runner/.claude", b"../../tools/agent-settings"),
         ("120000", "road/runner/x/.codex", b"../../../tools/agent-settings"))


def git(repo, *args, **kw):
    return subprocess.run(["git", "-C", repo, "-c", "core.ignorecase=false", *args], check=True, capture_output=True,
                          **kw).stdout


def owners_by_last_line(paths):
    """The code-owner file in the tree, read as GitHub's documentation says: each line's pattern matched by git's own
    matcher, one pattern at a time, in exact letter case; the LAST matching line decides; a line with no owner leaves
    the path to nobody. -> {path: (owners...)}"""
    with open(os.path.join(ROOT, ".github", "CODEOWNERS"), encoding="utf-8") as fh:
        lines = [line.split() for line in fh.read().splitlines() if line.strip() and not line.lstrip().startswith("#")]
    last = {p: () for p in paths}
    with tempfile.TemporaryDirectory() as tmp:
        git(tmp, "init", "-q")
        for parts in lines:
            with open(os.path.join(tmp, ".git", "info", "exclude"), "w", encoding="utf-8") as fh:
                fh.write(parts[0] + "\n")
            done = subprocess.run(["git", "-C", tmp, "-c", "core.ignorecase=false", "check-ignore", "--no-index", "--stdin",
                                   "-z"], input=b"\0".join(os.fsencode(p) for p in paths), capture_output=True)
            for p in {os.fsdecode(x) for x in done.stdout.split(b"\0") if x}:
                last[p] = tuple(parts[1:])
    return last


def on_a_pull_request(step, head):
    """A step's `env:` as GitHub gives it on a pull request (`pull_request_target`) whose head is `head`: each value
    `${{ a.b.c || d.e }}` is the first operand that is not empty, an operand a dotted name; anything else fails."""
    ctx = {"github": {"event_name": "pull_request_target",
                      "event": {"pull_request": {"head": {"sha": head}, "user": {"login": "the-maker"}}}},
           "steps": {}}
    env = {}
    for name, expr in re.findall(r"(?m)^ +([A-Z_]+): *\$\{\{ *(.*?) *\}\}$", step):
        value = ""
        for operand in (o.strip() for o in expr.split("||")):
            lit = re.fullmatch(r"'([^']*)'", operand)
            if lit:
                value = lit.group(1)
                break
            if not re.fullmatch(r"(?:github|steps)(?:\.[\w-]+)+", operand):
                raise AssertionError(f"an expression this test cannot read: {expr!r}")
            found = ctx
            for key in operand.split("."):
                found = found.get(key, "") if isinstance(found, dict) else ""
            if found:
                value = found
                break
        env[name] = value
    return env


def tier_job():
    """road.yml's tier job as it is: its checkout's sparse list and cone mode, the interpreter's flags, the plan's
    arguments, and the plan step's text (its `env:` gives the arguments' variables)."""
    with open(os.path.join(ROOT, ".github", "workflows", "road.yml"), encoding="utf-8") as fh:
        text = fh.read()
    job = text.split("\n  tier:\n", 1)[1].split("\n  attack:\n", 1)[0]
    checkout = job.split("uses: actions/checkout@", 1)[1].split("\n      - ", 1)[0]
    block = re.search(r"\n +sparse-checkout: *\|\n((?: {12,}.*\n?)+)", checkout)
    sparse = block.group(1).split() if block else re.search(r"\n +sparse-checkout: *(\S+)", checkout).group(1).split()
    cone = not re.search(r"\n +sparse-checkout-cone-mode: *false", checkout)
    step = next(s for s in job.split("\n      - ") if re.search(r"road/decide\.py plan\b", s))
    run = re.search(r"python3((?: +-\S+)*) +road/decide\.py plan (.*)", step)
    return sparse, cone, run.group(1).split(), run.group(2).strip(), step


class HisPathsInsideTheRunner(unittest.TestCase):
    def test_a_path_the_tier_gives_him_is_asked_of_him_or_fails_road(self):
        """The map hands over `road/runner/**`, and the code-owner file says so with an owner-less line `/road/runner/`
        after `/road/`; his deep lines (`**/CLAUDE.md`, `**/.claude/`, ...) are written again after it. But GitHub reads
        those lines in exact letter case, and `**/.claude/` only as a folder. So `road/runner/claude.md` (the entry
        file, wherever a file system folds case: the agents' Macs) and a link `road/runner/.claude` (a harness's
        settings for a session there) fall to the last line that matches them, `/road/runner/`: nobody. The tier
        gives each to him, and the twin guard in `road`, which should fail a path of his that the file cannot see,
        reads `road/**` (his) as seeing it, though GitHub's last line is the owner-less one. An agent, with an
        approver's status, lands an entry file or a harness's hooks for every session in the runner's folder, and the
        founder is never asked. On main `/road/` asked him for each."""
        m = tier.load_map()
        owners = owners_by_last_line([p for _mode, p, _data in CASES])
        sparse, cone, flags, args, step = tier_job()
        bad = []
        # the control first: a twin outside road/, which no line sees, must fail the plan, or this test cannot fail
        for mode, path, data in (("100644", "x/claude.md", b"# a twin of the entry file (fictional)\n"),) + CASES:
            with self.subTest(path=path), tempfile.TemporaryDirectory() as tmp:
                needs = tier.measure(path, m)[2]
                repo = os.path.join(tmp, "main")
                shutil.copytree(HERE, os.path.join(repo, "road"), ignore=shutil.ignore_patterns("__pycache__"))
                with open(os.path.join(repo, "CLAUDE.md"), "w", encoding="utf-8") as fh:
                    fh.write("# the entry file (fictional)\n")
                git(repo, "init", "-q", "-b", "main")
                git(repo, "add", "-A", "-f", ".")
                git(repo, "-c", "user.name=a", "-c", "user.email=a@example.edu", "commit", "-q", "-m", "main")
                # the pull request: main's tree and the one path, built without the work tree
                blob = git(repo, "hash-object", "-w", "--stdin", input=data).decode().strip()
                env = {**os.environ, "GIT_INDEX_FILE": os.path.join(repo, ".git", "pr-index")}
                subprocess.run(["git", "-C", repo, "read-tree", "main"], check=True, env=env)
                subprocess.run(["git", "-C", repo, "update-index", "--add", "--cacheinfo", f"{mode},{blob},{path}"],
                               check=True, env=env)
                tree_id = subprocess.run(["git", "-C", repo, "write-tree"], check=True, env=env, capture_output=True,
                                         text=True).stdout.strip()
                head = git(repo, "-c", "user.name=a", "-c", "user.email=a@example.edu", "commit-tree", tree_id, "-p",
                           "main", "-m", "pr").decode().strip()
                git(repo, "sparse-checkout", "set", "--cone" if cone else "--no-cone", *sparse)  # as the job checks out
                env = {k: v for k, v in os.environ.items() if not k.startswith(("GITHUB_", "PYTHON"))}
                given = on_a_pull_request(step, head)  # every variable of the plan line, as a pull request gives it
                argv = [re.sub(r'^"\$([A-Z_]+)"$', lambda v: given[v.group(1)], tok) for tok in args.split()]
                self.assertNotIn("$", " ".join(argv), "a variable of the plan line this test does not give")
                done = subprocess.run([sys.executable, *flags, "road/decide.py", "plan", *argv], cwd=repo, env=env,
                                      capture_output=True, text=True)
                if path == "x/claude.md":
                    self.assertEqual(done.returncode, 1, "the control: the plan did not reach the twin guard\n" + done.stderr)
                    continue
                if "founder" not in needs:
                    bad.append(f"{path}: the tier no longer gives it to him ({', '.join(needs)})")
                elif not owners[path] and done.returncode == 0:
                    bad.append(f"{path}: the tier gives it to him ({', '.join(needs)}); the code-owner file's last "
                               f"matching line gives it to nobody; `road`'s tier job passes it (exit 0)")
        self.assertEqual(bad, [], "\n".join(bad))


if __name__ == "__main__":
    unittest.main()
