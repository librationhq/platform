#!/usr/bin/env python3
"""road/test_attack_3874_r1_5af37f7d_v1.py: independent adversarial witness for PR #3874 Round 1
(`5af37f7de1ded1835ed9ac62c05060efa9fe9ff4`, standalone migration probes with main-tip enrollment
and Wall-9 blocking, #701).

Fictional data only (repository `o/r`, logins `the-maker`, emails at `example.edu`, fictional table
`spine.example_events`); zero network, zero database, zero wall-clock sleeps; standard library only
(Python 3.12 and 3.14).

Witnesses five blocking defects introduced by PR #3874:
  1. Guest-image oracle allowlist breakage (`db/apply_harness.py:58-71, 893-944`): PR #3874 adds
     23 new closed-AST allowlist violations directly to `db/apply_harness.py` (`ast.Yield`,
     `import ast`, `import re`, `import runpy`, `from road.tier import APPLY_PROBE_NAME`,
     `callable`, and 16 disallowed attributes including `runpy.run_path` / `ast.parse`), causing
     `road/runner/guest-image/provision_image.oracle_ref()` to reject `db/apply_harness.py` even
     after isolating main's single pre-existing `check.count("::text")` site.
  2. Silent no-op probe execution (`db/apply_harness.py:928-940`): `run_migration_probes()` checks
     only `callable(probe)` and discards the return value, so a generator probe (`yield`) or
     `async def` probe containing `assert False` never executes a single line of its body and
     silently succeeds (`db-apply: GREEN` empty witness).
  3. Wall-6 founder-path and non-portable-name disclosure (`road/decide.py:423-425, 444-446,
     456-463`): `_require_probe_enrollment()` interpolates raw `{path}` and `{pending}` into its
     `ValueError` diagnostics printed to `road.yml` stderr, leaking both `WALL-FOUNDER` path names
     and non-portable Unicode 16.0 names (`PortableNameError`) that `tier.py` and `decide.py`
     redact everywhere else.
  4. Speculative `--trust-at` enrollment bypass (`road/decide.py:447-449`): `_require_probe_enrollment()`
     derives `existing` solely from `diff(start, head)` without checking `policy_base` (`trust_at`).
     When an unmerged speculative predecessor deletes an unenrolled probe that exists on `main`
     (`trust_at`) and the candidate re-adds a modified probe, `decide.tier_flags(...,
     require_probe_enrollment=True)` and `decide.py plan --trust-at <main>` fail open (`rc=0`).
  5. Probe-named directory bypass of Wall-9 speculative isolation and enrollment
     (`road/decide.py:416-417, 726-743`): `_touches_wall_9()` (`"/" not in candidate[3:]`) and
     `_require_probe_enrollment()` (`os.path.dirname(path) == "db"`) miss paths such as
     `db/apply_probe_dir.py/evil.py`, allowing a speculative predecessor that plants a directory
     inside `db/apply_probe_*.py` (crashing `apply_harness.py`) to pass `decide.bind()` without
     `predecessor_wall` and pass `decide.py plan --event pull_request_target` (`rc=0`).
"""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
import warnings

HERE = Path(__file__).resolve().parent
REPO = HERE.parent
if str(HERE) not in sys.path:
    sys.path.insert(0, str(HERE))

import codeowners  # noqa: E402
import decide  # noqa: E402
import tier  # noqa: E402


GIT_ENV = {
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_NO_LAZY_FETCH": "1",
}


def _git_bytes(repo, *args, stdin=None):
    return subprocess.run(
        ["git", "-C", str(repo), *args],
        input=stdin,
        capture_output=True,
        check=True,
        env={**os.environ, **GIT_ENV},
    ).stdout


def _git(repo, *args):
    return _git_bytes(repo, *args).decode("utf-8").strip()


def _hash_blob(repo, data):
    return _git_bytes(repo, "hash-object", "-w", "--stdin", stdin=data).decode("ascii").strip()


def _mktree(repo, entries):
    payload = b"".join(
        f"{mode} {kind} {sha}\t".encode("ascii") + name + b"\x00"
        for mode, kind, sha, name in entries
    )
    return _git_bytes(repo, "mktree", "-z", stdin=payload).decode("ascii").strip()


