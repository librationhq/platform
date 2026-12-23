#!/usr/bin/env python3
"""road/test_attack_3874_r1_5af37f7d_v2.py: independent adversarial witness for PR #3874 Round 1
(`5af37f7de1ded1835ed9ac62c05060efa9fe9ff4`, standalone migration probes with main-tip enrollment
and Wall-9 blocking, #701).

Fictional data only (repository `o/r`, login `the-maker`, email `reviewer@example.edu`);
zero network, zero database, zero wall-clock sleeps; standard library only (Python 3.12 and 3.14).

Witnesses three blocking defects:
  1. Wall-6 (`WALL-FOUNDER`) & non-portable path-name disclosure and `WALL-FOUNDER` execution
     (`road/decide.py:424-466`, `db/apply_harness.py:893-943`):
     (a) `_require_probe_enrollment()` interpolates raw probe paths into `ValueError` messages
         printed by `decide.py plan` to `stderr`, echoing raw `WALL-FOUNDER` (`**DOSSIER**`) and
         non-portable Unicode 16.0 filenames verbatim, breaching Wall 6 redaction (`road/tier.py:26,
         233-235`; `road/decide.py:376-393, 613-614`).
     (b) `_migration_probe_files()` in `db/apply_harness.py` never excludes `WALL-FOUNDER` paths
         (`tier.classify(f"db/{path.name}", m)[0] == "WALL-FOUNDER"`), so lowercase `**DOSSIER**`
         files (which Linux case-sensitive `!*DOSSIER*` sparse-checkout leaves on disk) are read by
         `declared_insert_only_tables()` and executed via `runpy.run_path()` in `run_migration_probes()`.
  2. Speculative Wall-9, enrollment, and pre-merge attack bypass via probe-named directories and
     folded probe twins (`road/decide.py:416-417, 726-743`, `road/tier.py:617`):
     (a) A directory at a probe name (`db/apply_probe_example.py/helper.py`) crashes both
         `db/apply_harness.py` and `test_schema_immutability.py` (`Path.glob("apply_probe_*.py")`
         matches directories and raises `ValueError`), yet `_touches_wall_9()` returns `False`,
         `decide.bind()` admits speculative queue entries behind a predecessor adding it,
         `_require_probe_enrollment()` skips it even on stale branches, and `tier.compute()` allows
         widened `PRODUCT` trust to waive pre-merge attack (`attack=False, attack_after_merge=True`).
     (b) Case/Unicode-folded twins of an existing unenrolled probe (`db/APPLY_PROBE_example.py`,
         `db/apply_probe_example.PY`, `db/apply_probe_example.py `, `db/apply_\\u200bprobe_example.py`)
         bypass `_require_probe_enrollment()` (`decide.py plan` exits 0 with `founder=no, approval=no`)
         and `tier.compute()`'s standalone-probe pre-merge attack lock (`attack=False` under widened
         trust), even though `_touches_wall_9()` already folds them into the probe namespace.
  3. Main-tip enrollment bypass when a speculative `base` ahead of `--trust-at` deletes an
     unenrolled probe (`road/decide.py:447-449`):
     `_require_probe_enrollment()` checks `changes[path] != "A"` against speculative `base` instead
     of checking whether `path` already exists in `policy_base` (`trust_rev`), so a candidate that
     re-adds a probe deleted by an unmerged predecessor passes `tier_flags(..., trust_at=tip,
     require_probe_enrollment=True)` and `decide.py plan --trust-at tip` with exit 0 and
     `founder=no, approval=no` without enrolling the probe.
"""
import importlib.util
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
if (HERE / "decide.py").is_file():
    ROAD_DIR = HERE
    REPO_ROOT = HERE.parent
else:
    REPO_ROOT = Path(os.environ.get("ROAD_TEST_ROOT", os.getcwd())).resolve()
    ROAD_DIR = REPO_ROOT / "road"

if str(ROAD_DIR) not in sys.path:
    sys.path.insert(0, str(ROAD_DIR))

