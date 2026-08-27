"""THE VERIFIER ARC (D-128 ruling 3) — the STANDALONE tool, driven the way
a skeptic drives it: a subprocess, a file, a CA path, an exit code.

RED-FIRST, and the order in this file is the law's order: FIVE tampered
bundles are refused — each at its named layer — BEFORE the untampered
bundle is ever allowed to pass. A verifier trusted on a real export before
it has refused a forged one is a rubber stamp with a hash function.

The fixture walk is `test_proof_export.py`'s (a real card through draft →
approval → fold → checkpoint against a LOCAL test-TSA whose CA the caller
trusts out of band). The tool under test imports NO Libration code — the
last leg proves that from its AST, so the skeptic's audit surface can
never silently grow a dependency on the producers it checks.
"""
import ast
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer, make_query)
from packages.spine.proof.export import export_card, write_export  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.test_proof_export import (  # noqa: E402
    _generate_local_tsa)

TENANT = "00000000-0000-4000-8000-0000000000d7"
RELEASE = "third-party-verifier-graph/v1"
# safely in the past for the freshness guard (a_mirrored_belief_is_not_rewritten refuses future as_of)
NOW = datetime(2026, 8, 20, 4, 0, tzinfo=timezone.utc)
VERIFIER = str(pathlib.Path(__file__).resolve().parents[3]
               / "verifier" / "verify_libration_export.py")