def _commit_tree(repo, tree_sha, parents, msg):
    cmd = ["git", "-C", str(repo), "commit-tree", tree_sha]
    for parent in parents:
        cmd += ["-p", parent]
    cmd += ["-m", msg]
    env = {
        **os.environ,
        **GIT_ENV,
        "GIT_AUTHOR_NAME": "reviewer",
        "GIT_AUTHOR_EMAIL": "reviewer@example.edu",
        "GIT_COMMITTER_NAME": "reviewer",
        "GIT_COMMITTER_EMAIL": "reviewer@example.edu",
    }
    return subprocess.run(cmd, capture_output=True, text=True, check=True, env=env).stdout.strip()


def _commit(repo, msg, files):
    for rel, content in files.items():
        path = Path(repo) / rel
        if content is None:
            if path.exists() or path.is_symlink():
                path.unlink()
        elif isinstance(content, tuple) and content[0] == "symlink":
            path.parent.mkdir(parents=True, exist_ok=True)
            if path.exists() or path.is_symlink():
                path.unlink()
            os.symlink(content[1], path)
        else:
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content, encoding="utf-8")
    _git(repo, "add", "-A")
    _git(
        repo,
        "-c",
        "user.name=reviewer",
        "-c",
        "user.email=reviewer@example.edu",
        "commit",
        "-q",
        "--allow-empty",
        "-m",
        msg,
    )
    return _git(repo, "rev-parse", "HEAD")


def _run_plan(repo, road_dir, *args):
    env = {k: v for k, v in os.environ.items() if not k.startswith("GITHUB_")}
    env.update(GIT_ENV)
    return subprocess.run(
        [sys.executable, "-B", str(Path(road_dir) / "decide.py"), "plan", *args, "--repo", str(repo)],
        capture_output=True,
        text=True,
        env=env,
    )


def _load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TestApplyHarnessOracleAllowlistAndExecution(unittest.TestCase):
    """Findings 1 & 2: db/apply_harness.py must remain valid under guest-image oracle_ref()
    and run_migration_probes() must never silently pass unexecuted generator/async probes."""

    def test_apply_harness_preserves_guest_image_oracle_ref_allowlist(self):
        guest_dir = HERE / "runner" / "guest-image"
        inserted = False
        if str(guest_dir) not in sys.path:
            sys.path.insert(0, str(guest_dir))
            inserted = True
        try:
            database_image = _load_module("_attack_database_image", guest_dir / "database_image.py")
            provision_image = _load_module("_attack_provision_image", guest_dir / "provision_image.py")
        finally:
            if inserted and str(guest_dir) in sys.path:
                sys.path.remove(str(guest_dir))

        shared = database_image.database_ref((REPO / "packages/spine/tests/db_util.py").read_bytes())
        harness_bytes = (REPO / "db/apply_harness.py").read_bytes()
        # Isolate PR #3874's own changes from main's single pre-existing `check.count("::text")` call.
        isolated_bytes = harness_bytes.replace(
            b'check.count("::text")',
            b'(len(check.split("::text")) - 1)',
            1,
        )
        self.assertEqual(
            provision_image.oracle_ref(isolated_bytes, shared),
            shared,
            "db/apply_harness.py violates road/runner/guest-image/database_image.py's closed AST allowlist",
        )

    def test_run_migration_probes_refuses_generator_and_async_silent_noops(self):
        harness = _load_module("_attack_apply_harness", REPO / "db/apply_harness.py")

        # Positive control: an ordinary synchronous probe runs and invokes query().
        with tempfile.TemporaryDirectory() as folder:
            (Path(folder) / "apply_probe_sync.py").write_text(
                "def probe(query):\n    query('SELECT 1')\n",
                encoding="utf-8",
            )
            seen = []
            harness.run_migration_probes(seen.append, folder)
            self.assertEqual(seen, ["SELECT 1"])

        # Attack 2a & 2b: generator and async def probes containing failing assertions MUST fail,
        # never silently returning with zero assertions executed.
        cases = (
            ("generator", "def probe(query):\n    assert False, 'generator probe never ran'\n    yield\n"),
            ("async_def", "async def probe(query):\n    assert False, 'async probe never ran'\n"),
            (
                "callable_returning_generator",
                "class Probe:\n"
                "    def __call__(self, query):\n"
                "        assert False, 'callable generator probe never ran'\n"
                "        yield\n"
                "probe = Probe()\n",
            ),
        )
        for label, source in cases:
            with self.subTest(kind=label):
                with tempfile.TemporaryDirectory() as folder:
                    (Path(folder) / "apply_probe_noop.py").write_text(source, encoding="utf-8")
                    ran = []
                    with warnings.catch_warnings():
                        warnings.simplefilter("ignore", RuntimeWarning)
                        with self.assertRaises(
                            (ValueError, AssertionError, TypeError),
                            msg=f"{label} probe silently passed without executing its body",
                        ):
                            harness.run_migration_probes(ran.append, folder)
                    self.assertEqual(ran, [])


