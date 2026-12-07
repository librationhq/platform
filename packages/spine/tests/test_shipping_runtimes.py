"""The required product checks run on the runtimes named by the image."""
import contextlib
from pathlib import Path
import re
import sys
import tomllib
import unittest


ROOT = Path(__file__).resolve().parents[3]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from road import test_checks as road_checks  # noqa: E402

PRODUCT_JOBS = ("fast", "suite", "fixed")
NODE_REQUIRED_JOBS = ("fast", "fixed")


class ShippingRuntimes(unittest.TestCase):
    def image_version(self, image):
        dockerfile = (ROOT / "Dockerfile").read_text(encoding="utf-8")
        tags = re.findall(rf"^FROM +(?:--\S+ +)*{image}:(\d+(?:\.\d+)*)(?=[-@\s]|$)",
                          dockerfile, re.M | re.I)
        self.assertEqual(len(tags), 1, f"Dockerfile must name one versioned {image} base image")
        return tags[0]

    def _setup_versions(self, job_dict: dict, job: str, image: str) -> list[str]:
        versions = []
        prefix = f"actions/setup-{image}@"
        for step in job_dict.get("steps") or []:
            uses = step.get("uses") if isinstance(step, dict) else None
            if isinstance(uses, str) and uses.startswith(prefix):
                self.assertNotIn("if", step, f"{job} setup-{image} step must not be conditional")
                with_map = step.get("with") if isinstance(step.get("with"), dict) else {}
                version = with_map.get(f"{image}-version")
                self.assertIsNotNone(version, f"{job} must set {image}-version")
                versions.append(str(version))
        return versions

    def _assert_workflow_runtimes(self, workflow: str, *, subtests: bool = False):
        tree = road_checks.load_workflow(workflow)
        jobs = tree["jobs"]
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
            if road_checks.suite_is_database_only(workflow, python_version=python_version):
                self.assertEqual(node_versions, [],
                                 "suite --database-only must not install actions/setup-node")
            else:
                self.assertEqual(node_versions, [node_version],
                                 "suite must use the image's node when not running --database-only")

    def test_each_product_job_uses_the_images_python_and_node(self):
        workflow = (ROOT / ".github/workflows/checks.yml").read_text(encoding="utf-8")
        self._assert_workflow_runtimes(workflow, subtests=True)

    def test_suite_closed_allowlist_passes_both_states_and_refuses_mutations(self):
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
        if road_checks.suite_is_database_only(workflow):
            post = workflow
            pre = workflow.replace(
                "      - name: Pull the test database's image\n",
                node_block + "      - name: Pull the test database's image\n",
                1,
            ).replace(run_db, run_plain, 1)
        else:
            pre = workflow
            post = workflow.replace(node_block, "", 1).replace(run_plain, run_db, 1)

        self._assert_workflow_runtimes(pre)
        self._assert_workflow_runtimes(post)

        def mutate_suite(text, old, new):
            head, sep, tail = text.partition("\n  suite:\n")
            self.assertTrue(sep and old in tail, f"suite target missing: {old!r}")
            return head + sep + tail.replace(old, new, 1)

        for label, bad in (
            ("no_node_without_db_only", mutate_suite(pre, node_block, "")),
            ("node_with_db_only", mutate_suite(pre, run_plain, run_db)),
            ("extra_step", mutate_suite(post, "      - name: Pull the test", "      - name: Extra\n        run: npm ci\n      - name: Pull the test")),
            ("step_shell_override", mutate_suite(post, run_db, "        shell: node {0}\n" + run_db)),
            ("step_if_false", mutate_suite(post, "      - name: One job of the suite\n", "      - name: One job of the suite\n        if: false\n")),
            ("job_defaults", mutate_suite(post, "    runs-on: ubuntu-latest\n    timeout-minutes: 30\n",
                                          "    runs-on: ubuntu-latest\n    timeout-minutes: 30\n    defaults:\n      run:\n        shell: sh\n")),
            ("redir_spoof", mutate_suite(post, run_db, run_plain.rstrip("\n") + " > --database-only\n")),
            ("top_env_bash_env", post.replace("env:\n  ROAD_MODE: NO-QUEUE\n", "env:\n  ROAD_MODE: NO-QUEUE\n  BASH_ENV: /tmp/x\n", 1)),
            ("job_if_false", mutate_suite(post, "    if: needs.tier.outputs.run_suite == 'true'\n", "    if: false\n")),
            ("legacy_setup_node_if_false", mutate_suite(
                pre,
                "      - uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n",
                "      - if: false\n        uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n")),
            ("fast_setup_node_if_false", pre.replace(
                "      - uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n        with:\n          node-version: \"26\"\n      - name: Install the console syntax toolchain\n        run: npm ci\n        working-directory: tree/web\n",
                "      - if: false\n        uses: actions/setup-node@49933ea5288caeca8642d1e84afbd3f7d6820020  # v4.4.0\n        with:\n          node-version: \"26\"\n      - name: Install the console syntax toolchain\n        run: npm ci\n        working-directory: tree/web\n", 1)),
            ("checkout_extra_with", mutate_suite(
                post,
                "          persist-credentials: false\n      - uses: actions/setup-python@",
                "          persist-credentials: false\n          ref: evil\n      - uses: actions/setup-python@")),
        ):
            with self.subTest(label=label), self.assertRaises(AssertionError):
                self._assert_workflow_runtimes(bad)

    def test_the_package_floor_matches_the_images_python_minor(self):
        image_minor = ".".join(self.image_version("python").split(".")[:2])
        with (ROOT / "packages/spine/pyproject.toml").open("rb") as metadata:
            project = tomllib.load(metadata)["project"]
        self.assertEqual(project["requires-python"], f">={image_minor}")


if __name__ == "__main__":
    unittest.main()
