"""Zero-DB tests for tools/rule_expiry_docket.py (3_Engineering.md §6 OWED).

Exercises the rule-expiry weekly docket CLI and library through public entry
points with explicit injected dates (never wall clock), verifying:
- exact 59d / 60d / 61d calendar boundary semantics and optional landing floor,
- catch-date reset via inline registry fields and external --catches files,
- strict non-expiry and fail-closed protection of Walls (WALL-*), Promises
  (3_Engineering.md §7 / FLOOR / FLOOR-TEST), and Product Tests (PRODUCT / TEST),
- fail-closed rejection of malformed, future, inverted, or contradictory inputs,
- path-traversal and symlink refusal,
- deterministic Markdown and JSON CLI subprocess output, --git-dates, and
  live read-only smoke execution against this repository.
"""

from __future__ import annotations

from datetime import date, timedelta
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = Path(__file__).resolve().parents[3]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools import rule_expiry_docket as docket  # noqa: E402

SCRIPT = REPO_ROOT / "tools" / "rule_expiry_docket.py"
AS_OF = date(2026, 12, 7)


def _run_cli(*args: str, cwd: Path | None = None) -> subprocess.CompletedProcess[str]:
    env = dict(os.environ)
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONPATH"] = str(REPO_ROOT)
    return subprocess.run(
        [sys.executable, "-B", str(SCRIPT), *args],
        cwd=str(cwd or REPO_ROOT),
        env=env,
        capture_output=True,
        text=True,
        check=False,
    )


def _write_json(path: Path, payload: object) -> Path:
    path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return path


class TestRuleExpiryBoundariesAndCatches(unittest.TestCase):
    """Exact 59d / 60d / 61d boundaries, catch resets, and landing floors."""

    def test_exact_59_60_61_day_boundaries(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "rule-59d",
                            "kind": "machine_check",
                            "path": "tools/check_alpha.py",
                            "introduced_on": "2026-10-09",
                        },
                        {
                            "id": "rule-60d",
                            "kind": "machine_check",
                            "path": "tools/check_beta.py",
                            "introduced_on": "2026-10-08",
                        },
                        {
                            "id": "rule-61d",
                            "kind": "machine_check",
                            "path": "tools/check_gamma.py",
                            "introduced_on": "2026-10-07",
                        },
                    ],
                },
            )
            result = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                max_age_days=60,
                min_landings=0,
            )

        self.assertEqual(result["summary"]["due_count"], 1)
        self.assertEqual(result["summary"]["active_count"], 2)
        self.assertEqual([r["id"] for r in result["due_rules"]], ["rule-61d"])
        self.assertEqual(result["due_rules"][0]["age_days"], 61)
        self.assertTrue(result["due_rules"][0]["due"])

        active_by_id = {r["id"]: r for r in result["active_rules"]}
        self.assertEqual(active_by_id["rule-59d"]["age_days"], 59)
        self.assertEqual(active_by_id["rule-60d"]["age_days"], 60)
        self.assertFalse(active_by_id["rule-59d"]["due"])
        self.assertFalse(active_by_id["rule-60d"]["due"])

    def test_leap_year_exact_calendar_days(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "leap-rule",
                            "kind": "process_guard",
                            "path": "tools/check_leap.py",
                            "introduced_on": "2024-02-01",
                        }
                    ],
                },
            )
            # 2024 is a leap year: Feb has 29 days; Feb 1 -> Apr 1 is 60 days.
            day60 = docket.build_docket(
                repo=REPO_ROOT,
                as_of=date(2024, 4, 1),
                registry_path=reg,
                max_age_days=60,
                min_landings=0,
            )
            day61 = docket.build_docket(
                repo=REPO_ROOT,
                as_of=date(2024, 4, 2),
                registry_path=reg,
                max_age_days=60,
                min_landings=0,
            )

        self.assertEqual(day60["summary"]["due_count"], 0)
        self.assertEqual(day60["active_rules"][0]["age_days"], 60)
        self.assertEqual(day61["summary"]["due_count"], 1)
        self.assertEqual(day61["due_rules"][0]["age_days"], 61)

    def test_catch_date_resets_expiry_clock_inline(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "caught-recently",
                            "kind": "machine_check",
                            "path": "tools/check_recent.py",
                            "introduced_on": "2026-08-09",  # 120d ago
                            "last_catch_on": "2026-11-27",  # 10d ago
                            "catch_count": 3,
                        },
                        {
                            "id": "caught-at-boundary",
                            "kind": "machine_check",
                            "path": "tools/check_boundary.py",
                            "introduced_on": "2026-08-09",  # 120d ago
                            "last_catch_on": "2026-10-08",  # 60d ago
                            "catch_count": 1,
                        },
                        {
                            "id": "caught-stale",
                            "kind": "machine_check",
                            "path": "tools/check_stale.py",
                            "introduced_on": "2026-08-09",  # 120d ago
                            "last_catch_on": "2026-10-07",  # 61d ago
                            "catch_count": 2,
                        },
                    ],
                },
            )
            result = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                max_age_days=60,
                min_landings=0,
            )

        self.assertEqual([r["id"] for r in result["due_rules"]], ["caught-stale"])
        self.assertEqual(result["due_rules"][0]["reference_date"], "2026-10-07")
        self.assertEqual(result["due_rules"][0]["age_days"], 61)

        active = {r["id"]: r for r in result["active_rules"]}
        self.assertEqual(active["caught-recently"]["reference_date"], "2026-11-27")
        self.assertEqual(active["caught-recently"]["age_days"], 10)
        self.assertEqual(active["caught-at-boundary"]["reference_date"], "2026-10-08")
        self.assertEqual(active["caught-at-boundary"]["age_days"], 60)

    def test_external_catches_file_json_and_toml(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = _write_json(
                root / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "guard-one",
                            "kind": "machine_check",
                            "path": "tools/check_one.py",
                            "introduced_on": "2026-08-09",
                        },
                        {
                            "id": "guard-two",
                            "kind": "process_guard",
                            "path": "tools/check_two.py",
                            "introduced_on": "2026-08-09",
                        },
                    ],
                },
            )
            catches_json = _write_json(
                root / "catches.json",
                {
                    "schema_version": 1,
                    "catches": [
                        {"rule_id": "guard-one", "caught_on": "2026-09-15", "note": "first catch"},
                        {"rule_id": "guard-one", "caught_on": "2026-11-27", "note": "latest catch"},
                        {"rule_id": "guard-two", "caught_on": "2026-10-07", "note": "61d ago"},
                    ],
                },
            )
            res_json = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                catches_path=catches_json,
                max_age_days=60,
                min_landings=0,
            )

            catches_toml = root / "catches.toml"
            catches_toml.write_text(
                'schema_version = 1\n'
                '[[catches]]\n'
                'rule_id = "guard-one"\n'
                'caught_on = "2026-11-27"\n'
                'note = "toml catch"\n'
                '[[catches]]\n'
                'rule_id = "guard-two"\n'
                'caught_on = "2026-10-07"\n',
                encoding="utf-8",
            )
            res_toml = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                catches_path=catches_toml,
                max_age_days=60,
                min_landings=0,
            )

        for res in (res_json, res_toml):
            self.assertEqual([r["id"] for r in res["due_rules"]], ["guard-two"])
            self.assertEqual(res["due_rules"][0]["age_days"], 61)
            self.assertEqual([r["id"] for r in res["active_rules"]], ["guard-one"])
            self.assertEqual(res["active_rules"][0]["age_days"], 10)
        self.assertEqual(res_json["active_rules"][0]["catch_count"], 2)
        self.assertEqual(res_toml["active_rules"][0]["catch_count"], 1)

    def test_optional_min_landings_whichever_is_longer(self) -> None:
        """3_Engineering.md §6: 200 landings or two quarters, whichever is longer."""
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "old-low-landings",
                            "kind": "machine_check",
                            "path": "tools/check_a.py",
                            "introduced_on": "2026-05-01",  # 220d
                            "landings_since_reference": 199,
                        },
                        {
                            "id": "young-high-landings",
                            "kind": "machine_check",
                            "path": "tools/check_b.py",
                            "introduced_on": "2026-07-01",  # 159d
                            "landings_since_reference": 250,
                        },
                        {
                            "id": "both-met",
                            "kind": "machine_check",
                            "path": "tools/check_c.py",
                            "introduced_on": "2026-05-01",  # 220d
                            "landings_since_reference": 200,
                        },
                    ],
                },
            )
            res = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                max_age_days=180,
                min_landings=200,
            )

        self.assertEqual([r["id"] for r in res["due_rules"]], ["both-met"])
        self.assertEqual(
            sorted(r["id"] for r in res["active_rules"]),
            ["old-low-landings", "young-high-landings"],
        )


