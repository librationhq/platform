"""Adversarial attack witness for PR #1708 Round 5 (head 24fb503e4874).

Demonstrates two blocking guard bypasses:
1. road/dependencies.py::PIN allows distribution names starting with '-' (and non-PEP-508
   leading punctuation), so pip option lines such as `-rextra==0 --hash=sha256:...` and
   `-fwheels==0 --hash=sha256:...` pass locked_wheels() and check_locks(), while real pip
   executes the injected option line and ignores its --hash argument (loading unchecked
   requirements files, overriding --only-binary=:all: via --no-binary, or adding find-links).
2. packages/spine/tests/test_health_seam.py::DockerfileDeclaration admits pip override
   environment variables outside its 6-item denylist (including PIP_REQUIREMENT,
   PIP_NO_BINARY, PIP_CONSTRAINT, PIP_NO_DEPS, PIP_PRE, PIP_NO_REQUIRE_HASHES), shell
   `export PIP_*=...` inside RUN, shell control-keyword prefixes (`if/then`, `for/do`, `!`),
   combined Python flags with separate `-W` arg (`python3 -BW ignore -m pip install`), and
   line-continued `ht\\ntpx==0.28.1` in requirements-runtime.txt.
"""
import importlib.util
import os
from pathlib import Path
import sys
import tempfile
import types
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import dependencies  # noqa: E402


DIGEST_A = "a" * 64
DIGEST_B = "b" * 64
DIGEST_C = "c" * 64
LOCK_HEADER = "--require-hashes\n--only-binary=:all:\n"
VALID_PIN = f"example==1.0 --hash=sha256:{DIGEST_A}\n"
VALID_DOCKERFILE = (
    f"FROM node:26-slim@sha256:{DIGEST_A} AS console\n"
    f"FROM python:3.14-slim@sha256:{DIGEST_B}\n"
)
VALID_DB = f'IMAGE = "pgvector/pgvector:pg18@sha256:{DIGEST_C}"\n'


def _load_health_seam_module():
    """Load packages/spine/tests/test_health_seam.py without needing DB packages for static tests."""
    path = ROOT / "packages" / "spine" / "tests" / "test_health_seam.py"
    spec = importlib.util.spec_from_file_location("_attack_1708_health_seam", path)
    mod = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(mod)
        return mod
    except ModuleNotFoundError:
        fake_psycopg = types.ModuleType("psycopg")
        fake_hs = types.ModuleType("packages.spine.understand.health_store")
        fake_hs.HEALTH_PROVIDER = "anthropic"
        fake_hs.health_provider = lambda conn: "anthropic"
        fake_router = types.ModuleType("packages.spine.understand.router")
        fake_router.PROVIDERS = {
            "anthropic": types.SimpleNamespace(key_env="ANTHROPIC_API_KEY"),
        }
        with patch.dict(
            sys.modules,
            {
                "psycopg": fake_psycopg,
                "packages.spine.understand.health_store": fake_hs,
                "packages.spine.understand.router": fake_router,
            },
        ):
            spec.loader.exec_module(mod)
        return mod