class TheStandaloneVerifier(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
                "synthetic) VALUES (%s,'tp-verifier','Third Party College',"
                "true) ON CONFLICT DO NOTHING", (TENANT,))
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (TENANT,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (D-128 r3)',"
                "'2026-08-27','the verifier campus') ON CONFLICT DO NOTHING",
                (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (TENANT, RELEASE, ontology,
                 '{"source":"synthetic fixture","ingestion_run":"tpv"}'))
            cur.execute(
                "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                "ontology_release, node_id, node_type, label, epistemic_class, "
                "provenance) VALUES (%s,%s,%s,'space-tpv-1','space','Verifier "
                "Hall','asserted_fact','{\"source_document\":\"plan.pdf\"}')",
                (TENANT, RELEASE, ontology))
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-tpv-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        # ONE walk, ONE export file, shared by every leg (tampers are copies).
        with cls.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (TENANT,))
            cls.card = str(cur.fetchone()[0])
            for i in range(3):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'space-tpv-1','residence',"
                    "%s,'sis.housing',%s,%s)",
                    (TENANT, f"tpv-{cls.card[:8]}-{i}",
                     NOW - timedelta(days=30), NOW - timedelta(hours=1), NOW))
        drafted = assess_and_draft(
            cls.conn, tenant_id=TENANT, card_id=cls.card,
            entities=["space-tpv-1"], owner_ref="ops-lead", now=NOW)
        record_approval(cls.conn, tenant_id=TENANT,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Verifier Hall")
        fold_staging(cls.conn, tenant_id=TENANT)
        checkpoint_card(cls.conn, tenant_id=TENANT, card_id=cls.card,
                        sign=local_tsa_signer(cls.tsa_dir))
        cls.workdir = tempfile.mkdtemp(prefix="libration-tpv-")
        cls.bundle = os.path.join(cls.workdir, "proof.json")
        write_export(cls.bundle,
                     export_card(cls.conn, tenant_id=TENANT, card_id=cls.card))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _run(self, bundle):
        return subprocess.run(
            [sys.executable, VERIFIER, bundle, "--ca", self.ca_path],
            capture_output=True, text=True, timeout=120)

    def _tampered(self, mutate, name):
        with open(self.bundle) as f:
            obj = json.load(f)
        mutate(obj)
        path = os.path.join(self.workdir, name)
        with open(path, "w") as f:
            json.dump(obj, f)
        return path

    # ── THE FIVE REFUSALS, FIRST ──────────────────────────────────────
    def test_a_CANONICAL_tamper_is_refused_by_name(self):
        def m(o):
            o["events"][0]["payload"] = {"forged": True}
        r = self._run(self._tampered(m, "t_canonical.json"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [canonical]", r.stdout)

    def test_a_CHAIN_tamper_is_refused_by_name(self):
        def m(o):
            rh = o["events"][0]["row_hash"]
            o["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        r = self._run(self._tampered(m, "t_chain.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [chain]", r.stdout)

    def test_a_MERKLE_tamper_is_refused_by_name(self):
        def m(o):
            lh = o["card_merkle"][0]["leaf_hash"]
            o["card_merkle"][0]["leaf_hash"] = \
                ("B" if lh[0] != "B" else "A") + lh[1:]
        r = self._run(self._tampered(m, "t_merkle.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [merkle]", r.stdout)

    def test_a_TIMESTAMP_tamper_is_refused_by_name(self):
        # The tamper is a VALID token over the WRONG digest — the real
        # attack (whoever owns a TSA can mint well-formed tokens at
        # will; what they cannot mint is one whose imprint matches
        # THIS merkle root). A mid-DER byte-flip stood here first and
        # was refused on one machine yet PASSED on CI: the fixture TSA
        # is generated fresh per run, DER layout varies with the key,
        # and a fixed offset lands in slack bytes on some layouts —
        # openssl still verified. Imprint mismatch is position-
        # independent: deterministic on every openssl, every layout.
        def m(o):
            import base64 as b, hashlib
            forged = local_tsa_signer(self.tsa_dir)(
                make_query(hashlib.sha256(b"the forged history").digest()))
            o["checkpoints"][0]["tsa1_ref"] = b.b64encode(forged).decode()
        r = self._run(self._tampered(m, "t_timestamp.json"))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [timestamp]", r.stdout)

    def test_an_UNANCHORED_event_is_refused_by_name(self):
        def m(o):
            e = dict(o["events"][-1])
            # a fabricated extra event with card_id NULL, correctly
            # CHAINED — the merkle loop never inspects a card-less
            # event, so COVERAGE is the only layer that can refuse it
            # (a forged card-bearing event trips merkle first: no
            # stored leaf — that shape is the merkle leg's, not this
            # one's).
            import base64 as b, hashlib, json as j
            prev = b.b64decode(o["events"][-1]["row_hash"])
            env = {"tenant_id": e["tenant_id"], "seq": e["seq"] + 1,
                   "card_id": None,
                   "literal": e["literal"],
                   "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
                   "payload": e["payload"]}
            canon = j.dumps(env, sort_keys=True, separators=(",", ":"),
                            ensure_ascii=True).encode()
            e.update(seq=e["seq"] + 1,
                     card_id=None,
                     canonical_bytes=b.b64encode(canon).decode(),
                     prev_hash=o["events"][-1]["row_hash"],
                     row_hash=b.b64encode(
                         hashlib.sha256(prev + canon).digest()).decode())
            o["events"].append(e)
        r = self._run(self._tampered(m, "t_coverage.json"))
        self.assertEqual(r.returncode, 1)
        self.assertIn("RED [coverage]", r.stdout)

    # ── THE HEAD PIN (D-141): the skeptic pins the head like the CA ────
    def _true_head_arg(self, delta=0):
        import base64 as b
        with open(self.bundle) as f:
            obj = json.load(f)
        tip = max(obj["events"], key=lambda e: e["seq"])
        rh_hex = b.b64decode(tip["row_hash"]).hex()
        return f"{tip['seq'] + delta}:{rh_hex}"

    def _run_head(self, head_arg):
        return subprocess.run(
            [sys.executable, VERIFIER, self.bundle, "--ca", self.ca_path,
             "--head", head_arg], capture_output=True, text=True, timeout=120)

    def test_a_pinned_head_that_MATCHES_the_chain_is_GREEN(self):
        r = self._run_head(self._true_head_arg())
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertIn("head pinned and reached", r.stdout)

    def test_a_pinned_head_NOT_REACHED_is_refused_as_truncation(self):
        # pin a head one seq PAST the true head: the bundle cannot reach it
        # — exactly the shape a deleted trailing card produces.
        r = self._run_head(self._true_head_arg(delta=1))
        self.assertEqual(r.returncode, 1, r.stdout + r.stderr)
        self.assertIn("RED [truncation]", r.stdout)

    def test_a_MALFORMED_seq_range_is_UNUSABLE_not_a_crash(self):
        """The tool's F-1 contract: ONE verdict line, never a stack-trace.
        A hostile seq_from that D-141's digest step would choke on must be
        UNUSABLE (exit 2), not a traceback."""
        def m(o):
            o["checkpoints"][0]["seq_from"] = "not-a-number"
        r = self._run(self._tampered(m, "t_badseq.json"))
        self.assertEqual(r.returncode, 2, r.stdout + r.stderr)
        self.assertIn("UNUSABLE", r.stdout)
        self.assertNotIn("Traceback", r.stdout + r.stderr)

    # ── ONLY THEN, THE PASS ───────────────────────────────────────────
    def test_z_the_UNTAMPERED_bundle_is_GREEN(self):
        r = self._run(self.bundle)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertTrue(r.stdout.startswith("GREEN:"), r.stdout)

    def test_z_the_tool_imports_NO_libration_code(self):
        """The skeptic's audit surface: stdlib + openssl-CLI only. Held by
        AST so a dependency on the producers can never grow silently."""
        tree = ast.parse(pathlib.Path(VERIFIER).read_text())
        mods = set()
        for n in ast.walk(tree):
            if isinstance(n, ast.Import):
                mods.update(a.name.split(".")[0] for a in n.names)
            elif isinstance(n, ast.ImportFrom) and n.module:
                mods.add(n.module.split(".")[0])
        allowed = {"argparse", "base64", "binascii", "hashlib", "json", "re",
                   "shutil", "subprocess", "sys", "tempfile", "pathlib"}
        self.assertEqual(
            mods, allowed,
            "the standalone verifier's import set moved — the skeptic's "
            f"audit surface is EXACT (extra: {mods - allowed}; "
            f"missing: {allowed - mods})")


if __name__ == "__main__":
    unittest.main()