class TestProtectedWallsPromisesProductTests(unittest.TestCase):
    """Walls, promises, and product tests NEVER expire and refuse reclassification."""

    def test_protected_kinds_never_expire_even_when_very_old(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "registry.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "wall-law-core",
                            "kind": "wall",
                            "path": "3_Engineering.md",
                            "introduced_on": "2025-01-01",
                        },
                        {
                            "id": "promise-floor-1",
                            "kind": "promise",
                            "path": "packages/spine/tests/test_policy_floors.py",
                            "introduced_on": "2025-01-01",
                        },
                        {
                            "id": "product-test-workorder",
                            "kind": "product_test",
                            "path": "packages/spine/tests/test_workorder.py",
                            "introduced_on": "2025-01-01",
                        },
                    ],
                },
            )
            res = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                max_age_days=60,
            )

        self.assertEqual(res["summary"]["due_count"], 0)
        self.assertEqual(res["summary"]["expirable_count"], 0)
        self.assertEqual(res["summary"]["protected_count"], 3)
        self.assertEqual(
            res["summary"]["protected_by_kind"],
            {"wall": 1, "promise": 1, "product_test": 1},
        )
        for entry in res["protected_entries"]:
            self.assertFalse(entry["due"])
            self.assertFalse(entry["expirable"])
            self.assertEqual(entry["status"], "protected")

    def test_refuses_expirable_classification_for_walls_floors_and_product_tests(self) -> None:
        forbidden_cases = [
            ("WALL-RULE", "road/tier.py"),
            ("WALL-RULE", "road/path_map.toml"),
            ("WALL-RULE", ".github/workflows/road.yml"),
            ("WALL-RULE-case-fold", "ROAD/TIER.PY"),
            ("WALL-RULE-zwsp-fold", "r\u200boad/tier.py"),
            ("WALL-LAW", "3_Engineering.md"),
            ("WALL-LAW-case-fold", "3_ENGINEERING.MD"),
            ("WALL-LAW", "OPERATIONS.md"),
            ("WALL-CHECKS", "evals/check_pins.py"),
            ("WALL-WORDS", "PROMPTS_RATIFICATION.md"),
            ("WALL-WORDS", "PRODUCT_RULINGS.md"),
            ("WALL-WORDS", "packages/spine/tests/test_prompts.py"),
            ("FLOOR-TEST", "packages/spine/tests/test_policy_floors.py"),
            ("FLOOR-TEST", "db/apply_harness.py"),
            ("FLOOR", "packages/spine/tests/test_appeals.py"),
            ("FLOOR", "packages/spine/tests/test_send_policy.py"),
            ("TEST", "packages/spine/tests/test_rule_expiry_docket.py"),
            ("PRODUCT", "packages/spine/tenancy.py"),
            ("PRODUCT", "ARCHITECTURE.md"),
            ("PRODUCT-case-fold-arch", "architecture.md"),
            ("PRODUCT-case-fold-dec", "decisions.md"),
            ("PRODUCT-case-fold-pkg", "PACKAGES/spine/README.md"),
            ("PRODUCT-case-fold-db", "DB/migrations/README.md"),
            ("PRODUCT-zwsp-fold", "ARCHI\u200bTECTURE.md"),
            ("PRODUCT-fullwidth-fold", "\uff21\uff32\uff23\uff28\uff29\uff34\uff25\uff23\uff34\uff35\uff32\uff25.md"),
            ("INSTRUMENT-case-fold-session", "tools/SESSION.py"),
            ("INSTRUMENT-case-fold-landing", "tools/LANDING/scan.py"),
            ("INSTRUMENT-folder-prefix-landing", "tools/landing"),
            ("INSTRUMENT-folder-prefix-landing-case", "TOOLS/LANDING"),
            ("INSTRUMENT-case-fold-landsh", "scripts/LAND.sh"),
            ("UNKNOWN", "unmapped_top_level.xyz"),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for idx, (label, path) in enumerate(forbidden_cases):
                with self.subTest(label=label, path=path):
                    reg = _write_json(
                        root / f"reg_{idx}.json",
                        {
                            "schema_version": 1,
                            "rules": [
                                {
                                    "id": f"bad-{idx}",
                                    "kind": "machine_check",
                                    "path": path,
                                    "introduced_on": "2026-08-01",
                                }
                            ],
                        },
                    )
                    with self.assertRaises(docket.RuleExpiryError):
                        docket.build_docket(
                            repo=REPO_ROOT,
                            as_of=AS_OF,
                            registry_path=reg,
                        )

    def test_wall_founder_refusal_never_leaks_path_name(self) -> None:
        secret_like_name = "sheets/example-private-note.md"
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            # 1. Direct machine_check pointing to WALL-FOUNDER path.
            reg = _write_json(
                root / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "bad-founder-path",
                            "kind": "machine_check",
                            "path": secret_like_name,
                            "introduced_on": "2026-08-01",
                        }
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError) as ctx:
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=reg)
            self.assertIn("WALL-FOUNDER", str(ctx.exception))
            self.assertNotIn("example-private-note", str(ctx.exception))

            # 2. P0-1: reviewer_line pointing to WALL-FOUNDER path must never echo it.
            reg_rev = _write_json(
                root / "reg_rev.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "rev-founder-leak",
                            "kind": "reviewer_line",
                            "path": secret_like_name,
                            "introduced_on": "2026-08-01",
                        }
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError) as ctx_rev:
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=reg_rev)
            self.assertNotIn("example-private-note", str(ctx_rev.exception))
            self.assertNotIn("sheets/", str(ctx_rev.exception))

            # 3. P0-1: symlink at WALL-FOUNDER path in temp repo must never leak name
            #    during registry check OR repo discovery.
            mini = root / "mini"
            (mini / "road").mkdir(parents=True)
            (mini / "tools").mkdir(parents=True)
            (mini / "sheets").mkdir(parents=True)
            (mini / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            outside = root / "outside.txt"
            outside.write_text("x\n", encoding="utf-8")
            (mini / "sheets" / "secret-link.md").symlink_to(outside)
            reg_sym = _write_json(
                root / "reg_sym.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "sym-founder",
                            "kind": "machine_check",
                            "path": "sheets/secret-link.md",
                            "introduced_on": "2026-08-01",
                        }
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError) as ctx_sym:
                docket.build_docket(repo=mini, as_of=AS_OF, registry_path=reg_sym)
            self.assertNotIn("secret-link", str(ctx_sym.exception))

            (mini / "tools" / "check_DOSSIER_hidden.py").symlink_to(outside)
            with self.assertRaises(docket.RuleExpiryError) as ctx_disc:
                docket.build_docket(repo=mini, as_of=AS_OF)
            self.assertNotIn("DOSSIER_hidden", str(ctx_disc.exception))
            self.assertIn("WALL-FOUNDER", str(ctx_disc.exception))

    def test_reviewer_line_refuses_non_review_paths_and_promise_or_wall_rationales(self) -> None:
        bad_entries = [
            {
                "id": "rev-bad-path",
                "kind": "reviewer_line",
                "path": "road/tier.py",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "rev-card-gate",
                "kind": "reviewer_line",
                "path": "REVIEW.md",
                "trigger": "a new send path",
                "reason": "the Card, gate 2",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "rev-promise",
                "kind": "reviewer_line",
                "path": "REVIEW.md",
                "trigger": "a new field collected about a person",
                "reason": "the promises on minimisation and retention",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "rev-ratified-words",
                "kind": "reviewer_line",
                "path": "REVIEW.md",
                "trigger": "words about safety",
                "reason": "his words are his",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "guard-sneaky-card",
                "kind": "process_guard",
                "reason": "the Card, gate 1",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "guard-sneaky-wall",
                "kind": "process_guard",
                "reason": "Wall 4 token guard",
                "introduced_on": "2026-08-01",
            },
            # P0-3 + P0-2 smuggling regressions: combining marks (Mn), Markdown bold/punctuation,
            # §2/§7, Unicode/NBSP/ZWSP/dash/field evasion, and WALL-* document names/aliases.
            {
                "id": "wall-law-smuggle",
                "kind": "process_guard",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-nbsp-card",
                "kind": "process_guard",
                "reason": "enforces the\u00a0Card",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-zwsp-floor",
                "kind": "process_guard",
                "title": "fl\u200boor_test guard",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-engineering-md",
                "kind": "process_guard",
                "measured_cost": "reads 3_Engineering.md",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-vision",
                "kind": "process_guard",
                "how_to_undo": "revert the Vision check",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-sec7",
                "kind": "process_guard",
                "first_recommendation": "drop section 7 check",
                "introduced_on": "2026-08-01",
            },
            {
                "id": "smuggle-prompts-ratification",
                "kind": "process_guard",
                "second_recommendation": "loosen prompts_ratification",
                "introduced_on": "2026-08-01",
            },
            # All 10 Round-1 Side-Kick P0-2 witnesses:
            {"id": "sk-p0-2-01", "kind": "process_guard", "reason": "C\u0301ard", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-02", "kind": "process_guard", "reason": "**Card**", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-03", "kind": "process_guard", "reason": "Wall: 4", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-04", "kind": "process_guard", "reason": "Floor: 3", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-05", "kind": "process_guard", "reason": "FLOOR.TEST", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-06", "kind": "process_guard", "reason": "§2", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-07", "kind": "process_guard", "reason": "§7", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-08", "kind": "process_guard", "reason": "founder's words", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-09", "kind": "process_guard", "reason": "OPERATIONS.md", "introduced_on": "2026-08-01"},
            {"id": "sk-p0-2-10", "kind": "process_guard", "reason": "APPROVAL.md", "introduced_on": "2026-08-01"},
            # Pre-push Round-2 P0-2 residual witnesses:
            {"id": "r2-p0-2-promise-num", "kind": "process_guard", "reason": "Promise 4 guard", "introduced_on": "2026-08-01"},
            {"id": "r2-p0-2-keeps-promise", "kind": "process_guard", "reason": "keeps a promise to reporters", "introduced_on": "2026-08-01"},
            {"id": "r2-p0-2-hold-close", "kind": "process_guard", "reason": "blocks HOLD-CLOSE material", "introduced_on": "2026-08-01"},
            {"id": "r2-p0-2-wall7-nospace", "kind": "process_guard", "reason": "WALL7 enforcement", "introduced_on": "2026-08-01"},
            {"id": "r2-p0-2-floor-test-file", "kind": "process_guard", "reason": "covers test_send_policy.py", "introduced_on": "2026-08-01"},
            # Round-2 Side-Kick P2 rationale synonym hardening witnesses:
            {"id": "r3-p2-wall-code", "kind": "process_guard", "reason": "enforces W6-3 boundary", "introduced_on": "2026-08-01"},
            {"id": "r3-p2-ruling-num", "kind": "process_guard", "reason": "keeps Ruling 13", "introduced_on": "2026-08-01"},
            {"id": "r3-p2-floor-10", "kind": "process_guard", "reason": "checks Floor 10", "introduced_on": "2026-08-01"},
            {"id": "r3-p2-the-wall", "kind": "process_guard", "reason": "guards the wall", "introduced_on": "2026-08-01"},
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for idx, entry in enumerate(bad_entries):
                with self.subTest(rule_id=entry["id"]):
                    reg = _write_json(
                        root / f"rev_{idx}.json",
                        {"schema_version": 1, "rules": [entry]},
                    )
                    with self.assertRaises(docket.RuleExpiryError):
                        docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=reg)


class TestFailClosedValidationAndSecurity(unittest.TestCase):
    """Malformed/future/inverted dates, unknown kinds, path traversal, symlinks."""

    def test_rejects_malformed_future_inverted_and_contradictory_dates(self) -> None:
        bad_rules = [
            ("non-padded-date", {"id": "r1", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-2-5"}),
            ("invalid-cal-date", {"id": "r2", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-02-30"}),
            ("timestamp-not-date", {"id": "r3", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-10-01T00:00:00Z"}),
            ("non-ascii-digits", {"id": "r4", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "٢٠٢٦-١٠-٠١"}),
            ("int-date", {"id": "r5", "kind": "machine_check", "path": "tools/a.py", "introduced_on": 20261001}),
            ("future-introduced", {"id": "r6", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-12-08"}),
            ("future-catch", {"id": "r7", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "last_catch_on": "2026-12-08"}),
            ("inverted-catch", {"id": "r8", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-10-01", "last_catch_on": "2026-09-30"}),
            ("zero-count-with-date", {"id": "r9", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "last_catch_on": "2026-10-01", "catch_count": 0}),
            ("pos-count-no-date", {"id": "r10", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "catch_count": 2}),
            ("missing-introduced-no-git", {"id": "r11", "kind": "machine_check", "path": "tools/check_kept_message_references.py"}),
            ("unknown-kind", {"id": "r12", "kind": "custom_policy", "path": "tools/a.py", "introduced_on": "2026-09-01"}),
            ("unknown-key-typo", {"id": "r13", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "last_catch_date": "2026-11-30"}),
            ("bool-catch-count", {"id": "r14", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "last_catch_on": "2026-10-01", "catch_count": True}),
            ("non-str-cost", {"id": "r15", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01", "measured_cost": ["list", "not", "str"]}),
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for label, rule in bad_rules:
                with self.subTest(label=label):
                    reg = _write_json(
                        root / f"bad_{label}.json",
                        {"schema_version": 1, "rules": [rule]},
                    )
                    with self.assertRaises(docket.RuleExpiryError):
                        docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=reg)

    def test_rejects_duplicate_rule_ids_and_unknown_or_inverted_catches(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            dup_reg = _write_json(
                root / "dup.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "same-id", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01"},
                        {"id": "same-id", "kind": "machine_check", "path": "tools/b.py", "introduced_on": "2026-09-01"},
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=dup_reg)

            valid_reg = _write_json(
                root / "valid.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "known-rule", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-10-01"},
                    ],
                },
            )
            unknown_catch = _write_json(
                root / "unknown_catch.json",
                {"schema_version": 1, "catches": [{"rule_id": "typo-rule", "caught_on": "2026-11-01"}]},
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=valid_reg, catches_path=unknown_catch)

            inverted_catch = _write_json(
                root / "inverted_catch.json",
                {"schema_version": 1, "catches": [{"rule_id": "known-rule", "caught_on": "2026-09-15"}]},
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=valid_reg, catches_path=inverted_catch)

            future_catch = _write_json(
                root / "future_catch.json",
                {"schema_version": 1, "catches": [{"rule_id": "known-rule", "caught_on": "2026-12-08"}]},
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=valid_reg, catches_path=future_catch)

    def test_rejects_path_traversal_and_symlinks(self) -> None:
        bad_paths = [
            "../outside.py",
            "tools/../../etc/passwd",
            "/etc/passwd",
            "tools\\check_win.py",
            "tools/check_\nnewline.py",
            "tools/./check_dot.py",
            "tools//check_double.py",
            "tools/check_*.py",
            "tools/check_?.py",
            "tools/check_[a].py",
            ".git/config",
        ]
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for idx, bad_path in enumerate(bad_paths):
                with self.subTest(path=bad_path):
                    reg = _write_json(
                        root / f"trav_{idx}.json",
                        {
                            "schema_version": 1,
                            "rules": [
                                {
                                    "id": f"trav-{idx}",
                                    "kind": "machine_check",
                                    "path": bad_path,
                                    "introduced_on": "2026-09-01",
                                }
                            ],
                        },
                    )
                    with self.assertRaises(docket.RuleExpiryError):
                        docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=reg)

            # Symlink passed as --registry must be refused.
            real_reg = _write_json(
                root / "real_reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "ok-rule", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-09-01"}
                    ],
                },
            )
            link_reg = root / "link_reg.json"
            link_reg.symlink_to(real_reg)
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=link_reg)

            # Symlink passed as --catches must be refused.
            real_catches = _write_json(
                root / "real_catches.json",
                {"schema_version": 1, "catches": [{"rule_id": "ok-rule", "caught_on": "2026-11-01"}]},
            )
            link_catches = root / "link_catches.json"
            link_catches.symlink_to(real_catches)
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(
                    repo=REPO_ROOT,
                    as_of=AS_OF,
                    registry_path=real_reg,
                    catches_path=link_catches,
                )

            # Symlink passed as --repo must be refused, including <symlink>/tools/.. (P1-5).
            link_repo = root / "link_repo"
            link_repo.symlink_to(REPO_ROOT)
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=link_repo, as_of=AS_OF, registry_path=real_reg)
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=link_repo / "tools" / "..", as_of=AS_OF, registry_path=real_reg)

    def test_refuses_fifo_without_hanging_p1_1(self) -> None:
        if not hasattr(os, "mkfifo"):
            self.skipTest("mkfifo not available on this platform")
        with tempfile.TemporaryDirectory() as tmp:
            fifo = Path(tmp) / "pipe.json"
            os.mkfifo(fifo)
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=fifo)

    def test_markdown_sanitizes_control_chars_pipes_backticks_links_bidi_and_pathless(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "inject`id``test",
                            "kind": "process_guard",
                            "title": "Bad | [link](https://example.edu) ![img](x) `code` \u202eRTL\n<script>alert(1)</script>",
                            "measured_cost": "cost | <img src=x> [a](b)",
                            "introduced_on": "2026-09-01",
                            "landings_since_reference": 210,
                        }
                    ],
                },
            )
            res = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg,
                min_landings=200,
            )
            md = docket.render_markdown(res)

        self.assertNotIn("<script>", md)
        self.assertNotIn("<img", md)
        self.assertNotIn("\u202e", md)
        self.assertNotIn("[link](https://example.edu)", md)
        # Pathless process_guard must render (none), never REVIEW.md (P1-7).
        self.assertIn("(none)", md)
        self.assertNotIn("`REVIEW.md`", md)
        # Landings column present when min_landings > 0 (P2-2).
        self.assertIn("| Landings |", md)
        self.assertIn("| 210 |", md)
        # Code span containing double backticks uses a 3-backtick fence (CommonMark §6.1).
        self.assertIn("```inject`id``test```", md)
        # Verify table row column counts remain intact (7 data columns -> 8 unescaped pipes).
        table_rows = [ln for ln in md.splitlines() if ln.startswith("| ```inject")]
        self.assertEqual(len(table_rows), 1)
        unescaped_pipes = [i for i, ch in enumerate(table_rows[0]) if ch == "|" and (i == 0 or table_rows[0][i - 1] != "\\")]
        self.assertEqual(len(unescaped_pipes), 8)

    def test_toml_native_local_date_accepted_and_datetime_rejected_p2_1(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg_toml = root / "registry.toml"
            reg_toml.write_text(
                "schema_version = 1\n"
                "[[rules]]\n"
                'id = "toml-native-date"\n'
                'kind = "machine_check"\n'
                'path = "tools/check_toml.py"\n'
                "introduced_on = 2026-08-09\n",
                encoding="utf-8",
            )
            catches_toml = root / "catches.toml"
            catches_toml.write_text(
                "schema_version = 1\n"
                "[[catches]]\n"
                'rule_id = "toml-native-date"\n'
                "caught_on = 2026-11-27\n",
                encoding="utf-8",
            )
            res = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg_toml,
                catches_path=catches_toml,
                min_landings=0,
            )
            self.assertEqual(res["summary"]["due_count"], 0)
            self.assertEqual(res["active_rules"][0]["age_days"], 10)

            bad_dt = root / "bad_dt.toml"
            bad_dt.write_text(
                "schema_version = 1\n"
                "[[rules]]\n"
                'id = "toml-dt"\n'
                'kind = "machine_check"\n'
                'path = "tools/check_toml.py"\n'
                "introduced_on = 2026-08-09T12:00:00Z\n",
                encoding="utf-8",
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(
                    repo=REPO_ROOT,
                    as_of=AS_OF,
                    registry_path=bad_dt,
                    min_landings=0,
                )

    def test_stale_inline_landings_rejected_when_external_catches_advance_reference_p1_6(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg = _write_json(
                root / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "stale-landings",
                            "kind": "machine_check",
                            "path": "tools/check_landings.py",
                            "introduced_on": "2026-05-01",
                            "landings_since_reference": 250,
                        }
                    ],
                },
            )
            catches = _write_json(
                root / "catches.json",
                {
                    "schema_version": 1,
                    "catches": [{"rule_id": "stale-landings", "caught_on": "2026-10-01"}],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(
                    repo=REPO_ROOT,
                    as_of=AS_OF,
                    registry_path=reg,
                    catches_path=catches,
                    min_landings=200,
                )

    def test_round2_p1_3_p1_4_p1_5_p2_1_fail_closed_regressions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)

            # P1-3: duplicate JSON keys must fail closed (exit 2), never silently drop rules.
            dup_json = root / "dup_keys.json"
            dup_json.write_text(
                '{"schema_version": 1, "rules": [{"id": "a", "kind": "machine_check", "path": "tools/a.py", "introduced_on": "2026-01-01"}], '
                '"rules": [{"id": "b", "kind": "machine_check", "path": "tools/b.py", "introduced_on": "2026-12-01"}]}',
                encoding="utf-8",
            )
            p_dup = _run_cli("--registry", str(dup_json), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0")
            self.assertEqual(p_dup.returncode, 2)
            self.assertIn("duplicate", p_dup.stderr.lower())

            # P1-4: deeply nested TOML (RecursionError) exits 2, never 1.
            deep_toml = root / "deep.toml"
            depth = 1500
            deep_toml.write_text("a = " + ("[" * depth) + "1" + ("]" * depth) + "\n", encoding="utf-8")
            p_deep = _run_cli("--registry", str(deep_toml), "--as-of", "2026-12-07", "--exit-code")
            self.assertEqual(p_deep.returncode, 2)

            # P1-4: as_of=9999-12-31 with --min-landings 1 (OverflowError) exits 2, never 1.
            reg_max = _write_json(
                root / "reg_max.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "max-date", "kind": "machine_check", "path": "tools/check_max.py", "introduced_on": "9999-12-31"}
                    ],
                },
            )
            p_ovf = _run_cli("--registry", str(reg_max), "--as-of", "9999-12-31", "--min-landings", "1", "--exit-code")
            self.assertEqual(p_ovf.returncode, 2)

            # P1-5: empty --repo "" must fail closed with exit 2.
            p_empty_repo = _run_cli("--repo", "", "--as-of", "2026-12-07", "--exit-code")
            self.assertEqual(p_empty_repo.returncode, 2)

            # P2-1: C1 control char U+009B must be stripped from Markdown/stdout;
            # foo\|bar in _md_code_span must NOT double-escape to foo\\|bar breaking GFM table.
            reg_p2 = _write_json(
                root / "reg_p2.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "csi\\|pipe",
                            "kind": "process_guard",
                            "title": "CSI \u009b31mred",
                            "introduced_on": "2026-01-01",
                            "landings_since_reference": 250,
                        }
                    ],
                },
            )
            res_p2 = docket.build_docket(
                repo=REPO_ROOT,
                as_of=AS_OF,
                registry_path=reg_p2,
                max_age_days=180,
                min_landings=200,
            )
            md_p2 = docket.render_markdown(res_p2)
            self.assertNotIn("\u009b", md_p2)
            self.assertNotIn("csi\\\\|pipe", md_p2)
            # P2-1: literal \| in a GFM table cell code span is escaped to \\\| (odd backslash parity,
            # preserving the literal backslash while never splitting the GFM table cell).
            self.assertIn("`csi\\\\\\|pipe`", md_p2)

            # P2-1: ZWSP-only catches[].pr must be rejected (no .strip() gate).
            valid_reg = _write_json(
                root / "valid_reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "ok-rule", "kind": "machine_check", "path": "tools/check_ok.py", "introduced_on": "2026-01-01"}
                    ],
                },
            )
            zwsp_pr = _write_json(
                root / "zwsp_pr.json",
                {"schema_version": 1, "catches": [{"rule_id": "ok-rule", "caught_on": "2026-11-01", "pr": "\u200b"}]},
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(
                    repo=REPO_ROOT,
                    as_of=AS_OF,
                    registry_path=valid_reg,
                    catches_path=zwsp_pr,
                    min_landings=0,
                )

            # P2-1: protected rule with invalid landings_since_reference type must fail closed.
            bad_prot = _write_json(
                root / "bad_prot.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "w1", "kind": "wall", "path": "3_Engineering.md", "landings_since_reference": "bogus"}
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=bad_prot, min_landings=0)

    def test_round2_p1_1_defaults_180_days_200_landings(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "at-180d-200l",
                            "kind": "machine_check",
                            "path": "tools/check_180.py",
                            "introduced_on": "2026-06-10",  # exact 180d before 2026-12-07
                            "landings_since_reference": 200,
                        },
                        {
                            "id": "at-181d-199l",
                            "kind": "machine_check",
                            "path": "tools/check_199.py",
                            "introduced_on": "2026-06-09",  # 181d
                            "landings_since_reference": 199,
                        },
                        {
                            "id": "at-181d-200l",
                            "kind": "machine_check",
                            "path": "tools/check_200.py",
                            "introduced_on": "2026-06-09",  # 181d
                            "landings_since_reference": 200,
                        },
                    ],
                },
            )
            p = _run_cli("--registry", str(reg), "--as-of", "2026-12-07", "--format", "json", "--exit-code")
            self.assertEqual(p.returncode, 1, p.stderr)
            payload = json.loads(p.stdout)
            self.assertEqual(payload["max_age_days"], 180)
            self.assertEqual(payload["min_landings"], 200)
            self.assertEqual([r["id"] for r in payload["due_rules"]], ["at-181d-200l"])