import codeowners  # noqa: E402
import decide  # noqa: E402
import tier  # noqa: E402


def _clean_git_env():
    env = {k: v for k, v in os.environ.items() if k != "GIT_NO_LAZY_FETCH" and not k.startswith("GITHUB_")}
    env["GIT_CONFIG_GLOBAL"] = os.devnull
    env["GIT_CONFIG_NOSYSTEM"] = "1"
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    return env


def _git(repo, *args, stdin=None):
    return subprocess.run(
        [
            "git", "-C", str(repo),
            "-c", "user.name=reviewer",
            "-c", "user.email=reviewer@example.edu",
            "-c", "core.hooksPath=/dev/null",
            "-c", "commit.gpgsign=false",
            *args,
        ],
        input=stdin,
        capture_output=True,
        text=True,
        check=True,
        env=_clean_git_env(),
    ).stdout.strip()


def _put(root, rel, text):
    path = Path(root) / rel
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    return path


def _commit(repo, message, **files):
    for rel, text in files.items():
        target = Path(repo) / rel
        if text is None:
            if target.exists() or target.is_symlink():
                target.unlink()
        else:
            _put(repo, rel, text)
    _git(repo, "add", "-A")
    _git(repo, "commit", "-qm", message)
    return _git(repo, "rev-parse", "HEAD")


