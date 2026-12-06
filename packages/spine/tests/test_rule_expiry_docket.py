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
            )
            day61 = docket.build_docket(
                repo=REPO_ROOT,
                as_of=date(2024, 4, 2),
                registry_path=reg,
                max_age_days=60,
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
            # P0-3 smuggling regressions: Unicode/NBSP/ZWSP/dash/field evasion.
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
                docket.build_docket(repo=REPO_ROOT, as_of=AS_OF, registry_path=bad_dt)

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
            p_json_1 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--format", "json")
            p_json_2 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--format", "json")
            self.assertEqual(p_json_1.returncode, 0, p_json_1.stderr)
            self.assertEqual(p_json_1.stdout, p_json_2.stdout)
            payload = json.loads(p_json_1.stdout)
            self.assertEqual(payload["summary"]["due_count"], 1)
            self.assertEqual(payload["due_rules"][0]["id"], "stale-guard")

            # With --exit-code: due -> exit 1; clean -> exit 0.
            p_due_rc = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--format", "json", "--exit-code")
            self.assertEqual(p_due_rc.returncode, 1)
            p_clean_rc = _run_cli("--registry", str(reg_clean), "--as-of", "2026-12-07", "--format", "json", "--exit-code")
            self.assertEqual(p_clean_rc.returncode, 0)

            # Markdown output includes weekly docket fields per OPERATIONS.md.
            p_md_1 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--format", "markdown")
            p_md_2 = _run_cli("--registry", str(reg_due), "--as-of", "2026-12-07", "--format", "markdown")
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

            # With --git-dates, derives 2026-09-01 (97d -> due).
            res = docket.build_docket(repo=repo, as_of=AS_OF, registry_path=reg, git_dates=True)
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
            self.assertNotIn("tool-check:check_dir", ids_all)
            self.assertEqual(ids_all["tool-check:check_alpha"]["landings_since_reference"], 2)
            self.assertTrue(ids_all["tool-check:check_alpha"]["due"])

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
                    ["--registry", str(reg), "--format", "json", "--exit-code"],
                    clock=lambda: date(2026, 12, 7),
                )
            self.assertEqual(rc, 1)
            payload = json.loads(buf.getvalue())
            self.assertEqual(payload["as_of"], "2026-12-07")
            self.assertEqual(payload["due_rules"][0]["age_days"], 61)

    def test_live_smoke_run_against_real_repository(self) -> None:
        # Handle shallow CI checkouts cleanly: fail closed with exit 2 (P1-4 / P1-8).
        shallow_check = subprocess.run(
            ["git", "-C", str(REPO_ROOT), "rev-parse", "--is-shallow-repository"],
            capture_output=True,
            text=True,
            check=True,
        ).stdout.strip()
        if shallow_check == "true":
            p_sh = _run_cli("--repo", str(REPO_ROOT), "--as-of", "2099-01-01", "--format", "json")
            self.assertEqual(p_sh.returncode, 2)
            self.assertIn("shallow", p_sh.stderr.lower())
            return

        # Derive dynamic relative test dates from the real repo's own discovered dates
        # so future commits adding new REVIEW.md rows or tools/check_*.py never break CI (P1-8).
        p_probe = _run_cli("--repo", str(REPO_ROOT), "--as-of", "2099-01-01", "--format", "json")
        self.assertEqual(p_probe.returncode, 0, p_probe.stderr)
        probe_data = json.loads(p_probe.stdout)
        self.assertEqual(probe_data["source"], "repo")
        all_exp = probe_data["due_rules"] + probe_data["active_rules"]
        self.assertGreater(len(all_exp), 0)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["wall"], 0)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["promise"], 0)
        self.assertGreater(probe_data["summary"]["protected_by_kind"]["product_test"], 0)

        max_intro = max(date.fromisoformat(r["introduced_on"]) for r in all_exp)
        min_intro = min(date.fromisoformat(r["introduced_on"]) for r in all_exp)

        # At max_intro, newest expirable rule has age 0 (not due).
        p_newest = _run_cli("--repo", str(REPO_ROOT), "--as-of", max_intro.isoformat(), "--format", "json")
        self.assertEqual(p_newest.returncode, 0, p_newest.stderr)
        data_newest = json.loads(p_newest.stdout)
        self.assertGreater(data_newest["summary"]["active_count"], 0)

        # At max_intro + 61 days, EVERY discovered expirable rule is > 60d old -> all due,
        # while ALL walls, promises, and product tests remain protected and never expire.
        all_due_date = max_intro + timedelta(days=61)
        p_due = _run_cli(
            "--repo",
            str(REPO_ROOT),
            "--as-of",
            all_due_date.isoformat(),
            "--format",
            "json",
            "--exit-code",
        )
        self.assertEqual(p_due.returncode, 1, p_due.stderr)
        data_due = json.loads(p_due.stdout)
        self.assertEqual(data_due["summary"]["due_count"], data_due["summary"]["expirable_count"])
        self.assertEqual(data_due["summary"]["protected_count"], probe_data["summary"]["protected_count"])
        for entry in data_due["protected_entries"]:
            self.assertFalse(entry["due"])
            self.assertFalse(entry["expirable"])

        p_md = _run_cli("--repo", str(REPO_ROOT), "--as-of", all_due_date.isoformat(), "--format", "markdown")
        self.assertEqual(p_md.returncode, 0, p_md.stderr)
        self.assertIn(f"# Rule-Expiry Weekly Docket (as of {all_due_date.isoformat()})", p_md.stdout)
        self.assertIn("Protected Non-Expiring Inventory", p_md.stdout)
        self.assertLessEqual(min_intro, max_intro)


if __name__ == "__main__":
    unittest.main()
