"""The required product checks run on the runtimes named by the image."""
import ast
import contextlib
import functools
import importlib.util
from pathlib import Path
import re
import shlex
import tomllib
import unittest
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[3]
PRODUCT_JOBS = ("fast", "suite", "fixed")
NODE_REQUIRED_JOBS = ("fast", "fixed")
_NODE_BINARIES = frozenset({"node", "npm", "npx"})
_NODE_MODULE_MARKERS = ("require('./node_modules/", 'require("./node_modules/',
                        "require('typescript')", 'require("typescript")',
                        "node_modules/typescript", "node_modules/vite",
                        "vitest_collect")


def _load_road_suite():
    spec = importlib.util.spec_from_file_location("road_suite_shipping_runtimes", ROOT / "road" / "suite.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _docstrings_in(tree):
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if (node.body and isinstance(node.body[0], ast.Expr)
                    and isinstance(node.body[0].value, ast.Constant)
                    and isinstance(node.body[0].value.value, str)):
                docs.add(node.body[0].value)
    return docs


def _ast_imports_and_node_use(path: Path, stems: set[str]) -> tuple[set[str], bool]:
    """Single-pass AST scan: local test-folder imports and direct Node/web/node_modules usage."""
    tree = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    docs = _docstrings_in(tree)
    imports = set()
    uses_node = False
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom):
            imports |= {(node.module or "").split(".")[-1]} | {a.name for a in node.names}
        elif isinstance(node, ast.Import):
            imports |= {a.name.split(".")[-1] for a in node.names}
        elif isinstance(node, ast.Call):
            func_name = node.func.attr if isinstance(node.func, ast.Attribute) else (
                node.func.id if isinstance(node.func, ast.Name) else ""
            )
            if func_name == "which" and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, ast.Constant) and arg0.value in _NODE_BINARIES:
                    uses_node = True
            if func_name in ("run", "Popen", "check_output", "check_call") and node.args:
                arg0 = node.args[0]
                if isinstance(arg0, (ast.List, ast.Tuple)) and arg0.elts:
                    first = arg0.elts[0]
                    if isinstance(first, ast.Constant) and first.value in _NODE_BINARIES:
                        uses_node = True
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and node not in docs:
            if any(marker in node.value for marker in _NODE_MODULE_MARKERS):
                uses_node = True
        elif isinstance(node, ast.Attribute) and node.attr == "vitest_collect":
            uses_node = True
    return imports & stems, uses_node


@functools.lru_cache(maxsize=4)
def _scan_test_graph(tree_root: Path = ROOT) -> tuple[list[str], set[str], set[str]]:
    """-> (discovered test modules, db-reaching test stems, node-requiring stems)."""
    road_suite = _load_road_suite()
    discovered = road_suite.discover(str(tree_root))
    folder = tree_root / road_suite.TESTS
    stems = {p.stem for p in folder.glob("*.py")}
    direct_imports = {}
    direct_node = set()
    for stem in stems:
        imps, uses_node = _ast_imports_and_node_use(folder / f"{stem}.py", stems)
        direct_imports[stem] = imps
        if uses_node:
            direct_node.add(stem)

    def reaches(stem: str, targets: set[str], seen: set[str]) -> bool:
        if stem in targets:
            return True
        seen.add(stem)
        return any(reaches(dep, targets, seen) for dep in direct_imports[stem] - seen)

    db_target = {road_suite.HELPER}
    db_stems = {m for m in discovered if reaches(m, db_target, set())}
    node_stems = {s for s in stems if reaches(s, direct_node, set())}
    return discovered, db_stems, node_stems


def _node_requiring_stems(tree_root: Path = ROOT) -> set[str]:
    return set(_scan_test_graph(tree_root)[2])


def _db_modules_requiring_node(tree_root: Path = ROOT) -> list[str]:
    discovered, db_stems, node_stems = _scan_test_graph(tree_root)
    return [m for m in discovered if m in db_stems and m in node_stems]


def _step_run_lines(step: str) -> list[str]:
    lines = step.splitlines()
    for i, line in enumerate(lines):
        m = re.match(r"^(?:        )?run: *(.*)$", line)
        if not m:
            continue
        rest = m.group(1).strip()
        if rest not in ("|", ">", "|-", ">-"):
            return [rest] if rest else []
        out = []
        for sub in lines[i + 1:]:
            if sub.strip() and not sub.startswith("          "):
                break
            out.append(sub.strip())
        return out
    return []


def _suite_runs_database_only(suite_block: str) -> bool:
    """Whether `suite` invokes `road/suite.py run` with `--database-only` (parsed as shell tokens)."""
    cmds = []
    for step in re.split(r"^      - ", suite_block, flags=re.M)[1:]:
        for line in _step_run_lines(step):
            tokens = shlex.split(line, comments=True)
            if "road/suite.py" in tokens and "run" in tokens:
                cmds.append(tokens)
    if len(cmds) != 1:
        raise AssertionError(f"suite must have exactly one `road/suite.py run` command, found {len(cmds)}")
    return "--database-only" in cmds[0]


def _suite_runs_npm_ci(suite_block: str) -> bool:
    for step in re.split(r"^      - ", suite_block, flags=re.M)[1:]:
        for line in _step_run_lines(step):
            tokens = shlex.split(line, comments=True)
            if len(tokens) >= 2 and tokens[0] == "npm" and tokens[1] == "ci":
                return True
    return False