class TestProbeEnrollmentRedactionAndSpeculativeHardening(unittest.TestCase):
    """Findings 3, 4 & 5: Wall-6 path redaction, speculative --trust-at delete+readd bypass,
    and probe-named directory bypass of Wall-9 speculative isolation and enrollment."""

    def _init_repo(self, tmp, *, map_text=None):
        repo = Path(tmp) / "repo"
        repo.mkdir()
        _git(repo, "init", "-q", "-b", "main")
        road_dir = Path(tmp) / "road"
        shutil.copytree(HERE, road_dir, ignore=shutil.ignore_patterns("__pycache__"))
        if map_text is None:
            map_text = (HERE / "path_map.toml").read_text(encoding="utf-8")
        else:
            (road_dir / "path_map.toml").write_text(map_text, encoding="utf-8")
        owners_text = codeowners.render(tier.load_map(str(road_dir / "path_map.toml")))
        base = _commit(
            repo,
            "baseline",
            {
                "road/path_map.toml": map_text,
                ".github/CODEOWNERS": owners_text,
            },
        )
        return repo, road_dir, base

    def test_probe_enrollment_redacts_founder_walled_and_non_portable_paths(self):
        # Finding 3a (real unmodified road/path_map.toml): non-portable Unicode 16.0 character
        # (assigned after UCD 15.0; tier.py forbids printing the name or character because it may
        # belong to the founder).
        with tempfile.TemporaryDirectory() as tmp:
            repo, road_dir, base = self._init_repo(tmp)
            secret_token = "private_probe_marker"
            non_portable = f"db/apply_probe_{secret_token}_\U0001fae9.py"
            head = _commit(repo, "add non-portable probe", {non_portable: "x = 1\n"})
            res = _run_plan(
                repo,
                road_dir,
                "--event",
                "pull_request_target",
                "--for",
                "road",
                "--base",
                base,
                "--head",
                head,
                "--trust-at",
                base,
            )
            self.assertNotEqual(res.returncode, 0, res.stdout + res.stderr)
            combined = res.stdout + res.stderr
            self.assertNotIn(
                secret_token,
                combined,
                f"non-portable probe path name leaked in decide.py output:\n{combined}",
            )
            self.assertNotIn(
                "1fae9",
                combined.lower(),
                f"non-portable code point leaked in decide.py output:\n{combined}",
            )

        # Finding 3b (fictional WALL-FOUNDER rule in isolated temp repo): WALL-FOUNDER paths
        # under db/apply_probe_*.py must never appear verbatim in stderr across invalid-name,
        # symlink, and unenrolled-edit refusals.
        with tempfile.TemporaryDirectory() as tmp:
            base_map = (HERE / "path_map.toml").read_text(encoding="utf-8")
            custom_map = base_map.replace(
                "rules = [\n",
                'rules = [\n  { glob = "**FICTIONAL_FOUNDER_TOKEN**", class = "WALL-FOUNDER" },\n',
                1,
            )
            repo, road_dir, base = self._init_repo(tmp, map_text=custom_map)
            token = "fictional_founder_token"

            # (i) Invalid uppercase filename matching WALL-FOUNDER.
            secret_a = "secret_alpha_probe"
            bad_name = f"db/apply_probe_FICTIONAL_FOUNDER_TOKEN_{secret_a}.py"
            c_bad = _commit(repo, "add founder-walled invalid probe", {bad_name: "x = 1\n"})
            r_bad = _run_plan(
                repo, road_dir, "--event", "pull_request_target", "--for", "road",
                "--base", base, "--head", c_bad, "--trust-at", base,
            )
            self.assertNotEqual(r_bad.returncode, 0)
            self.assertNotIn(secret_a, (r_bad.stdout + r_bad.stderr).lower(), r_bad.stderr)
            self.assertNotIn(bad_name.lower(), (r_bad.stdout + r_bad.stderr).lower(), r_bad.stderr)

            # (ii) Valid lowercase filename matching WALL-FOUNDER, symlinked.
            _git(repo, "checkout", "-q", "--detach", base)
            secret_b = "secret_beta_link"
            sym_name = f"db/apply_probe_{token}_{secret_b}.py"
            c_sym = _commit(repo, "add founder-walled symlink probe", {sym_name: ("symlink", "target.py")})
            r_sym = _run_plan(
                repo, road_dir, "--event", "pull_request_target", "--for", "road",
                "--base", base, "--head", c_sym, "--trust-at", base,
            )
            self.assertNotEqual(r_sym.returncode, 0)
            self.assertNotIn(secret_b, (r_sym.stdout + r_sym.stderr).lower(), r_sym.stderr)
            self.assertNotIn(sym_name.lower(), (r_sym.stdout + r_sym.stderr).lower(), r_sym.stderr)

            # (iii) Valid lowercase filename matching WALL-FOUNDER, edited without enrollment.
            _git(repo, "checkout", "-q", "--detach", base)
            secret_c = "secret_gamma_edit"
            edit_name = f"db/apply_probe_{token}_{secret_c}.py"
            c_add = _commit(repo, "add founder-walled probe", {edit_name: "v1\n"})
            c_edit = _commit(repo, "edit founder-walled probe", {edit_name: "v2\n"})
            r_edit = _run_plan(
                repo, road_dir, "--event", "pull_request_target", "--for", "road",
                "--base", c_add, "--head", c_edit, "--trust-at", c_add,
            )
            self.assertNotEqual(r_edit.returncode, 0)
            self.assertNotIn(secret_c, (r_edit.stdout + r_edit.stderr).lower(), r_edit.stderr)
            self.assertNotIn(edit_name.lower(), (r_edit.stdout + r_edit.stderr).lower(), r_edit.stderr)

    def test_probe_enrollment_refuses_speculative_delete_and_readd_against_trust_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, road_dir, base = self._init_repo(tmp)
            tip = _commit(repo, "add unenrolled probe on main", {"db/apply_probe_example.py": "v1\n"})
            pred_del = _commit(repo, "speculative pred deletes probe", {"db/apply_probe_example.py": None})
            cand_readd = _commit(repo, "candidate re-adds tampered probe", {"db/apply_probe_example.py": "v2_tampered\n"})

            # Positive control: a genuinely new probe absent from BOTH tip and pred_del is allowed.
            _git(repo, "checkout", "-q", "--detach", pred_del)
            cand_fresh = _commit(repo, "candidate adds genuinely new probe", {"db/apply_probe_fresh.py": "fresh\n"})
            r_ctrl = _run_plan(
                repo, road_dir, "--event", "merge_group", "--for", "road",
                "--base", pred_del, "--head", cand_fresh, "--bound-head", cand_fresh, "--trust-at", tip,
            )
            self.assertEqual(r_ctrl.returncode, 0, r_ctrl.stdout + r_ctrl.stderr)

            # Attack 4 (API): tier_flags with trust_at=tip MUST refuse unenrolled edit disguised as add.
            with self.assertRaisesRegex(ValueError, "probe enrollment"):
                decide.tier_flags(
                    str(repo), pred_del, cand_readd, trust_at=tip, require_probe_enrollment=True
                )

            # Attack 4 (CLI): decide.py plan --trust-at tip MUST fail closed (never rc=0).
            r_cli = _run_plan(
                repo, road_dir, "--event", "merge_group", "--for", "road",
                "--base", pred_del, "--head", cand_readd, "--bound-head", cand_readd, "--trust-at", tip,
            )
            self.assertNotEqual(
                r_cli.returncode,
                0,
                f"unenrolled probe delete+readd behind speculative pred passed plan:\n{r_cli.stdout}\n{r_cli.stderr}",
            )

    def test_speculative_wall_9_and_enrollment_block_probe_named_directory(self):
        # Positive control: a file in a normal subfolder under db/ is outside the standalone probe namespace.
        self.assertFalse(decide._touches_wall_9("db/nested/apply_probe_example.py"))

        # Attack 5a: _touches_wall_9 must flag directories named like a standalone migration probe
        # (raw and case-folded), because db/apply_harness.py globs `db/apply_probe_*.py`.
        for hostile in (
            "db/apply_probe_dir.py/evil.py",
            "db/APPLY_PROBE_dir.py/evil.py",
            "DB/apply_probe_dir.py/evil.py",
        ):
            with self.subTest(path=hostile):
                self.assertTrue(
                    decide._touches_wall_9(hostile),
                    f"_touches_wall_9({hostile!r}) returned False for a probe-named directory path",
                )

        # Attack 5b: end-to-end decide.bind() and decide.py plan must refuse a probe-named directory.
        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            repo = tmp_path / "repo"
            repo.mkdir()
            _git(repo, "init", "-q", "-b", "main")
            road_dir = tmp_path / "road"
            shutil.copytree(HERE, road_dir, ignore=shutil.ignore_patterns("__pycache__"))

            map_bytes = (HERE / "path_map.toml").read_bytes()
            owners_bytes = codeowners.render(tier.load_map(str(HERE / "path_map.toml"))).encode("utf-8")
            map_sha = _hash_blob(repo, map_bytes)
            owners_sha = _hash_blob(repo, owners_bytes)
            probe_sha = _hash_blob(repo, b"def probe(q):\n    pass\n")
            evil_sha = _hash_blob(repo, b"evil = 1\n")
            doc_sha = _hash_blob(repo, b"public guide\n")

            road_t = _mktree(repo, [("100644", "blob", map_sha, b"path_map.toml")])
            gh_t = _mktree(repo, [("100644", "blob", owners_sha, b"CODEOWNERS")])
            db_base_t = _mktree(repo, [("100644", "blob", probe_sha, b"apply_probe_base.py")])
            root_base = _mktree(repo, [
                ("040000", "tree", gh_t, b".github"),
                ("040000", "tree", db_base_t, b"db"),
                ("040000", "tree", road_t, b"road"),
            ])
            tip = _commit_tree(repo, root_base, [], "main tip")

            sub_t = _mktree(repo, [("100644", "blob", evil_sha, b"evil.py")])
            db_dir_t = _mktree(repo, [
                ("100644", "blob", probe_sha, b"apply_probe_base.py"),
                ("040000", "tree", sub_t, b"apply_probe_dir.py"),
            ])
            root_pred = _mktree(repo, [
                ("040000", "tree", gh_t, b".github"),
                ("040000", "tree", db_dir_t, b"db"),
                ("040000", "tree", road_t, b"road"),
            ])
            pred = _commit_tree(repo, root_pred, [tip], "pred plants probe-named directory (#1)")

            # PR plan must refuse a PR planting a directory inside the db/apply_probe_*.py namespace.
            r_plan = _run_plan(
                repo, road_dir, "--event", "pull_request_target", "--for", "road",
                "--base", tip, "--head", pred, "--trust-at", tip,
            )
            self.assertNotEqual(
                r_plan.returncode,
                0,
                f"pull_request_target plan admitted directory db/apply_probe_dir.py/evil.py:\n{r_plan.stdout}",
            )

            # Speculative bind() behind `pred` must refuse with predecessor_wall.
            docs_t = _mktree(repo, [("100644", "blob", doc_sha, b"guide.md")])
            root_pr = _mktree(repo, [
                ("040000", "tree", gh_t, b".github"),
                ("040000", "tree", db_base_t, b"db"),
                ("040000", "tree", docs_t, b"docs"),
                ("040000", "tree", road_t, b"road"),
            ])
            pr_head = _commit_tree(repo, root_pr, [tip], "harmless doc change")
            root_cand = _mktree(repo, [
                ("040000", "tree", gh_t, b".github"),
                ("040000", "tree", db_dir_t, b"db"),
                ("040000", "tree", docs_t, b"docs"),
                ("040000", "tree", road_t, b"road"),
            ])
            cand = _commit_tree(repo, root_cand, [pred], "harmless doc (#2)")

            _git(repo, "update-ref", "refs/heads/main", tip)
            _git(repo, "checkout", "-q", "--detach", tip)
            bare = tmp_path / "bare.git"
            _git(tmp_path, "clone", "--bare", "-q", str(repo), str(bare))
            _git(bare, "update-ref", "refs/pull/2/head", pr_head)
            _git(repo, "remote", "add", "origin", str(bare))
            _git(repo, "fetch", "-q", "origin", "main")

            pull = {
                "number": 2,
                "state": "open",
                "draft": False,
                "base": {"ref": "main"},
                "head": {"sha": pr_head},
                "user": {"login": "the-maker"},
            }
            prev = os.getcwd()
            os.chdir(repo)
            try:
                key, values = decide.bind(
                    f"refs/heads/gh-readonly-queue/main/pr-2-{pred}", pull, pred, cand
                )
            finally:
                os.chdir(prev)
            self.assertEqual(key, "predecessor_wall", f"expected predecessor_wall, got {key!r}: {values}")
            self.assertEqual(values, {"b": pred, "m": tip})


if __name__ == "__main__":
    unittest.main()
