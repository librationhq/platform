"""Independent copier controls; authored only, not yet authorized for execution.

No existing checkout is touched by a test. All Git operations are confined to
new fictional, local, no-remote/no-hook repositories beneath this task home.
Semantic approval independence is an external dispatch precondition. These
tests validate its closed, content-bound representation, not human honesty.
Subprocess timeout 30 seconds is a proposed witness setting, not a measurement;
root must qualify it together with this executable scope before any run.
"""

from __future__ import annotations

import contextlib
import copy
import hashlib
import importlib.util
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest import mock


HOME = Path(__file__).resolve().parent
HELPER = HOME / "copy_public_report.py"
GUARD = HOME / "witness_fixture_guard" / "pii.py"
GUARD_SHA = "a7a18a8f8cd5e5b275cbf51f5a92db137355a2e16c42b99dfd2e176c13f1b93e"
MARKER = b"[sha256 line, transformed at landing] "
EMAIL_MARKER = b"[an address-shaped token the person-data guard refuses, redacted]"
SUBPROCESS_TIMEOUT = 30
GIT = "/usr/bin/git"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def encoded(value: dict) -> bytes:
    return (json.dumps(value, sort_keys=True, separators=(",", ":")) + "\n").encode()


def account_prefix() -> bytes:
    # Fictional fixture identity, never derived from a host account.
    return b"/" + b"Users/" + b"fictional-builder"


def machine_run() -> bytes:
    # An inert fabricated counter, not a contact or service endpoint.
    return b"+" + b"".join(str(n).encode() for n in (1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 1, 2))


def marked(run: bytes) -> bytes:
    seen = 0
    for pos, byte in enumerate(run):
        if 48 <= byte <= 57:
            seen += 1
            if seen == 5:
                return run[: pos + 1] + "·".encode() + run[pos + 1 :]
    raise AssertionError("fixture run has fewer than five digits")


def header(*, build_account=0, cofounder_name=0, email=0, machine=0, digest=0) -> bytes:
    if not any((build_account, cofounder_name, email, machine, digest)):
        return b""
    return (
        f"*Landed copy: {build_account} build-account prefix(s) replaced; "
        f"{cofounder_name} co-founder span(s) replaced; "
        f"{email} unregistered email token(s) redacted; "
        f"{machine} verified machine-number run(s) marked; "
        f"{digest} digest/path line(s) prefixed with "
        "`[sha256 line, transformed at landing] `; "
        "approved transformations and disclosures only.*\n\n"
    ).encode()


def span(source: bytes, needle: bytes, *, kind="cofounder_name", line=1, form=None) -> dict:
    row = source.splitlines(keepends=True)[line - 1]
    start = row.index(needle)
    value = {"class": kind, "line": line, "start_byte": start, "end_byte": start + len(needle)}
    if form is not None:
        value["form"] = form
    return value


def profile(source: bytes, *, main=None, commit="1" * 40, spans=()) -> dict:
    entries = copy.deepcopy(list(spans))
    return {
        "version": 1,
        "source_path": "reports/source.md",
        "source_sha256": sha(source),
        "destination_path": "exchange/copied.md",
        "guard_sha256": GUARD_SHA,
        "coverage": {
            name: {"status": "REVIEWED", "hit_count": sum(s["class"] == name for s in entries)}
            for name in ("build_account", "cofounder_name")
        },
        "spans": entries,
        "machine_numbers": [],
        "digest_lines": [],
        "main": {"commit": commit, "blob_sha256": sha(main) if main is not None else None, "disclosures": []},
    }


def bindings(p: dict, *, profile_path="profiles/source.json") -> tuple[bytes, bytes, str]:
    raw = encoded(p)
    a = {
        "version": 1,
        "decision": "APPROVE",
        "profile_path": profile_path,
        "profile_sha256": sha(raw),
        "source_sha256": p["source_sha256"],
        "destination_path": p["destination_path"],
        "guard_sha256": p["guard_sha256"],
        "main_commit": p["main"]["commit"],
        "main_blob_sha256": p["main"]["blob_sha256"],
        "checker": "independent-fictional-fixture-checker",
    }
    approval = encoded(a)
    return raw, approval, sha(approval)