class ShippingRuntimes(unittest.TestCase):
    def image_version(self, image):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        tags = re.findall(rf"^FROM +(?:--\S+ +)*{image}:(\d+(?:\.\d+)*)(?=[-@\s]|$)",
                          dockerfile, re.M | re.I)
        self.assertEqual(len(tags), 1, f"Dockerfile must name one versioned {image} base image")
        return tags[0]

    def _setup_versions(self, job_block: str, job: str, image: str) -> list[str]:
        versions = []
        for step in re.split(r"^      - ", job_block, flags=re.M)[1:]:
            if re.search(rf"^(?:        )?uses: actions/setup-{image}@", step, re.M):
                pin = re.search(rf"^          {image}-version: *(.*?) *(?:#.*)?$", step, re.M)
                self.assertIsNotNone(pin, f"{job} must set {image}-version")
                versions.append(pin[1].strip("'\x22"))
        return versions

    def _assert_workflow_runtimes(self, workflow: str, *, subtests: bool = False):
        # Read the job blocks and setup steps by their indentation in checks.yml.
        blocks = re.split(r"^  ([\w-]+): *$", workflow.split("\njobs:\n", 1)[1], flags=re.M)
        jobs = dict(zip(blocks[1::2], blocks[2::2]))
        python_version = self.image_version("python")
        node_version = self.image_version("node")
        ctx = lambda **kw: self.subTest(**kw) if subtests else contextlib.nullcontext()  # noqa: E731

        for job in PRODUCT_JOBS:
            with ctx(job=job, runtime="python"):
                self.assertEqual(self._setup_versions(jobs[job], job, "python"), [python_version],
                                 f"{job} must use the image's python")

        for job in NODE_REQUIRED_JOBS:
            with ctx(job=job, runtime="node"):
                self.assertEqual(self._setup_versions(jobs[job], job, "node"), [node_version],
                                 f"{job} must use the image's node")

        with ctx(job="suite", runtime="node"):
            node_versions = self._setup_versions(jobs["suite"], "suite", "node")
            if _suite_runs_database_only(jobs["suite"]):
                self.assertEqual(node_versions, [],
                                 "suite --database-only must not install actions/setup-node")
                self.assertFalse(_suite_runs_npm_ci(jobs["suite"]),
                                 "suite --database-only must not run npm ci")
                self.assertEqual(_db_modules_requiring_node(), [],
                                 "suite --database-only has no Node, so no DB test module may require Node")
            else:
                self.assertEqual(node_versions, [node_version],
                                 "suite must use the image's node when not running --database-only")

    def test_each_product_job_uses_the_images_python_and_node(self):
        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        self._assert_workflow_runtimes(workflow, subtests=True)

    def test_database_only_suite_mode_is_fail_closed_in_both_states(self):
        # Prove the AST Node detector is non-vacuous on the real tree.
        detected = _node_requiring_stems()
        for expected in ("test_reason_visible", "test_member_surface_floor",
                         "test_console_panel_sentences", "web_marks"):
            self.assertIn(expected, detected)
        self.assertEqual(_db_modules_requiring_node(), [],
                         "no database test module may require Node or web/node_modules")

        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        node_block = (
            "      - uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n"
            "        with:\n"
            '          node-version: "26"\n'
            "      - name: Install the console syntax toolchain\n"
            "        run: npm ci\n"
            "        working-directory: web\n"
        )
        run_plain = '        run: python3 road/suite.py run --tree . --job "$GROUP" --workers 2\n'
        run_db = '        run: python3 road/suite.py run --tree . --job "$GROUP" --workers 2 --database-only\n'

        if run_plain in workflow:
            pre_patch = workflow
            post_patch = workflow.replace(node_block, "", 1).replace(run_plain, run_db, 1)
        else:
            post_patch = workflow
            pre_patch = workflow.replace(
                "      - name: Pull the test database's image\n",
                node_block + "      - name: Pull the test database's image\n",
                1,
            ).replace(run_db, run_plain, 1)

        # Both valid lockstep states pass.
        self._assert_workflow_runtimes(pre_patch)
        self._assert_workflow_runtimes(post_patch)

        # Pre-patch without Node in suite must FAIL.
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(pre_patch.replace(node_block, "", 1))

        # Comment-spoofed --database-only without Node must FAIL.
        spoofed = post_patch.replace(run_db, run_plain.rstrip("\n") + "  # --database-only\n", 1)
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(spoofed)

        # Post-patch that leaves setup-node or npm ci in suite must FAIL.
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(pre_patch.replace(run_plain, run_db, 1))
        npm_only = post_patch.replace(
            "      - name: Pull the test database's image\n",
            "      - name: Install the console syntax toolchain\n        run: npm ci\n        working-directory: web\n"
            "      - name: Pull the test database's image\n",
            1,
        )
        with self.assertRaises(AssertionError):
            self._assert_workflow_runtimes(npm_only)

        # Post-patch when a DB module requires Node must FAIL.
        with patch(f"{__name__}._db_modules_requiring_node", return_value=["test_hypothetical_db_node"]):
            with self.assertRaises(AssertionError):
                self._assert_workflow_runtimes(post_patch)

    def test_the_package_floor_matches_the_images_python_minor(self):
        image_minor = ".".join(self.image_version("python").split(".")[:2])
        with (ROOT / "packages/spine/pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["requires-python"], f">={image_minor}")


if __name__ == "__main__":
    unittest.main()