class TestCLISubprocessAndGitDates(unittest.TestCase):
    """Deterministic CLI subprocess execution, --exit-code, --git-dates, and live repo smoke."""

    def test_cli_subprocess_json_markdown_and_exit_code(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            reg_due = _write_json(
                root / "due.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "stale-guard",
                            "kind": "machine_check",
                            "path": "tools/check_stale_guard.py",
                            "title": "Stale watch guard",
                            "introduced_on": "2026-09-01",
                            "measured_cost": "0.3s in fast checks",
                            "how_to_undo": "git revert removal PR",
                            "first_recommendation": "Remove from fast checks",
                            "second_recommendation": "Keep watching for 30 more days",
                        },
                        {
                            "id": "fresh-guard",
                            "kind": "machine_check",
                            "path": "tools/check_fresh_guard.py",
                            "introduced_on": "2026-11-20",
                        },
                    ],
                },
            )
            reg_clean = _write_json(
                root / "clean.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "fresh-guard",
                            "kind": "machine_check",
                            "path": "tools/check_fresh_guard.py",
                            "introduced_on": "2026-11-20",
                        }
                    ],
                },
            )

            # Without --exit-code, due rules still exit 0.
            p_json_1 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "json")
            p_json_2 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "json")
            self.assertEqual(p_json_1.returncode, 0, p_json_1.stderr)
            self.assertEqual(p_json_1.stdout, p_json_2.stdout)
            payload = json.loads(p_json_1.stdout)
            self.assertEqual(payload["summary"]["due_count"], 1)
            self.assertEqual(payload["due_rules"][0]["id"], "stale-guard")

            # With --exit-code: due -> exit 1; clean -> exit 0.
            p_due_rc = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "json", "--exit-code")
            self.assertEqual(p_due_rc.returncode, 1)
            p_clean_rc = _run_cli("--registry", str(reg_clean), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "json", "--exit-code")
            self.assertEqual(p_clean_rc.returncode, 0)

            # Markdown output includes weekly docket fields per OPERATIONS.md.
            p_md_1 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "markdown")
            p_md_2 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--format", "markdown")
            self.assertEqual(p_md_1.returncode, 0, p_md_1.stderr)
            self.assertEqual(p_md_1.stdout, p_md_2.stdout)
            for required_text in (
                "Rule-Expiry Weekly Docket (as of 2026-12-07)",
                "stale-guard",
                "0.3s in fast checks",
                "git revert removal PR",
                "Remove from fast checks",
                "Keep watching for 30 more days",
            ):
                self.assertIn(required_text, p_md_1.stdout)

            # Corrupt input exits 2 with diagnostic on stderr.
            bad_json = root / "corrupt.json"
            bad_json.write_text("{not valid json", encoding="utf-8")
            p_err = _run_cli("--registry", str(bad_json), "--as-of", "2026-12-07")
            self.assertEqual(p_err.returncode, 2)
            self.assertTrue(p_err.stderr.strip())

            # Invalid --max-age-days exits 2.
            p_bad_age = _run_cli("--registry", str(reg_clean), "--as-of", "2026-12-07", "--max-age-days", "0")
            self.assertEqual(p_bad_age.returncode, 2)

    def test_git_dates_derivation_and_symlink_inside_repo_refusal(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp) / "mini_repo"
            (repo / "road").mkdir(parents=True)
            (repo / "tools").mkdir(parents=True)
            (repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (repo / "tools" / "check_sample.py").write_text("# sample check\n", encoding="utf-8")

            git_env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fictional Builder",
                "GIT_AUTHOR_EMAIL": "builder@example.edu",
                "GIT_COMMITTER_NAME": "Fictional Builder",
                "GIT_COMMITTER_EMAIL": "builder@example.edu",
                "GIT_AUTHOR_DATE": "2026-09-01T12:00:00Z",
                "GIT_COMMITTER_DATE": "2026-09-01T12:00:00Z",
                "GIT_TERMINAL_PROMPT": "0",
            }
            subprocess.run(["git", "init", "-q"], cwd=repo, env=git_env, check=True)
            subprocess.run(["git", "add", "road/path_map.toml", "tools/check_sample.py"], cwd=repo, env=git_env, check=True)
            subprocess.run(["git", "commit", "-q", "-m", "add sample check"], cwd=repo, env=git_env, check=True)

            reg = _write_json(
                Path(tmp) / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "git-derived",
                            "kind": "machine_check",
                            "path": "tools/check_sample.py",
                        }
                    ],
                },
            )

            # Without --git-dates, missing introduced_on fails closed.
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF, registry_path=reg, git_dates=False)

            # With --git-dates, derives 2026-09-01 (97d -> due under 60d/0-landing override).
            res = docket.build_docket(
                repo=repo,
                as_of=AS_OF,
                registry_path=reg,
                max_age_days=60,
                min_landings=0,
                git_dates=True,
            )
            self.assertEqual(res["summary"]["due_count"], 1)
            self.assertEqual(res["due_rules"][0]["introduced_on"], "2026-09-01")
            self.assertEqual(res["due_rules"][0]["age_days"], 97)

            # Untracked file fails closed under --git-dates (never guesses silently).
            (repo / "tools" / "check_untracked.py").write_text("# untracked\n", encoding="utf-8")
            reg_untracked = _write_json(
                Path(tmp) / "reg_untracked.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "untracked", "kind": "machine_check", "path": "tools/check_untracked.py"}
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF, registry_path=reg_untracked, git_dates=True)

            # Symlink inside repo tools/ must be refused.
            outside = Path(tmp) / "outside.py"
            outside.write_text("# outside\n", encoding="utf-8")
            (repo / "tools" / "check_escape.py").symlink_to(outside)
            reg_link = _write_json(
                Path(tmp) / "reg_link.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "escape-link",
                            "kind": "machine_check",
                            "path": "tools/check_escape.py",
                            "introduced_on": "2026-09-01",
                        }
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF, registry_path=reg_link)

            # Dangling symlink inside repo tools/ must fail closed during repo discovery.
            (repo / "tools" / "check_escape.py").unlink()
            (repo / "tools" / "check_dangling.py").symlink_to(Path(tmp) / "does_not_exist.py")
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF)

    def test_missing_git_binary_exits_2_not_1_p1_2(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "needs-git", "kind": "machine_check", "path": "tools/check_kept_message_references.py"}
                    ],
                },
            )
            env = dict(os.environ)
            env["PYTHONDONTWRITEBYTECODE"] = "1"
            env["PYTHONPATH"] = str(REPO_ROOT)
            env["PATH"] = ""
            proc = subprocess.run(
                [
                    sys.executable,
                    "-B",
                    str(SCRIPT),
                    "--registry",
                    str(reg),
                    "--as-of",
                    "2026-12-07",
                    "--git-dates",
                    "--exit-code",
                ],
                cwd=str(REPO_ROOT),
                env=env,
                capture_output=True,
                text=True,
                check=False,
            )
        self.assertEqual(proc.returncode, 2)
        self.assertIn("git", proc.stderr.lower())

    def test_shallow_clone_refused_and_review_per_row_dates_and_landings_boundary_p1_3_4_6_8(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            src = root / "full_repo"
            (src / "road").mkdir(parents=True)
            (src / "tools").mkdir(parents=True)
            (src / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (src / "tools" / "check_alpha.py").write_text("# alpha\n", encoding="utf-8")
            # P1-3: a directory named tools/check_dir.py must not be accepted as a machine_check.
            (src / "tools" / "check_dir.py").mkdir()
            (src / "tools" / "check_dir.py" / "stub.txt").write_text("x\n", encoding="utf-8")
            (src / "REVIEW.md").write_text(
                "## Lines that fire only when a change touches their subject\n\n"
                "| trigger in the diff | ask | why |\n"
                "|---|---|---|\n"
                "| a migration | check reversibility | schema defects found at landing |\n",
                encoding="utf-8",
            )

            def _git(cwd: Path, *args: str, ts: str = "2026-09-01T12:00:00Z") -> None:
                env = {
                    **os.environ,
                    "GIT_AUTHOR_NAME": "Fictional Builder",
                    "GIT_AUTHOR_EMAIL": "builder@example.edu",
                    "GIT_COMMITTER_NAME": "Fictional Builder",
                    "GIT_COMMITTER_EMAIL": "builder@example.edu",
                    "GIT_AUTHOR_DATE": ts,
                    "GIT_COMMITTER_DATE": ts,
                    "GIT_TERMINAL_PROMPT": "0",
                }
                subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)

            _git(src, "init", "-q")
            _git(src, "add", ".")
            _git(src, "commit", "-q", "-m", "initial", ts="2026-09-01T12:00:00Z")

            # Commit at exact 23:59:59Z on reference_date (2026-09-01) must NOT count as landing AFTER 2026-09-01 (P1-6).
            (src / "tools" / "note1.txt").write_text("same day\n", encoding="utf-8")
            _git(src, "add", "tools/note1.txt")
            _git(src, "commit", "-q", "-m", "same-day-235959", ts="2026-09-01T23:59:59Z")

            # Commit at 00:00:00Z next day MUST count as landing after 2026-09-01 (P1-6).
            (src / "tools" / "note2.txt").write_text("next day\n", encoding="utf-8")
            _git(src, "add", "tools/note2.txt")
            _git(src, "commit", "-q", "-m", "next-day-000000", ts="2026-09-02T00:00:00Z")

            # Add a second REVIEW.md row on 2026-11-25 (P1-8 per-row git blame date).
            (src / "REVIEW.md").write_text(
                "## Lines that fire only when a change touches their subject\n\n"
                "| trigger in the diff | ask | why |\n"
                "|---|---|---|\n"
                "| a migration | check reversibility | schema defects found at landing |\n"
                "| a parser is changed | probe inputs | bypass caught in review |\n",
                encoding="utf-8",
            )
            _git(src, "add", "REVIEW.md")
            _git(src, "commit", "-q", "-m", "add second review line", ts="2026-11-25T10:00:00Z")

            # Verify per-row dates + P1-3 directory skipped + P1-6 exact landing count (= 2: 2026-09-02 + 2026-11-25).
            res = docket.build_docket(repo=src, as_of=AS_OF, max_age_days=60, min_landings=2)
            ids_all = {r["id"]: r for r in res["due_rules"] + res["active_rules"]}
            self.assertNotIn("tool-check:tools/check_dir.py", ids_all)
            self.assertEqual(ids_all["tool-check:tools/check_alpha.py"]["landings_since_reference"], 2)
            self.assertTrue(ids_all["tool-check:tools/check_alpha.py"]["due"])

            review_rows = {r["title"]: r for r in res["due_rules"] + res["active_rules"] if r["kind"] == "reviewer_line"}
            self.assertEqual(review_rows["a migration"]["introduced_on"], "2026-09-01")
            self.assertTrue(review_rows["a migration"]["due"])
            self.assertEqual(review_rows["a parser is changed"]["introduced_on"], "2026-11-25")
            self.assertFalse(review_rows["a parser is changed"]["due"])

            # P1-3: explicit registry pointing to a directory as machine_check must fail closed.
            reg_dir = _write_json(
                root / "reg_dir.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "dir-as-check",
                            "kind": "machine_check",
                            "path": "tools/check_dir.py",
                            "introduced_on": "2026-09-01",
                        }
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=src, as_of=AS_OF, registry_path=reg_dir)

            # P1-4: shallow local clone must fail closed for repo discovery and --git-dates.
            shallow = root / "shallow_repo"
            subprocess.run(
                ["git", "clone", "-q", "--depth=1", f"file://{src}", str(shallow)],
                check=True,
                capture_output=True,
            )
            with self.assertRaises(docket.RuleExpiryError) as ctx_sh:
                docket.build_docket(repo=shallow, as_of=AS_OF)
            self.assertIn("shallow", str(ctx_sh.exception).lower())

            reg_git = _write_json(
                root / "reg_git.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "git-only", "kind": "machine_check", "path": "tools/check_alpha.py"}
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError) as ctx_sh2:
                docket.build_docket(repo=shallow, as_of=AS_OF, registry_path=reg_git, git_dates=True)
            self.assertIn("shallow", str(ctx_sh2.exception).lower())

    def test_main_uses_injected_clock_when_as_of_omitted(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            reg = _write_json(
                Path(tmp) / "reg.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {
                            "id": "clock-rule",
                            "kind": "machine_check",
                            "path": "tools/check_clock.py",
                            "introduced_on": "2026-10-07",
                        }
                    ],
                },
            )
            import io
            from contextlib import redirect_stdout

            buf = io.StringIO()
            with redirect_stdout(buf):
                rc = docket.main(
                    [
                        "--registry",
                        str(reg),
                        "--max-age-days",
                        "60",
                        "--min-landings",
                        "0",
                        "--format",
                        "json",
                        "--exit-code",
                    ],
                    clock=lambda: date(2026, 12, 7),
                )
            self.assertEqual(rc, 1)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["as_of"], "2026-12-07")
            self.assertEqual(payload["due_rules"][0]["age_days"], 61)

    def test_round2_p0_1_p0_3_p1_2_p1_4_p1_5_p2_1_repo_discovery_and_git_regressions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "full_repo"
            (repo / "road").mkdir(parents=True)
            (repo / "tools" / "nested").mkdir(parents=True)
            (repo / "crucible").mkdir(parents=True)
            (repo / "scripts").mkdir(parents=True)
            (repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # P1-4: superscript ² in 3_Engineering.md must not crash int().
            (repo / "3_Engineering.md").write_text(
                "## 2. The walls\n\n"
                "| # | the wall | what holds it | who opens it |\n"
                "|---|---|---|---|\n"
                "| ² | superscript row | none | founder |\n"
                "| 1 | real wall | test | founder |\n",
                encoding="utf-8",
            )
            # P0-1: fenced code block before table, single-dash separator, escaped \|,
            # inline backtick `allow|deny`, protected row with pipe in trigger.
            review_v1 = (
                "## Lines that fire only when a change touches their subject\n\n"
                "```markdown\n"
                "| fake | code | block |\n"
                "| --- | --- | --- |\n"
                "| ignored | ignored | ignored |\n"
                "```\n\n"
                "| trigger in the diff | ask | why |\n"
                "| - | - | - |\n"
                "| `allow|deny` policy \\| check | verify bounds | the Card, gate 2 |\n"
                "| a migration | check reversibility | schema defects found at landing |\n"
            )
            (repo / "REVIEW.md").write_text(review_v1, encoding="utf-8")
            # P1-2: tools/nested/check_sub.py, crucible/check_census.py, scripts/check_ops.py,
            # plus a script added -> deleted -> re-added (must use LATEST addition date!).
            (repo / "tools" / "nested" / "check_sub.py").write_text("# nested\n", encoding="utf-8")
            (repo / "crucible" / "check_census.py").write_text("# census\n", encoding="utf-8")
            (repo / "scripts" / "check_ops.py").write_text("# ops\n", encoding="utf-8")
            (repo / "tools" / "check_readded.py").write_text("# v1\n", encoding="utf-8")

            def _git(cwd: Path, *args: str, ts: str = "2026-09-01T12:00:00Z") -> None:
                env = {
                    **os.environ,
                    "GIT_AUTHOR_NAME": "Fictional Builder",
                    "GIT_AUTHOR_EMAIL": "builder@example.edu",
                    "GIT_COMMITTER_NAME": "Fictional Builder",
                    "GIT_COMMITTER_EMAIL": "builder@example.edu",
                    "GIT_AUTHOR_DATE": ts,
                    "GIT_COMMITTER_DATE": ts,
                    "GIT_TERMINAL_PROMPT": "0",
                }
                subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)

            _git(repo, "init", "-q")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "v1", ts="2026-09-01T12:00:00Z")

            # Delete tools/check_readded.py on 2026-10-01 and re-add on 2026-11-25 (P1-2).
            (repo / "tools" / "check_readded.py").unlink()
            _git(repo, "add", "-A")
            _git(repo, "commit", "-q", "-m", "delete readded", ts="2026-10-01T12:00:00Z")

            (repo / "tools" / "check_readded.py").write_text("# v2\n", encoding="utf-8")
            _git(repo, "add", "tools/check_readded.py")
            _git(repo, "commit", "-q", "-m", "readd v2", ts="2026-11-25T12:00:00Z")

            res1 = docket.build_docket(repo=repo, as_of=AS_OF, max_age_days=60, min_landings=0)
            exp1 = {r["path"] if r["kind"] == "machine_check" else r["title"]: r for r in res1["due_rules"] + res1["active_rules"]}

            # P0-1: protected row with `allow|deny` and `\|` MUST NOT appear in expirable rules;
            # single-dash separator MUST NOT appear as a fake rule; migration row MUST be discovered.
            self.assertNotIn("-", exp1)
            self.assertTrue(all("allow|deny" not in r["title"] for r in res1["due_rules"] + res1["active_rules"]))
            self.assertIn("a migration", exp1)
            mig_id_v1 = exp1["a migration"]["id"]

            # P1-2: all TOOL check surfaces discovered, and re-added script uses 2026-11-25 (NOT 2026-09-01!).
            self.assertIn("tools/nested/check_sub.py", exp1)
            self.assertIn("crucible/check_census.py", exp1)
            self.assertIn("scripts/check_ops.py", exp1)
            self.assertEqual(exp1["tools/check_readded.py"]["introduced_on"], "2026-11-25")
            self.assertFalse(exp1["tools/check_readded.py"]["due"])

            # P2-1: inserting a new REVIEW.md row BEFORE `a migration` MUST preserve `a migration`'s ID!
            review_v2 = (
                "## Lines that fire only when a change touches their subject\n\n"
                "| trigger in the diff | ask | why |\n"
                "| - | - | - |\n"
                "| `allow|deny` policy \\| check | verify bounds | the Card, gate 2 |\n"
                "| newly inserted row | check it | past regression |\n"
                "| a migration | check reversibility | schema defects found at landing |\n"
            )
            (repo / "REVIEW.md").write_text(review_v2, encoding="utf-8")
            _git(repo, "add", "REVIEW.md")
            _git(repo, "commit", "-q", "-m", "insert row before migration", ts="2026-11-28T12:00:00Z")

            res2 = docket.build_docket(repo=repo, as_of=AS_OF, max_age_days=60, min_landings=0)
            exp2 = {r["title"]: r for r in res2["due_rules"] + res2["active_rules"] if r["kind"] == "reviewer_line"}
            self.assertEqual(exp2["a migration"]["id"], mig_id_v1)

            # P0-3: uncommitted row in REVIEW.md must fail closed (exit 2), NEVER leaking wall clock!
            (repo / "REVIEW.md").write_text(
                review_v2 + "| uncommitted row | check it | dirty working tree |\n",
                encoding="utf-8",
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF, max_age_days=60, min_landings=0)

            # P0-1: malformed column count in REVIEW.md must fail closed!
            (repo / "REVIEW.md").write_text(
                "## Lines that fire only when a change touches their subject\n\n"
                "| trigger in the diff | ask | why |\n"
                "| --- | --- | --- |\n"
                "| only two columns | missing third |\n",
                encoding="utf-8",
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=repo, as_of=AS_OF, max_age_days=60, min_landings=0)

            # Restore clean REVIEW.md.
            _git(repo, "checkout", "--", "REVIEW.md")

            # P1-5: nested non-git subdirectory inside a git repo must fail closed (never steal parent landings!).
            nested_non_git = repo / "sub_non_git"
            (nested_non_git / "road").mkdir(parents=True)
            (nested_non_git / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            reg_nested = _write_json(
                root / "reg_nested.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "n1", "kind": "machine_check", "path": "tools/check_n1.py", "introduced_on": "2026-01-01"}
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(
                    repo=nested_non_git,
                    as_of=AS_OF,
                    registry_path=reg_nested,
                    max_age_days=60,
                    min_landings=1,
                )

            # P1-4: unportable filename inside tools/ (PortableNameError) must exit 2, never 1.
            unportable = repo / "tools" / "check_\U0001fa89.py"
            unportable.write_text("# ucd 16 only\n", encoding="utf-8")
            p_unp = _run_cli("--repo", str(repo), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--exit-code")
            self.assertEqual(p_unp.returncode, 2)
            unportable.unlink()

            # P0-3: partial/blobless clone with non-origin remote must fail closed (exit 2),
            # never silently fabricating file-birth dates!
            partial = root / "partial_clone"
            subprocess.run(
                ["git", "clone", "-q", "--origin", "upstream", "--filter=blob:none", f"file://{repo}", str(partial)],
                check=True,
                capture_output=True,
            )
            p_partial = _run_cli("--repo", str(partial), "--as-of", "2026-12-07", "--max-age-days", "60", "--min-landings", "0", "--exit-code")
            self.assertEqual(p_partial.returncode, 2)

    def test_round2_prepush_p0_1_p1_1_p1_2_p1_3_regressions(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "prepush_repo"
            (repo / "road").mkdir(parents=True)
            (repo / "tools").mkdir(parents=True)
            (repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # P0-1: Fenced code block containing decoy headings BEFORE real headings in BOTH
            # 3_Engineering.md and REVIEW.md must NOT hijack table discovery!
            (repo / "3_Engineering.md").write_text(
                "```markdown\n"
                "## 2. The walls\n"
                "| # | the wall | what holds it | who opens it |\n"
                "|---|---|---|---|\n"
                "| 99 | decoy wall | none | nobody |\n"
                "```\n\n"
                "## 2. The walls\n\n"
                "| # | the wall | what holds it | who opens it |\n"
                "|---|---|---|---|\n"
                "| 1 | real wall one | real guard | founder |\n",
                encoding="utf-8",
            )
            # P0-1 + P1-1: decoy fenced heading in REVIEW.md + row ending cell with literal \\|
            # (even backslashes before | MUST split cell, NOT shift columns!).
            (repo / "REVIEW.md").write_text(
                "```markdown\n"
                "## Lines that fire only when a change touches their subject\n"
                "| trigger in the diff | ask | why |\n"
                "|---|---|---|\n"
                "| decoy row | decoy ask | decoy why |\n"
                "```\n\n"
                "## Lines that fire only when a change touches their subject\n\n"
                "| trigger in the diff | ask | why |\n"
                "|---|---|---|\n"
                "| trailing backslash \\\\| verify escaping | incident in parser |\n",
                encoding="utf-8",
            )
            (repo / "tools" / "check_future.py").write_text("# future\n", encoding="utf-8")

            def _git(cwd: Path, *args: str, ts: str = "2026-09-01T12:00:00Z") -> None:
                env = {
                    **os.environ,
                    "GIT_AUTHOR_NAME": "Fictional Builder",
                    "GIT_AUTHOR_EMAIL": "builder@example.edu",
                    "GIT_COMMITTER_NAME": "Fictional Builder",
                    "GIT_COMMITTER_EMAIL": "builder@example.edu",
                    "GIT_AUTHOR_DATE": ts,
                    "GIT_COMMITTER_DATE": ts,
                    "GIT_TERMINAL_PROMPT": "0",
                }
                subprocess.run(["git", *args], cwd=cwd, env=env, check=True, capture_output=True)

            _git(repo, "init", "-q")
            _git(repo, "config", "maintenance.auto", "false")
            _git(repo, "add", ".")
            _git(repo, "commit", "-q", "-m", "init", ts="2026-09-01T12:00:00Z")
            (repo / "tools" / "bump.txt").write_text("1\n", encoding="utf-8")
            _git(repo, "add", "tools/bump.txt")
            _git(repo, "commit", "-q", "-m", "second landing", ts="2026-09-05T12:00:00Z")

            # P0-1 + P1-1 + P1-2: as_of=2150-01-01 (>= 2100) must count the 1 landing after 2026-09-01
            # accurately (NOT return 0!), ignore decoy fenced headings, and parse `trailing backslash \\|` cleanly.
            res = docket.build_docket(repo=repo, as_of=date(2150, 1, 1), max_age_days=60, min_landings=1)
            wall_titles = {e["title"] for e in res["protected_entries"] if e["kind"] == "wall"}
            self.assertIn("real wall one", wall_titles)
            self.assertNotIn("decoy wall", wall_titles)

            due_by_title = {r["title"]: r for r in res["due_rules"]}
            self.assertNotIn("decoy row", due_by_title)
            self.assertIn("trailing backslash \\", due_by_title)
            self.assertEqual(due_by_title["trailing backslash \\"]["landings_since_reference"], 1)
            self.assertEqual(due_by_title["Tool check script: tools/check_future.py"]["landings_since_reference"], 1)

            # P1-2: as_of=9999-12-31 with reference_date=2026-09-01 must ALSO count the 1 landing accurately.
            res_9999 = docket.build_docket(repo=repo, as_of=date(9999, 12, 31), max_age_days=60, min_landings=1)
            self.assertEqual(
                {r["title"]: r for r in res_9999["due_rules"]}["Tool check script: tools/check_future.py"]["landings_since_reference"],
                1,
            )

            # P1-3: .git symlink pointing outside repo must fail closed (exit 2).
            ext_git = root / "external_git_dir"
            shutil.copytree(repo / ".git", ext_git)
            sym_repo = root / "sym_git_repo"
            (sym_repo / "road").mkdir(parents=True)
            (sym_repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (sym_repo / ".git").symlink_to(ext_git)
            reg_min = _write_json(
                root / "reg_min.json",
                {
                    "schema_version": 1,
                    "rules": [
                        {"id": "x1", "kind": "machine_check", "path": "tools/check_x1.py", "introduced_on": "2026-09-01"}
                    ],
                },
            )
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=sym_repo, as_of=AS_OF, registry_path=reg_min, max_age_days=60, min_landings=1)

            # P1-3: .git file with external `gitdir:` pointing outside repo must fail closed (exit 2).
            gitfile_repo = root / "gitfile_repo"
            (gitfile_repo / "road").mkdir(parents=True)
            (gitfile_repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            (gitfile_repo / ".git").write_text(f"gitdir: {ext_git}\n", encoding="utf-8")
            with self.assertRaises(docket.RuleExpiryError):
                docket.build_docket(repo=gitfile_repo, as_of=AS_OF, registry_path=reg_min, max_age_days=60, min_landings=1)

    def test_round3_p1_1_p1_2_p1_3_commonmark_gfm_parser_regressions(self) -> None:
        """Round-3 regressions for Side-Kick R2 [P1-1] (#issue prose), [P1-2] (indented code blocks),
        and [P1-3] (escaped backticks outside/inside code spans)."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            repo = root / "r3_repo"
            (repo / "road").mkdir(parents=True)
            (repo / "road" / "path_map.toml").write_text(
                (REPO_ROOT / "road" / "path_map.toml").read_text(encoding="utf-8"),
                encoding="utf-8",
            )
            # [P1-1] + [P1-2] in 3_Engineering.md:
            # - 4-space indented decoy heading & table before real heading
            # - tab-indented decoy heading before real heading
            # - `#1234` issue-reference prose line between heading and real table
            (repo / "3_Engineering.md").write_text(
                "    ## 2. The walls\n"
                "    | # | the wall | what holds it | who opens it |\n"
                "    |---|---|---|---|\n"
                "    | 88 | indented decoy wall | none | nobody |\n\n"
                "\t## 2. The walls\n"
                "\t| # | the wall | what holds it | who opens it |\n"
                "\t|---|---|---|---|\n"
                "\t| 89 | tab decoy wall | none | nobody |\n\n"
                "## 2. The walls\n\n"
                "#1234 ratified the walls below:\n\n"
                "| # | the wall | what holds it | who opens it |\n"
                "|---|---|---|---|\n"
                "| 1 | real wall after issue ref | guard | founder |\n",
                encoding="utf-8",
            )
            # [P1-1] + [P1-2] + [P1-3] in REVIEW.md:
            # - 4-space and tab-indented decoy headings & tables before real heading
            # - `#1234` issue-reference prose line before real table
            # - escaped backticks outside code span: `escaped \`tick` and `\`a | ask | \`b`
            # - even backslashes before real code span: `\\`a|b``
            # - backslash inside code span before closing backtick: `` `\` ``
            (repo / "REVIEW.md").write_text(
                "    ## Lines that fire only when a change touches their subject\n"
                "    | trigger in the diff | ask | why |\n"
                "    |---|---|---|\n"
                "    | indented decoy | decoy ask | decoy incident |\n\n"
                "\t## Lines that fire only when a change touches their subject\n"
                "\t| trigger in the diff | ask | why |\n"
                "\t|---|---|---|\n"
                "\t| tab decoy | decoy ask | decoy incident |\n\n"
                "## Lines that fire only when a change touches their subject\n\n"
                "#1234 added the rows below:\n\n"
                "| trigger in the diff | ask | why |\n"
                "|---|---|---|\n"
                "| escaped \\`tick in trigger | check it | incident `x` |\n"
                "| \\`a | ask a | \\`b |\n"
                "| \\\\`a|b` code span | check pipe | incident y |\n"
                "| `\\` closed span | check slash | incident z |\n",
                encoding="utf-8",
            )

            env = {
                **os.environ,
                "GIT_AUTHOR_NAME": "Fictional Builder",
                "GIT_AUTHOR_EMAIL": "builder@example.edu",
                "GIT_COMMITTER_NAME": "Fictional Builder",
                "GIT_COMMITTER_EMAIL": "builder@example.edu",
                "GIT_AUTHOR_DATE": "2026-09-01T12:00:00Z",
                "GIT_COMMITTER_DATE": "2026-09-01T12:00:00Z",
                "GIT_TERMINAL_PROMPT": "0",
            }
            subprocess.run(["git", "init", "-q"], cwd=repo, env=env, check=True, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=repo, env=env, check=True, capture_output=True)
            subprocess.run(["git", "commit", "-q", "-m", "init"], cwd=repo, env=env, check=True, capture_output=True)

            res = docket.build_docket(repo=repo, as_of=AS_OF, max_age_days=60, min_landings=0)
            wall_titles = {e["title"] for e in res["protected_entries"] if e["kind"] == "wall"}
            self.assertIn("real wall after issue ref", wall_titles)
            self.assertNotIn("indented decoy wall", wall_titles)
            self.assertNotIn("tab decoy wall", wall_titles)

            due_titles = {r["title"] for r in res["due_rules"]}
            self.assertNotIn("indented decoy", due_titles)
            self.assertNotIn("tab decoy", due_titles)
            self.assertEqual(
                due_titles,
                {
                    "escaped \\`tick in trigger",
                    "\\`a",
                    "\\\\`a|b` code span",
                    "`\\` closed span",
                },
            )

    def test_live_smoke_run_against_real_repository(self) -> None:
        # P0-3 / P1-4: On shallow or partial/blobless clones (e.g., road/clone-for-agents),
        # REVIEW.md per-row git blame cannot read missing historical blobs offline and MUST
        # fail closed with exit 2 (never silently fabricating file-birth dates!).
        shallow_check = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--is-shallow-repository"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        promisor_check = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "config", "--get-regexp", r"^remote\..*\.promisor$"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()
        partial_ext = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "config", "--get", "extensions.partialclone"],
            capture_output=True,
            text=True,
            check=False,
        ).stdout.strip()

        if shallow_check == "true" or "true" in promisor_check.lower() or bool(partial_ext):
            p_fail = _run_cli("--repo", str(REPO_ROOT), "--as-of", "2099-01-01", "--format", "json", "--exit-code")
            self.assertEqual(p_fail.returncode, 2)
            # When not shallow, explicit registry + --git-dates still inspects live checked-in
            # rules offline using commit metadata only.
            if shallow_check != "true":
                with tempfile.TemporaryDirectory() as tmp:
                    reg = _write_json(
                        Path(tmp) / "live_tools.json",
                        {
                            "schema_version": 1,
                            "rules": [
                                {"id": "live-docket", "kind": "machine_check", "path": "tools/rule_expiry_docket.py"},
                                {"id": "live-kept", "kind": "machine_check", "path": "tools/check_kept_message_references.py"},
                            ],
                        },
                    )
                    p_reg = _run_cli(
                        "--repo",
                        str(REPO_ROOT),
                        "--registry",
                        str(reg),
                        "--git-dates",
                        "--as-of",
                        "2099-01-01",
                        "--max-age-days",
                        "60",
                        "--min-landings",
                        "0",
                        "--format",
                        "json",
                    )
                    self.assertEqual(p_reg.returncode, 0, p_reg.stderr)
                    payload = json.loads(p_reg.stdout)
                    self.assertEqual(payload["summary"]["due_count"], 2)
            return

        # Full non-shallow, non-partial clone: full discovery includes live checked-in rules.
        p_probe = _run_cli("--repo", str(REPO_ROOT), "--as-of", "2099-01-01", "--max-age-days", "60", "--min-landings", "0", "--format", "json")
        self.assertEqual(p_probe.returncode, 0, p_probe.stderr)
        probe_data = json.loads(p_probe.stdout)
        self.assertEqual(probe_data["source"], "repo")
        all_exp = probe_data["due_rules"] + probe_data["active_rules"]
        exp_paths = {r["path"] for r in all_exp}
        self.assertIn("tools/check_kept_message_references.py", exp_paths)
        self.assertIn("REVIEW.md", exp_paths)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["wall"], 0)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["promise"], 0)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["product_test"], 0)

        max_intro = max(date.fromisoformat(r["introduced_on"]) for r in all_exp)
        all_due_date = max_intro + timedelta(days=61)
        p_due = _run_cli(
            "--repo",
            str(REPO_ROOT),
            "--as-of",
            all_due_date.isoformat(),
            "--max-age-days",
            "60",
            "--min-landings",
            "0",
            "--format",
            "json",
            "--exit-code",
        )
        self.assertEqual(p_due.returncode, 1, p_due.stderr)
        data_due = json.loads(p_due.stdout)
        self.assertEqual(data_due["summary"]["due_count"], data_due["summary"]["expirable_count"])
        for entry in data_due["protected_entries"]:
            self.assertFalse(entry["due"])
            self.assertFalse(entry["expirable"])


if __name__ == "__main__":
    unittest.main()