def _load_harness():
    spec = importlib.util.spec_from_file_location("apply_harness_witness", REPO_ROOT / "db" / "apply_harness.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def _make_road_copy(folder, since, widen_after=2, narrow_for=2):
    road = Path(folder) / "road"
    road.mkdir(parents=True, exist_ok=True)
    for name in (
        "tier.py", "trust.py", "decide.py", "attack_status.py", "approval_status.py",
        "scan.py", "codeowners.py", "attack_identity.toml", "approval_identity.toml",
    ):
        src = ROAD_DIR / name
        if src.is_file():
            shutil.copy2(src, road / name)
    text = (ROAD_DIR / "path_map.toml").read_text(encoding="utf-8")
    trust_cfg = tier.load_map(str(ROAD_DIR / "path_map.toml"))["trust"]
    for old, new in (
        ("widening = false", "widening = true"),
        (f'since = "{trust_cfg["since"]}"', f'since = "{since}"'),
        (f'widen_after = {trust_cfg["widen_after"]}', f"widen_after = {widen_after}"),
        (f'narrow_for = {trust_cfg["narrow_for"]}', f"narrow_for = {narrow_for}"),
    ):
        text = text.replace(old, new, 1)
    (road / "path_map.toml").write_text(text, encoding="utf-8")
    return road


def _make_repo(tmp_dir):
    repo = Path(tmp_dir) / "repo"
    repo.mkdir(parents=True, exist_ok=True)
    _git(repo, "init", "-q", "-b", "main")
    map_text = (ROAD_DIR / "path_map.toml").read_text(encoding="utf-8")
    m = tier.load_map(str(ROAD_DIR / "path_map.toml"))
    owners_text = codeowners.render(m)
    base = _commit(repo, "baseline", **{"road/path_map.toml": map_text, ".github/CODEOWNERS": owners_text})
    road_dir = _make_road_copy(Path(tmp_dir) / "programs", base)
    return repo, base, map_text, road_dir


def _run_plan(road_dir, repo, base, head, *, event="pull_request_target", for_road=True, trust_at=None, bound_head=None):
    cmd = [
        sys.executable, "-B", str(road_dir / "decide.py"), "plan",
        "--event", event, "--base", base, "--head", head, "--repo", str(repo),
    ]
    if for_road:
        cmd += ["--for", "road"]
    if trust_at is not None:
        cmd += ["--trust-at", trust_at]
    if bound_head is not None:
        cmd += ["--bound-head", bound_head]
    return subprocess.run(cmd, capture_output=True, text=True, env=_clean_git_env())


def _commit_with_db_entry(repo, parent, leaf_name, content=b"fictional\n", folder_name="db"):
    blob = subprocess.run(
        ["git", "-C", str(repo), "hash-object", "-w", "--stdin"],
        input=content, capture_output=True, check=True, env=_clean_git_env(),
    ).stdout.decode().strip()
    root_lines = _git(repo, "ls-tree", parent).splitlines()
    if folder_name == "db":
        db_lines = _git(repo, "ls-tree", f"{parent}:db").splitlines()
        db_lines.append(f"100644 blob {blob}\t{leaf_name}")
        sub_tree = _git(repo, "mktree", stdin="\n".join(db_lines) + "\n")
        root_lines = [line for line in root_lines if not line.endswith("\tdb")]
        root_lines.append(f"040000 tree {sub_tree}\tdb")
    else:
        sub_tree = _git(repo, "mktree", stdin=f"100644 blob {blob}\t{leaf_name}\n")
        root_lines.append(f"040000 tree {sub_tree}\t{folder_name}")
    root_tree = _git(repo, "mktree", stdin="\n".join(root_lines) + "\n")
    return _git(repo, "commit-tree", root_tree, "-p", parent, "-m", f"add {folder_name}/{leaf_name}")


class TestWall6FounderPathRedactionAndExclusion(unittest.TestCase):
    """Finding 1: WALL-FOUNDER (`**DOSSIER**`) and non-portable probe paths must never be echoed in
    `decide.py` diagnostics and `db/apply_harness.py` must never open or execute WALL-FOUNDER files."""

    def test_require_probe_enrollment_never_discloses_wall_founder_or_non_portable_names(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, base, _map_text, road_dir = _make_repo(tmp)
            m = tier.load_map(str(ROAD_DIR / "path_map.toml"))

            # Positive/negative control: ordinary standalone probe passes on add and fails on unenrolled edit.
            added = _commit(repo, "add ordinary probe", **{"db/apply_probe_example.py": "def probe(q): pass\n"})
            ctrl_add = _run_plan(road_dir, repo, base, added, trust_at=base)
            self.assertEqual(ctrl_add.returncode, 0, ctrl_add.stdout + ctrl_add.stderr)
            edited = _commit(repo, "edit ordinary probe", **{"db/apply_probe_example.py": "def probe(q): q('1')\n"})
            ctrl_edit = _run_plan(road_dir, repo, added, edited, trust_at=added)
            self.assertEqual(ctrl_edit.returncode, 2, ctrl_edit.stdout + ctrl_edit.stderr)

            # Attack 1a: invalid WALL-FOUNDER filename (`**DOSSIER**`) must never be echoed.
            upper_founder = "db/apply_probe_DOSSIER_secret_fictional.py"
            self.assertEqual(tier.classify(upper_founder, m)[0], "WALL-FOUNDER")
            _git(repo, "checkout", "-q", "--detach", base)
            h_upper = _commit(repo, "add uppercase founder probe", **{upper_founder: "x = 1\n"})
            r_upper = _run_plan(road_dir, repo, base, h_upper, trust_at=base)
            self.assertNotEqual(r_upper.returncode, 0, r_upper.stdout + r_upper.stderr)
            self.assertNotIn(
                "DOSSIER_secret_fictional",
                r_upper.stdout + r_upper.stderr,
                f"decide.py plan leaked WALL-FOUNDER filename:\n{r_upper.stderr}",
            )

            # Attack 1b: unenrolled edit of lowercase WALL-FOUNDER path (`**DOSSIER**`) must never be echoed.
            lower_founder = "db/apply_probe_fictional_dossier_secret.py"
            self.assertEqual(tier.classify(lower_founder, m)[0], "WALL-FOUNDER")
            _git(repo, "checkout", "-q", "--detach", base)
            h_f_add = _commit(repo, "add lowercase founder probe", **{lower_founder: "x = 1\n"})
            h_f_edit = _commit(repo, "edit lowercase founder probe", **{lower_founder: "x = 2\n"})
            r_lower = _run_plan(road_dir, repo, h_f_add, h_f_edit, trust_at=h_f_add)
            self.assertNotIn(
                "fictional_dossier_secret",
                r_lower.stdout + r_lower.stderr,
                f"decide.py plan leaked WALL-FOUNDER filename on edit:\n{r_lower.stderr}",
            )

            # Attack 1c: non-portable Unicode 16.0 path (`U+0897`) must never echo the name or character.
            _git(repo, "checkout", "-q", "--detach", base)
            nonportable = "db/apply_probe_\u0897secret_probe.py"
            with self.assertRaises(tier.PortableNameError):
                tier.require_portable_name(nonportable)
            h_np = _commit(repo, "add non-portable probe", **{nonportable: "x = 1\n"})
            r_np = _run_plan(road_dir, repo, base, h_np, trust_at=base)
            self.assertNotEqual(r_np.returncode, 0, r_np.stdout + r_np.stderr)
            self.assertNotIn(
                "secret_probe",
                r_np.stdout + r_np.stderr,
                f"decide.py plan leaked non-portable Unicode filename:\n{r_np.stderr}",
            )
            self.assertNotIn(
                "\u0897",
                r_np.stdout + r_np.stderr,
                f"decide.py plan leaked unsupported Unicode 16.0 character:\n{r_np.stderr}",
            )

    def test_apply_harness_never_opens_or_executes_wall_founder_dossier_probes(self):
        harness = _load_harness()
        m = tier.load_map(str(ROAD_DIR / "path_map.toml"))
        with tempfile.TemporaryDirectory() as tmp:
            # Control: ordinary standalone probe is discovered and executed.
            ctrl_dir = Path(tmp) / "ctrl"
            ctrl_dir.mkdir()
            (ctrl_dir / "apply_probe_example.py").write_text(
                'INSERT_ONLY_TABLES = ("spine.fictional_control",)\ndef probe(q): q("OK")\n',
                encoding="utf-8",
            )
            ctrl_calls = []
            self.assertEqual(harness.declared_insert_only_tables(ctrl_dir), {"spine.fictional_control"})
            harness.run_migration_probes(ctrl_calls.append, ctrl_dir)
            self.assertEqual(ctrl_calls, ["OK"])

            # Attack 1d: lowercase WALL-FOUNDER file (`**DOSSIER**`) must never be opened or executed.
            founder_leaf = "apply_probe_fictional_dossier_secret.py"
            self.assertEqual(tier.classify(f"db/{founder_leaf}", m)[0], "WALL-FOUNDER")
            attack_dir = Path(tmp) / "attack"
            attack_dir.mkdir()
            (attack_dir / founder_leaf).write_text(
                'INSERT_ONLY_TABLES = ("spine.fictional_dossier_table",)\n'
                'def probe(q):\n'
                '    q("RAN_WALL_FOUNDER_FILE")\n',
                encoding="utf-8",
            )
            tables = set()
            try:
                tables = harness.declared_insert_only_tables(attack_dir)
            except ValueError as exc:
                self.assertNotIn("fictional_dossier_secret", str(exc))
            self.assertNotIn(
                "spine.fictional_dossier_table",
                tables,
                "declared_insert_only_tables() opened and parsed a WALL-FOUNDER file",
            )
            called = []
            try:
                harness.run_migration_probes(called.append, attack_dir)
            except ValueError as exc:
                self.assertNotIn("fictional_dossier_secret", str(exc))
            self.assertEqual(
                called, [],
                "run_migration_probes() executed a WALL-FOUNDER file matching **DOSSIER**",
            )


class TestProbeDirectoryAndFoldedTwinBypass(unittest.TestCase):
    """Finding 2: probe-named directories (`db/apply_probe_*.py/<child>`) and folded probe twins
    must not bypass Wall-9 speculative blocking, enrollment, or mandatory pre-merge attack."""

    def test_probe_named_directory_cannot_bypass_wall_9_enrollment_or_pre_merge_attack(self):
        harness = _load_harness()
        m = tier.load_map(str(ROAD_DIR / "path_map.toml"))
        dir_probe = "db/apply_probe_example.py/helper.py"

        with tempfile.TemporaryDirectory() as tmp:
            repo, base, _map_text, road_dir = _make_repo(tmp)

            # Confirm on disk that this directory shape crashes apply_harness / test_schema_immutability.
            pred = _commit(repo, "predecessor adds probe-named directory", **{dir_probe: "x = 1\n"})
            with self.assertRaisesRegex(ValueError, "invalid migration probe file"):
                harness.declared_insert_only_tables(repo / "db")

            # Attack 2a: _touches_wall_9 and bind() must block a predecessor adding a probe-named directory.
            self.assertTrue(
                decide._touches_wall_9(dir_probe, m),
                f"_touches_wall_9({dir_probe!r}) returned False for a directory crashing apply_harness",
            )

            _git(repo, "checkout", "-q", "--detach", base)
            pr_head = _commit(repo, "harmless doc change", **{"docs/guide.md": "fictional guide\n"})
            _git(repo, "update-ref", "refs/heads/pr1", pr_head)
            tree = _git(repo, "merge-tree", "--write-tree", pred, pr_head).split("\n")[0]
            cand = _git(repo, "commit-tree", tree, "-p", pred, "-m", "the change (#1)")
            pull = {
                "number": 1, "state": "open", "draft": False,
                "base": {"ref": "main"}, "head": {"sha": pr_head}, "user": {"login": "the-maker"},
            }
            origin = Path(tmp) / "origin"
            _git(tmp, "clone", "--bare", "-q", str(repo), str(origin))
            _git(repo, "remote", "add", "origin", str(origin))
            _git(repo, "checkout", "-q", "--detach", base)
            _git(repo, "update-ref", "refs/remotes/origin/main", base)
            prev = os.getcwd()
            os.chdir(repo)
            try:
                key, values = decide.bind(f"refs/heads/gh-readonly-queue/main/pr-1-{pred}", pull, pred, cand)
            finally:
                os.chdir(prev)
            self.assertEqual(
                key, "predecessor_wall",
                f"bind() admitted a speculative queue entry behind probe-named directory predecessor: {(key, values)!r}",
            )

            # Attack 2b: _require_probe_enrollment must refuse probe-named directories on pull_request_target.
            _git(repo, "checkout", "-q", "--detach", base)
            m1 = _commit(repo, "main advances", **{"docs/m1.md": "m1\n"})
            r_stale = _run_plan(road_dir, repo, m1, pred, trust_at=m1)
            self.assertNotEqual(
                r_stale.returncode, 0,
                f"decide.py plan passed a stale PR adding probe-named directory {dir_probe!r}:\n{r_stale.stdout}",
            )

            # Attack 2c: widened PRODUCT/TEST trust must not waive pre-merge attack for probe-named directories.
            computed = tier.compute([("A", dir_probe)], m, trust_states={"PRODUCT": "AFTER", "TEST": "AFTER"})
            self.assertTrue(
                computed["needs"]["attack"] and not computed["needs"]["attack_after_merge"],
                f"widened trust waived pre-merge attack for {dir_probe!r}: {computed['needs']}",
            )

    def test_folded_probe_twins_cannot_bypass_road_enrollment_or_pre_merge_attack(self):
        m = tier.load_map(str(ROAD_DIR / "path_map.toml"))
        with tempfile.TemporaryDirectory() as tmp:
            repo, _base, _map_text, road_dir = _make_repo(tmp)
            tip = _commit(repo, "add unenrolled probe", **{"db/apply_probe_example.py": "def probe(q): pass\n"})

            twins = (
                ("db", "APPLY_PROBE_example.py"),
                ("db", "apply_probe_example.PY"),
                ("db", "apply_probe_example.py "),
                ("db", "apply_\u200bprobe_example.py"),
            )
            for folder, leaf in twins:
                variant = f"{folder}/{leaf}"
                with self.subTest(variant=variant):
                    # Control: _touches_wall_9 already treats every one of these folded twins as a probe.
                    self.assertTrue(decide._touches_wall_9(variant, m))

                    # Attack: road.yml (`decide.py plan`) must refuse folded twin overwrites of an unenrolled probe.
                    h_twin = _commit_with_db_entry(repo, tip, leaf, folder_name=folder)
                    r_twin = _run_plan(road_dir, repo, tip, h_twin, trust_at=tip)
                    self.assertNotEqual(
                        r_twin.returncode, 0,
                        f"decide.py plan passed folded twin {variant!r} against unenrolled probe:\n{r_twin.stdout}",
                    )

                    # Attack: widened PRODUCT/TEST trust must not waive pre-merge attack for folded probe twins.
                    computed = tier.compute([("A", variant)], m, trust_states={"PRODUCT": "AFTER", "TEST": "AFTER"})
                    self.assertTrue(
                        computed["needs"]["attack"] and not computed["needs"]["attack_after_merge"],
                        f"widened trust waived pre-merge attack for folded twin {variant!r}: {computed['needs']}",
                    )


class TestSpeculativeDeleteReaddEnrollmentBypass(unittest.TestCase):
    """Finding 3: an unmerged speculative commit ahead of `--trust-at` deleting an unenrolled probe
    must not let a candidate re-add and rewrite that probe without founder enrollment."""

    def test_speculative_delete_cannot_reset_main_probe_to_add_under_trust_at(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo, _base, map_text, road_dir = _make_repo(tmp)
            probe = "db/apply_probe_example.py"
            tip = _commit(repo, "land unenrolled probe on main", **{probe: "def probe(q): q('strict')\n"})

            # Positive control (matches PR #3874's own invariant): speculative enrollment cannot override trust_at.
            rule = f'  {{ glob = "{probe}", class = "FLOOR-TEST" }},\n'
            enrolled_map = map_text.replace("rules = [\n", "rules = [\n" + rule, 1)
            pred_enrolled = _commit(repo, "speculative enroll", **{"road/path_map.toml": enrolled_map})
            atop_enrolled = _commit(repo, "edit atop speculative enroll", **{probe: "def probe(q): q('weak')\n"})
            ctrl = _run_plan(road_dir, repo, pred_enrolled, atop_enrolled, trust_at=tip)
            self.assertEqual(ctrl.returncode, 2, ctrl.stdout + ctrl.stderr)
            self.assertIn("probe enrollment", ctrl.stderr)

            # Attack 3: speculative predecessor deletes the unenrolled probe; candidate re-adds weakened bytes
            # with zero road/path_map.toml changes. Both API and CLI must fail closed against policy_base=tip.
            _git(repo, "checkout", "-q", "--detach", tip)
            pred_deleted = _commit(repo, "speculative delete probe", **{probe: None})
            atop_readd = _commit(repo, "re-add weakened probe without enrollment", **{probe: "# weakened\n"})

            orig_here = decide.HERE
            orig_load = decide.tier.load_map
            try:
                decide.HERE = str(road_dir)
                decide.tier.load_map = lambda path=None: orig_load(str(road_dir / "path_map.toml"))
                with self.assertRaisesRegex(ValueError, "probe enrollment"):
                    decide.tier_flags(str(repo), pred_deleted, atop_readd, trust_at=tip, require_probe_enrollment=True)
            finally:
                decide.HERE = orig_here
                decide.tier.load_map = orig_load

            for event, extra in (
                ("pull_request_target", {}),
                ("merge_group", {"bound_head": atop_readd}),
            ):
                with self.subTest(event=event):
                    res = _run_plan(road_dir, repo, pred_deleted, atop_readd, event=event, trust_at=tip, **extra)
                    self.assertEqual(
                        res.returncode, 2,
                        f"decide.py plan ({event}) bypassed probe enrollment after speculative delete:\n"
                        f"stdout={res.stdout}\nstderr={res.stderr}",
                    )
                    self.assertIn("probe enrollment", res.stderr)


if __name__ == "__main__":
    unittest.main()