class AttackPR1708Round5(unittest.TestCase):
    def _make_tree(self, root):
        for rel, content in (
            ("road/requirements.txt", LOCK_HEADER + VALID_PIN),
            ("packages/spine/requirements-runtime.txt", LOCK_HEADER + VALID_PIN),
            ("Dockerfile", VALID_DOCKERFILE),
            ("packages/spine/tests/db_util.py", VALID_DB),
        ):
            dest = root / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(content, encoding="utf-8")

    def test_locked_wheels_rejects_leading_dash_pip_options_and_non_pep508_names(self):
        with tempfile.TemporaryDirectory() as td:
            tree = Path(td)
            self._make_tree(tree)
            # Positive control: clean locks pass.
            self.assertEqual(dependencies.check_locks(tree)[0], "ok")

            payloads = (
                ("short -r recursive lock include", f"-rextra==0 --hash=sha256:{DIGEST_A}\n"),
                ("continued short -r include", f"-\\\nrextra==0 --hash=sha256:{DIGEST_A}\n"),
                ("short -c constraint file", f"-cconst==0 --hash=sha256:{DIGEST_A}\n"),
                ("short -f find-links", f"-fwheels==0 --hash=sha256:{DIGEST_A}\n"),
                ("short -e editable", f"-epkg==0 --hash=sha256:{DIGEST_A}\n"),
                ("long --no-binary option", f"--no-binary==0 --hash=sha256:{DIGEST_A}\n"),
                ("long --find-links option", f"--find-links==0 --hash=sha256:{DIGEST_A}\n"),
                ("long --trusted-host option", f"--trusted-host==0 --hash=sha256:{DIGEST_A}\n"),
                ("long --extra-index-url option", f"--extra-index-url==0 --hash=sha256:{DIGEST_A}\n"),
                ("long --index-url option", f"--index-url==0 --hash=sha256:{DIGEST_A}\n"),
                ("leading dot name", f".==0 --hash=sha256:{DIGEST_A}\n"),
                ("double dot name", f"..==0 --hash=sha256:{DIGEST_A}\n"),
                ("leading underscore name", f"_bad==0 --hash=sha256:{DIGEST_A}\n"),
                ("trailing dash name", f"bad-==0 --hash=sha256:{DIGEST_A}\n"),
                ("dash-only name", f"---==0 --hash=sha256:{DIGEST_A}\n"),
            )
            for lock_rel in dependencies.LOCKS:
                lock_path = tree / lock_rel
                for label, extra in payloads:
                    with self.subTest(lock=lock_rel, payload=label):
                        lock_path.write_text(LOCK_HEADER + VALID_PIN + extra, encoding="utf-8")
                        with self.assertRaises(
                            ValueError,
                            msg=f"locked_wheels() accepted {label!r} in {lock_rel}",
                        ):
                            dependencies.locked_wheels(lock_path)
                        verdict, detail = dependencies.check_locks(tree)
                        self.assertEqual(
                            verdict,
                            "FAIL",
                            f"check_locks() accepted {label!r} in {lock_rel}: {detail}",
                        )
                lock_path.write_text(LOCK_HEADER + VALID_PIN, encoding="utf-8")

    def test_dockerfile_declaration_rejects_pip_env_shell_control_python_bw_and_continued_httpx(self):
        health_seam = _load_health_seam_module()
        decl = health_seam.DockerfileDeclaration()
        req_dest = "/tmp/spine-requirements.txt"
        good_args = (
            "--no-cache-dir --require-hashes "
            "--report /usr/local/share/spine-runtime-install.json "
            f"-r {req_dest}"
        )
        base_valid = f"RUN pip install {good_args}\n"
        # Positive control: canonical install line passes.
        decl._validate_dockerfile_pip_installs(base_valid, req_dest)

        bypass_dockerfiles = (
            ("ENV PIP_REQUIREMENT", f"ENV PIP_REQUIREMENT=/app/extra.txt\n{base_valid}"),
            ("ARG PIP_REQUIREMENT", f"ARG PIP_REQUIREMENT=/app/extra.txt\n{base_valid}"),
            ("ENV PIP_NO_BINARY", f"ENV PIP_NO_BINARY=:all:\n{base_valid}"),
            ("ENV PIP_CONSTRAINT", f"ENV PIP_CONSTRAINT=/app/constraints.txt\n{base_valid}"),
            ("ENV PIP_NO_DEPS", f"ENV PIP_NO_DEPS=1\n{base_valid}"),
            ("ENV PIP_PRE", f"ENV PIP_PRE=1\n{base_valid}"),
            ("ENV PIP_NO_REQUIRE_HASHES", f"ENV PIP_NO_REQUIRE_HASHES=1\n{base_valid}"),
            (
                "RUN export PIP_EXTRA_INDEX_URL",
                f"RUN export PIP_EXTRA_INDEX_URL=https://example.invalid/simple && pip install {good_args}\n",
            ),
            (
                "RUN export PIP_REQUIRE_HASHES",
                f"RUN export PIP_REQUIRE_HASHES=0 && pip install {good_args}\n",
            ),
            (
                "RUN if/then pip install",
                base_valid + "RUN if true; then pip install httpx==0.28.1; fi\n",
            ),
            (
                "RUN for/do pip install",
                base_valid + "RUN for x in 1; do pip install httpx==0.28.1; done\n",
            ),
            (
                "RUN negated ! pip install",
                base_valid + "RUN ! pip install httpx==0.28.1\n",
            ),
            (
                "RUN python3 -BW ignore -m pip install",
                base_valid + "RUN python3 -BW ignore -m pip install httpx==0.28.1\n",
            ),
        )
        for label, bad_dockerfile in bypass_dockerfiles:
            with self.subTest(bypass=label), self.assertRaises(
                AssertionError,
                msg=f"DockerfileDeclaration accepted bypass {label!r}",
            ):
                decl._validate_dockerfile_pip_installs(bad_dockerfile, req_dest)

        # Line-continued httpx in requirements-runtime.txt is accepted by locked_wheels()
        # and pip, so test_the_test_only_dep_is_NOT_INSTALLED_in_the_image must reject it.
        with tempfile.TemporaryDirectory() as td:
            fake_repo = Path(td)
            (fake_repo / "Dockerfile").write_text(
                (ROOT / "Dockerfile").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            rt_lock = fake_repo / "packages" / "spine" / "requirements-runtime.txt"
            rt_lock.parent.mkdir(parents=True, exist_ok=True)
            rt_lock.write_text(
                LOCK_HEADER + VALID_PIN + f"ht\\\ntpx==0.28.1 --hash=sha256:{DIGEST_B}\n",
                encoding="utf-8",
            )
            self.assertIn("httpx", dependencies.locked_wheels(rt_lock))
            with patch.object(health_seam, "REPO", fake_repo):
                with self.assertRaises(
                    AssertionError,
                    msg="test_the_test_only_dep_is_NOT_INSTALLED_in_the_image missed line-continued httpx",
                ):
                    decl.test_the_test_only_dep_is_NOT_INSTALLED_in_the_image()


if __name__ == "__main__":
    unittest.main()