def machine_entry(source: bytes, run: bytes, *, line=1, start=None) -> dict:
    row = source.splitlines(keepends=True)[line - 1]
    if start is None:
        start = row.index(run)
    return {"source_sha256": sha(source), "line": line, "start_byte": start,
            "end_byte": start + len(run), "run_sha256": sha(run), "kind": "counter"}


def digest_entry(source: bytes, line=1) -> dict:
    return {"source_sha256": sha(source), "line": line,
            "line_sha256": sha(source.splitlines(keepends=True)[line - 1])}


class CopierControls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.guard = GUARD.read_bytes()
        if len(cls.guard) != 12848 or sha(cls.guard) != GUARD_SHA:
            raise AssertionError("pinned fixture guard is absent or changed")
        spec = importlib.util.spec_from_file_location("independent_copier_under_test", HELPER)
        if spec is None or spec.loader is None:
            raise AssertionError("reviewed helper entry is absent")
        cls.helper = importlib.util.module_from_spec(spec)
        sys.modules[spec.name] = cls.helper
        spec.loader.exec_module(cls.helper)

    @classmethod
    def tearDownClass(cls):
        sys.modules.pop("independent_copier_under_test", None)

    def render(self, source, p=None, *, main=None, raw=None, approval=None,
               approval_sha=None, guard=None, packages_init=b"", spine_init=b""):
        p = profile(source, main=main) if p is None else p
        default_raw, default_approval, default_sha = bindings(p)
        return self.helper.render_report(
            source_bytes=source, profile_bytes=default_raw if raw is None else raw,
            approval_bytes=default_approval if approval is None else approval,
            approval_sha256=default_sha if approval_sha is None else approval_sha,
            profile_path="profiles/source.json", main_bytes=main,
            guard_bytes=self.guard if guard is None else guard,
            packages_init_bytes=packages_init, spine_init_bytes=spine_init,
        )

    def refused(self, source, p=None, **kwargs):
        with self.assertRaises(self.helper.Refusal):
            self.render(source, p, **kwargs)

    def test_reviewed_zero_has_no_invented_transform_or_header(self):
        source = b"A fictional report.\nThe duty and its exception remain.\n"
        result = self.render(source)
        self.assertEqual(result.data, source)
        self.assertEqual(result.consumed_lines, 0)

    def test_both_account_forms_and_name_preserve_suffix_and_condition(self):
        home = account_prefix()
        scratch = b"-Users-fictional-builder"
        source = home + b"/work/report.md; only after approval.\n" + scratch + b"-work-report.md\nMira must preserve this duty.\n"
        entries = [span(source, home, kind="build_account", form="home_prefix"),
                   span(source, scratch, kind="build_account", line=2, form="scratch_prefix"),
                   span(source, b"Mira", line=3)]
        result = self.render(source, profile(source, spans=entries))
        self.assertEqual(result.data, header(build_account=2, cofounder_name=1)
                         + b"~/work/report.md; only after approval.\n"
                         + b"-Users-<user>-work-report.md\n[the co-founder] must preserve this duty.\n")

    def test_missing_or_self_asserted_profile_review_does_not_default(self):
        source = b"Safe fictional text.\n"
        for mode in ("missing_coverage", "missing_status", "self_flag", "empty_checker", "missing_approval"):
            with self.subTest(mode=mode):
                p = profile(source)
                raw, approval, approval_sha = bindings(p)
                if mode == "missing_coverage":
                    del p["coverage"]
                elif mode == "missing_status":
                    del p["coverage"]["build_account"]["status"]
                elif mode == "self_flag":
                    p["reviewed"] = True
                elif mode == "empty_checker":
                    a = json.loads(approval); a["checker"] = ""
                    approval = encoded(a); approval_sha = sha(approval)
                    self.refused(source, p, approval=approval, approval_sha=approval_sha)
                    continue
                else:
                    self.refused(source, p, approval=b"", approval_sha=sha(b""))
                    continue
                self.refused(source, p)

    def test_exact_profile_bytes_and_detached_approval_bytes_are_bound(self):
        source = b"Fictional.\n"
        p = profile(source); raw, approval, digest = bindings(p)
        self.refused(source, p, raw=raw + b" ", approval=approval, approval_sha=digest)
        self.refused(source, p, raw=raw[:-1], approval=approval, approval_sha=digest)
        self.refused(source, p, approval=approval + b" ", approval_sha=digest)

    def test_stale_source_guard_initializers_and_main_refuse(self):
        source = b"Fictional.\n"
        self.refused(source + b"Changed.\n", profile(source))
        self.refused(source, guard=self.guard + b"\n")
        self.refused(source, packages_init=b"pass\n")
        self.refused(source, spine_init=b"pass\n")
        self.refused(source, profile(source, main=b"old\n"), main=b"changed\n")
        self.refused(source, profile(source), main=b"unexpected\n")

    def test_every_duplicated_approval_binding_must_agree(self):
        source = b"Fictional.\n"; p = profile(source)
        _, original, _ = bindings(p)
        for key, value in (("profile_path", "profiles/wrong.json"), ("profile_sha256", "0" * 64),
                           ("source_sha256", "0" * 64), ("destination_path", "exchange/other.md"),
                           ("guard_sha256", "0" * 64), ("main_commit", "2" * 40),
                           ("main_blob_sha256", "0" * 64), ("decision", "UNREVIEWED")):
            with self.subTest(key=key):
                a = json.loads(original); a[key] = value; raw = encoded(a)
                self.refused(source, p, approval=raw, approval_sha=sha(raw))

    def test_closed_json_rejects_duplicate_unknown_and_boolean_coordinates(self):
        source = b"Mira must retain this.\n"
        p = profile(source, spans=[span(source, b"Mira")])
        raw, approval, digest = bindings(p)
        duplicate = raw.replace(b'"version":1', b'"version":1,"version":1', 1)
        a = json.loads(approval); a["profile_sha256"] = sha(duplicate); a_raw = encoded(a)
        self.refused(source, p, raw=duplicate, approval=a_raw, approval_sha=sha(a_raw))
        for change in ("unknown", "bool"):
            q = copy.deepcopy(p)
            if change == "unknown": q["extra"] = None
            else: q["spans"][0]["start_byte"] = False
            self.refused(source, q)

    def test_span_range_overlap_count_and_form_refusals(self):
        home = account_prefix(); source = home + b"/work/report.md\n"
        good = profile(source, spans=[span(source, home, kind="build_account", form="home_prefix")])
        for mode in ("negative", "past_end", "zero_length", "overlap", "count", "wrong_form", "account_only", "bad_boundary"):
            with self.subTest(mode=mode):
                p = copy.deepcopy(good)
                entry = p["spans"][0]
                if mode == "negative": entry["start_byte"] = -1
                elif mode == "past_end": entry["end_byte"] = len(source) + 1
                elif mode == "zero_length": entry["end_byte"] = entry["start_byte"]
                elif mode == "overlap": p["spans"].append(copy.deepcopy(entry)); p["coverage"]["build_account"]["hit_count"] = 2
                elif mode == "count": p["coverage"]["build_account"]["hit_count"] = 0
                elif mode == "wrong_form": entry["form"] = "scratch_prefix"
                elif mode == "account_only": entry["start_byte"] = len(b"/Users/")
                else: entry["end_byte"] -= 1
                self.refused(source, p)

    def test_persisted_locators_are_relative_not_account_or_traversal_paths(self):
        source = b"Safe.\n"
        for key in ("source_path", "destination_path"):
            for bad in ("../outside.md", "/absolute/fictional.md", "a/../outside.md"):
                with self.subTest(key=key, bad=bad):
                    p = profile(source); p[key] = bad
                    self.refused(source, p)

    def test_allowed_fiction_survives_and_inert_unregistered_email_is_marked(self):
        fiction = b"fiction@example.edu; " + b"(212) " + b"555-" + b"0101\n"
        self.assertEqual(self.render(fiction).data, fiction)
        source = b"test@" + b"invalid.test; preserve the duty.\n"
        self.assertEqual(self.render(source).data,
                         header(email=1) + EMAIL_MARKER + b"; preserve the duty.\n")

    def test_unverified_inert_phone_shaped_run_refuses(self):
        self.refused(b"counter=" + machine_run() + b"\n")

    def test_exact_machine_origin_survives_preceding_name_replacement(self):
        run = machine_run(); source = b"Mira counter=" + run + b"; preserve the duty.\n"
        p = profile(source, spans=[span(source, b"Mira")])
        p["machine_numbers"] = [machine_entry(source, run)]
        self.assertEqual(self.render(source, p).data,
                         header(cofounder_name=1, machine=1)
                         + b"[the co-founder] counter=" + marked(run) + b"; preserve the duty.\n")

    def test_identical_neighbor_needs_its_own_exact_exception(self):
        run = machine_run(); source = b"Mira " + run + b" | " + run + b"\n"
        p = profile(source, spans=[span(source, b"Mira")])
        p["machine_numbers"] = [machine_entry(source, run)]
        self.refused(source, p)
        p["machine_numbers"].append(machine_entry(source, run, start=source.rindex(run)))
        self.assertEqual(self.render(source, p).data,
                         header(cofounder_name=1, machine=2)
                         + b"[the co-founder] " + marked(run) + b" | " + marked(run) + b"\n")

    def test_stale_partial_duplicate_unused_and_overlapping_machine_exceptions(self):
        run = machine_run(); source = b"counter=" + run + b"\n"
        good = profile(source); good["machine_numbers"] = [machine_entry(source, run)]
        for mode in ("source_sha", "run_sha", "partial", "duplicate", "unused", "overlap"):
            with self.subTest(mode=mode):
                p = copy.deepcopy(good); entry = p["machine_numbers"][0]
                if mode == "source_sha": entry["source_sha256"] = "0" * 64
                elif mode == "run_sha": entry["run_sha256"] = "0" * 64
                elif mode == "partial": entry["start_byte"] += 1
                elif mode == "duplicate": p["machine_numbers"].append(copy.deepcopy(entry))
                elif mode == "unused":
                    other = b"ordinary counter only\n"; p = profile(other)
                    p["machine_numbers"] = [machine_entry(source, run)]
                    self.refused(other, p); continue
                else:
                    p["spans"] = [span(source, run)]
                    p["coverage"]["cofounder_name"]["hit_count"] = 1
                self.refused(source, p)

    def test_digest_annotations_prefix_once_and_disclose_first(self):
        line = b"a" * 64 + b"  exchange/report.md\n"
        source = b"Preserve this duty.\n" + line
        p = profile(source); p["digest_lines"] = [digest_entry(source, 2)]
        expected = header(digest=1) + b"Preserve this duty.\n" + MARKER + line
        self.assertEqual(self.render(source, p).data, expected)
        self.assertEqual(expected.count(MARKER + line), 1)

    def test_digest_missing_neighbor_stale_duplicate_and_terminator_binding(self):
        source = b"a" * 64 + b"  exchange/one.md\n" + b"b" * 64 + b"  exchange/two.md\n"
        good = profile(source); good["digest_lines"] = [digest_entry(source, 1), digest_entry(source, 2)]
        for mode in ("missing", "stale", "duplicate", "terminator"):
            with self.subTest(mode=mode):
                p = copy.deepcopy(good)
                if mode == "missing": p["digest_lines"].pop()
                elif mode == "stale": p["digest_lines"][0]["source_sha256"] = "0" * 64
                elif mode == "duplicate": p["digest_lines"].append(copy.deepcopy(p["digest_lines"][0]))
                else: p["digest_lines"][0]["line_sha256"] = sha(source.splitlines()[0])
                self.refused(source, p)

    def test_historical_prefix_and_duty_remain_exact(self):
        old = b"The historical duty remains.\n"
        source = old + b"The new condition also remains.\n"
        result = self.render(source, profile(source, main=old), main=old)
        self.assertEqual(result.data, source)
        self.assertEqual(result.consumed_lines, 1)

    def test_reviewed_historical_disclosure_is_exactly_bound(self):
        disclosure = b"*Landed copy: historical fictional reviewed disclosure.*\n\n"
        old = disclosure + b"The historical duty remains.\n"
        source = b"The historical duty remains.\nNew condition.\n"
        p = profile(source, main=old)
        p["main"]["disclosures"] = [{"start_byte": 0, "end_byte": len(disclosure), "sha256": sha(disclosure)}]
        self.assertEqual(self.render(source, p, main=old).data, old + b"New condition.\n")
        q = copy.deepcopy(p); q["main"]["disclosures"][0]["sha256"] = "0" * 64
        self.refused(source, q, main=old)

    def test_forged_partial_mismatched_and_ambiguous_disclosure_history_refuse(self):
        source = b"The duty remains.\nNew condition.\n"
        for old in (b"The duty", b"A changed historical duty.\n", b"*Landed copy: forged.*\n\nThe duty remains.\n",
                    source + b"An extra historical line.\n"):
            with self.subTest(kind=sha(old)):
                self.refused(source, profile(source, main=old), main=old)
        disclosure = b"*Landed copy: reviewed fiction.*\n\n"; old = disclosure + b"The duty remains.\n"
        p = profile(source, main=old)
        entry = {"start_byte": 0, "end_byte": len(disclosure), "sha256": sha(disclosure)}
        p["main"]["disclosures"] = [entry, copy.deepcopy(entry)]
        self.refused(source, p, main=old)

    def test_consumed_digest_row_preserved_but_new_digest_count_cannot_rewrite_history(self):
        line = b"a" * 64 + b"  exchange/report.md\n"
        disclosure = header(digest=1); old = disclosure + MARKER + line
        source = line + b"New condition.\n"; p = profile(source, main=old)
        p["digest_lines"] = [digest_entry(source)]
        p["main"]["disclosures"] = [{"start_byte": 0, "end_byte": len(disclosure), "sha256": sha(disclosure)}]
        self.assertEqual(self.render(source, p, main=old).data, old + b"New condition.\n")
        source2 = line + b"b" * 64 + b"  exchange/new.md\n"
        q = profile(source2, main=old); q["digest_lines"] = [digest_entry(source2, 1), digest_entry(source2, 2)]
        q["main"]["disclosures"] = copy.deepcopy(p["main"]["disclosures"])
        self.refused(source2, q, main=old)

    def owned_temp(self):
        root = HOME / "witness_runs"; root.mkdir(exist_ok=True)
        return tempfile.TemporaryDirectory(prefix="case-", dir=root)

    def fixture(self, base: Path, *, source=b"Fictional duty.\n", old=None):
        source_root = base / "sources"; landing = base / "landing"
        source_root.mkdir(); landing.mkdir(); (base / "hooks").mkdir(); (base / "template").mkdir()
        env = {"PATH": "/usr/bin:/bin", "HOME": str(base / "fake_home"), "LC_ALL": "C", "TZ": "UTC",
               "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": "/dev/null", "GIT_TERMINAL_PROMPT": "0",
               "GIT_AUTHOR_DATE": "2026-10-02T00:00:00Z", "GIT_COMMITTER_DATE": "2026-10-02T00:00:00Z"}
        (base / "fake_home").mkdir()
        def git(*args):
            return subprocess.run([GIT, "-C", str(landing), "-c", "core.hooksPath=" + str(base / "hooks"),
                                   "-c", "user.name=Fictional Fixture Author", "-c", "user.email=fixture@example.edu",
                                   "-c", "commit.gpgSign=false", "-c", "tag.gpgSign=false", *args],
                                  env=env, capture_output=True, check=True, timeout=SUBPROCESS_TIMEOUT).stdout
        git("init", "--quiet", "--template=" + str(base / "template"))
        for rel, data in (("packages/__init__.py", b""), ("packages/spine/__init__.py", b""),
                          ("packages/spine/pii.py", self.guard)):
            path = landing / rel; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
        dest = landing / "exchange/copied.md"; dest.parent.mkdir()
        if old is not None: dest.write_bytes(old)
        git("add", "--", ".")
        git("commit", "--quiet", "-m", "Fictional local fixture basis")
        commit = git("rev-parse", "HEAD").decode().strip()
        p = profile(source, main=old, commit=commit)
        self.write_fixture_bindings(source_root, source, p)
        return source_root, landing, dest, p, env

    @staticmethod
    def write_fixture_bindings(source_root, source, p):
        raw, approval, approval_sha = bindings(p)
        for rel, data in (("reports/source.md", source), ("profiles/source.json", raw),
                          ("approvals/source.json", approval)):
            path = source_root / rel; path.parent.mkdir(parents=True, exist_ok=True); path.write_bytes(data)
        return approval_sha

    @staticmethod
    def argv(source_root, landing):
        approval = (source_root / "approvals/source.json").read_bytes()
        return [str(source_root), str(landing), "--profile", "profiles/source.json", "--approval",
                "approvals/source.json", "--approval-sha256", sha(approval)]

    def cli(self, source_root, landing, env):
        return subprocess.run([sys.executable, "-I", "-S", str(HELPER), *self.argv(source_root, landing)],
                              env=env, capture_output=True, timeout=SUBPROCESS_TIMEOUT)

    def test_actual_cli_publication_and_noop_preserve_exact_bytes(self):
        with self.owned_temp() as raw:
            sr, lr, dest, p, env = self.fixture(Path(raw))
            result = self.cli(sr, lr, env)
            self.assertEqual(result.returncode, 0, "fictional positive CLI must publish")
            self.assertEqual(dest.read_bytes(), b"Fictional duty.\n")
        with self.owned_temp() as raw:
            old = b"Fictional duty.\n"; sr, lr, dest, p, env = self.fixture(Path(raw), source=old, old=old)
            result = self.cli(sr, lr, env)
            self.assertEqual(result.returncode, 0, "exact historical no-op must succeed")
            self.assertEqual(dest.read_bytes(), old)

    def test_actual_cli_refuses_stale_source_guard_and_destination(self):
        for mode in ("source", "guard", "destination", "approval", "profile"):
            with self.subTest(mode=mode), self.owned_temp() as raw:
                sr, lr, dest, p, env = self.fixture(Path(raw), old=b"Fictional duty.\n")
                before = dest.read_bytes()
                if mode == "source": (sr / "reports/source.md").write_bytes(b"Changed source.\n")
                elif mode == "guard": (lr / "packages/spine/pii.py").write_bytes(self.guard + b"\n")
                elif mode == "destination": dest.write_bytes(b"Changed destination.\n"); before = dest.read_bytes()
                elif mode == "approval":
                    a = json.loads((sr / "approvals/source.json").read_bytes()); a["profile_sha256"] = "0" * 64
                    (sr / "approvals/source.json").write_bytes(encoded(a))
                else: (sr / "profiles/source.json").write_bytes((sr / "profiles/source.json").read_bytes() + b" ")
                result = self.cli(sr, lr, env)
                self.assertEqual(result.returncode, 2, "binding failure must be an actual CLI refusal")
                self.assertEqual(dest.read_bytes(), before)

    def test_actual_cli_missing_approval_symlink_parent_and_traversal_refuse(self):
        for mode in ("approval", "symlink", "traversal"):
            with self.subTest(mode=mode), self.owned_temp() as raw:
                base = Path(raw); sr, lr, dest, p, env = self.fixture(base)
                args = self.argv(sr, lr)
                if mode == "approval": (sr / "approvals/source.json").unlink()
                elif mode == "symlink":
                    (lr / "exchange").rmdir(); (base / "outside").mkdir()
                    (lr / "exchange").symlink_to(base / "outside", target_is_directory=True)
                else:
                    p["destination_path"] = "../outside.md"; self.write_fixture_bindings(sr, b"Fictional duty.\n", p)
                    args = self.argv(sr, lr)
                result = subprocess.run([sys.executable, "-I", "-S", str(HELPER), *args], env=env,
                                        capture_output=True, timeout=SUBPROCESS_TIMEOUT)
                self.assertNotEqual(result.returncode, 0)
                self.assertFalse(dest.exists())
                self.assertFalse((base / "outside.md").exists())

    def test_publication_rechecks_expected_destination_without_overwriting(self):
        with self.owned_temp() as raw:
            dest = Path(raw) / "copied.md"; dest.write_bytes(b"Someone changed this.\n")
            with self.assertRaises(self.helper.Refusal):
                self.helper.publish(dest, b"New duty.\n", b"Expected history.\n")
            self.assertEqual(dest.read_bytes(), b"Someone changed this.\n")

    def test_prepublication_replace_failure_keeps_old_bytes_and_removes_own_temp(self):
        with self.owned_temp() as raw:
            sr, lr, dest, p, env = self.fixture(Path(raw), source=b"Fictional duty.\nNew condition.\n",
                                                old=b"Fictional duty.\n")
            before_names = sorted(x.name for x in dest.parent.iterdir())
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(self.helper.os, "replace", side_effect=OSError("injected prepublication failure")), \
                    contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
                code = self.helper.main(self.argv(sr, lr))
            self.assertEqual(code, 3)
            self.assertEqual(dest.read_bytes(), b"Fictional duty.\n")
            self.assertEqual(sorted(x.name for x in dest.parent.iterdir()), before_names)

    def test_postpublication_reporting_failure_retains_published_bytes_and_truthful_status(self):
        with self.owned_temp() as raw:
            sr, lr, dest, p, env = self.fixture(Path(raw))
            output = io.StringIO(); error = io.StringIO()
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(self.helper, "report_success", side_effect=OSError("injected reporting failure")), \
                    contextlib.redirect_stdout(output), contextlib.redirect_stderr(error):
                code = self.helper.main(self.argv(sr, lr))
            self.assertEqual(code, 4)
            self.assertEqual(dest.read_bytes(), b"Fictional duty.\n")
            self.assertIn("published, reporting failed", (output.getvalue() + error.getvalue()).lower())

    # RC-1: local-object evidence and real subprocess containment. Expectations
    # below come from the cure contract, not the helper implementation.
    def fixture_oid(self, landing, env, expression):
        result = subprocess.run(
            [GIT, "-C", str(landing), "-c", "protocol.allow=never", "rev-parse", "--verify", expression],
            env=env, capture_output=True, check=True, timeout=SUBPROCESS_TIMEOUT,
        )
        oid = result.stdout.decode("ascii").strip()
        self.assertEqual(len(oid), 40, "owned fixture object must have a full identity")
        self.assertTrue(set(oid) <= set("0123456789abcdef"))
        return oid

    @contextlib.contextmanager
    def withhold_fixture_object(self, base, landing, oid):
        # Only an exact loose object from this newly created fictional case.
        objects = landing / ".git" / "objects"
        original = objects / oid[:2] / oid[2:]
        self.assertTrue(original.is_file(), "fixture setup must provide the exact loose object")
        self.assertFalse(original.is_symlink())
        self.assertTrue(original.resolve().is_relative_to(objects.resolve()))
        held = base / ("withheld-object-" + oid)
        self.assertFalse(held.exists())
        original.rename(held)
        try:
            yield
        finally:
            if original.exists():
                raise AssertionError("unexpected recreated fixture object; refusing to overwrite it")
            held.rename(original)

    def test_rc1_genuine_path_absence_requires_available_local_ancestors(self):
        with self.owned_temp() as raw:
            sr, lr, dest, p, env = self.fixture(Path(raw), old=b"Fictional duty.\n")
            commit = p["main"]["commit"]
            with mock.patch.dict(os.environ, env, clear=True):
                self.assertEqual(self.helper.read_main(root=lr, commit=commit,
                                                       destination="exchange/copied.md"), b"Fictional duty.\n")
                self.assertIsNone(self.helper.read_main(root=lr, commit=commit,
                                                       destination="exchange/genuinely-absent.md"))
                self.assertIsNone(self.helper.read_main(root=lr, commit=commit,
                                                       destination="genuinely-absent-parent/report.md"))

    def test_rc1_unavailable_required_commit_tree_and_blob_never_become_absence(self):
        for kind in ("commit", "root_tree", "ancestor_tree", "blob"):
            with self.subTest(kind=kind), self.owned_temp() as raw:
                base = Path(raw)
                sr, lr, dest, p, env = self.fixture(base, old=b"Fictional duty.\n")
                commit = p["main"]["commit"]
                expression = {"commit": commit, "root_tree": commit + "^{tree}",
                              "ancestor_tree": commit + ":exchange", "blob": commit + ":exchange/copied.md"}[kind]
                oid = self.fixture_oid(lr, env, expression)
                before = dest.read_bytes()
                with self.withhold_fixture_object(base, lr, oid), mock.patch.dict(os.environ, env, clear=True):
                    with self.assertRaises(self.helper.Refusal) as caught:
                        self.helper.read_main(root=lr, commit=commit, destination="exchange/copied.md")
                    self.assertEqual(caught.exception.code, "MAIN_OBJECT_UNAVAILABLE")
                    self.assertEqual(dest.read_bytes(), before)

    def test_rc1_actual_cli_cannot_publish_after_false_absence_from_withheld_blob(self):
        with self.owned_temp() as raw:
            base = Path(raw)
            sr, lr, dest, p, env = self.fixture(base, old=b"Fictional duty.\n")
            oid = self.fixture_oid(lr, env, p["main"]["commit"] + ":exchange/copied.md")
            # Claiming absence in the profile does not authenticate absence.
            # The working destination is also absent, so a prior generic-missing
            # implementation would otherwise have a viable publication path.
            dest.unlink()
            p["main"]["blob_sha256"] = None
            self.write_fixture_bindings(sr, b"Fictional duty.\n", p)
            with self.withhold_fixture_object(base, lr, oid):
                result = self.cli(sr, lr, env)
                self.assertEqual(result.returncode, 2)
                self.assertIn(b"MAIN_OBJECT_UNAVAILABLE", result.stderr + result.stdout)
                self.assertFalse(dest.exists())

    def test_rc1_every_real_git_child_denies_transport_and_lazy_fetch_with_local_overrides(self):
        with self.owned_temp() as raw:
            base = Path(raw)
            sr, lr, dest, p, env = self.fixture(base, old=b"Fictional duty.\n")
            # Local per-protocol permission is inert fixture configuration; no
            # remote or transport invocation is created. An empty allow-list
            # must still reach every real child, overriding these permissions.
            config = lr / ".git" / "config"
            with config.open("ab") as stream:
                stream.write(b'\n[protocol "file"]\n\tallow = always\n'
                             b'[protocol "https"]\n\tallow = always\n')
            original_run = subprocess.run
            calls = []
            def observed_run(*args, **kwargs):
                calls.append((args, kwargs.copy()))
                return original_run(*args, **kwargs)
            with mock.patch.dict(os.environ, env, clear=True), \
                    mock.patch.object(self.helper.subprocess, "run", side_effect=observed_run):
                self.assertEqual(self.helper.read_main(root=lr, commit=p["main"]["commit"],
                                                       destination="exchange/copied.md"), b"Fictional duty.\n")
            self.assertTrue(calls, "control must observe actual local Git subprocesses")
            for args, kwargs in calls:
                self.assertEqual(list(args[0]), [GIT, "-c", "protocol.allow=never", "-C", str(lr),
                                                "cat-file", "--batch"])
                child_env = kwargs["env"]
                self.assertEqual(child_env.get("GIT_NO_LAZY_FETCH"), "1")
                self.assertIn("GIT_ALLOW_PROTOCOL", child_env)
                self.assertEqual(child_env["GIT_ALLOW_PROTOCOL"], "")
                self.assertEqual(child_env.get("GIT_CONFIG_NOSYSTEM"), "1")
                self.assertEqual(child_env.get("GIT_CONFIG_GLOBAL"), "/dev/null")
                object_request = kwargs["input"]
                self.assertIsInstance(object_request, bytes)
                self.assertEqual(len(object_request), 41)
                self.assertEqual(object_request[-1:], b"\n")
                self.assertTrue(set(object_request[:-1]) <= set(b"0123456789abcdef"))


if __name__ == "__main__":
    unittest.main()
