"""A CAMPUS'S CARD-FREE EVENTS INSIDE A GREEN PROOF — the per-tenant
checkpoint over the chain head (proof-tenant-checkpoint, export format v2).

THE FAILURE MODES, ENUMERATED BEFORE THE CODE (the testing doctrine):
  F1  a campus holding one card-free event of a kind main writes (a page
      over a fold quarantine, `paging.py`'s arm 2) cannot verify ANY card
      export: layer (e) refuses the event, and the terminal holds every
      card at `coverage` (W1, driven red on 029dfb7f1).
  F2  an export format that ever shipped stops verifying, or changes its
      verdict, when the format gains a version (W3, W4).
  F3  a downgrade: a v2 bundle with its version removed, changed or unknown
      read under rules that bless more than they should (W5).
  F4  a forged card-free event — moved, re-tenanted, altered, spliced from
      another campus — rides under a genuine tenant checkpoint (W6).
  F5  a card-free event dropped, or one after the newest tenant checkpoint,
      presented as covered (W7).
  F6  a card checkpoint read as a tenant checkpoint or the reverse, a
      failing token or a relabelled range covering anything (W8).
  F7  the two verifiers disagreeing on a layer (every case runs both).
  F8  a campus whose head moved past its newest tenant checkpoint left
      without one, or an idle beat signing one (W1c, the lead's D11).
  F9  the worker terminal holding a card at `coverage`, or the console
      route serving a bundle that fails, on a campus with a card-free
      event (W2, W10); a failing tenant row silent on a seal (W2b).
  F10 the card-scoped export (the lead's D12) carrying another card's or a
      card-free event, verifying with one of its own events omitted, a
      forged or borrowed audit path, another card's or tenant's event, a
      hole in a full-chain bundle read as the full chain, an unproven head
      reported reached, or its version removed read as anything but v1;
      its producer minting a bundle no tenant checkpoint covers, or one
      for a merged card (W11-W18).
  F11 (round 5, doors 7647 and 7648 B1) a card-free event rewritten at
      rest, at the tail or mid-chain, before or after the head moves on,
      re-signed by the next beat's tenant checkpoint, so the terminal
      seals over it and both verifiers read GREEN (W19-W21; and
      `test_terminal_organ.py`'s laundering pin, restored).
  F12 (round 5, B1's cure) an honest campus refused by that check: card
      rows from the first seq and no tenant row yet, a first card that
      gains events after a page, a tenant row whose token fails (W23).
  F13 (round 5, door 7647 B3) a sealing beat's second tenant signature,
      the terminal's trailing `_seal`'s, unmeasured or mis-bounded (W22).
  F14 (round 6, B1's outrun route) the rewrite of F11 re-signed anyway
      because an unsigned row INSERTed over the rewritten chain's root,
      past every signed row, is read first and the genuine rows behind
      it are never read (W24).
  F15 the chain's first event deleted at rest and every later event
      re-derived (the events trigger alone), so no signed row starts at
      the new first seq and the next beat signs over the rewritten chain
      with no line in its errors (W25).
  F16 F15 with every card leaf deleted too: the card loop re-signs the
      cards, and unless the tenant row is refused the terminal seals and
      both verifiers read GREEN (W26).
  F17 the one-pass roots of the check differing from `anchor.tenant_root`
      or `merkle.merkle_root` on some prefix, or a row it should refuse
      passing it (W27, DB-free).
  F18 an honest campus refused by the every-row check: a card whose first
      event is not the chain's first, re-anchored between pages, the
      first card re-anchored too, a sealing beat that signs two tenant
      rows, idle beats (W28).
  F19 a row INSERTed at a still head over a rewritten chain's root: the
      refusal raised on a beat that owes no row, or not raised on the
      beat that owes the next one once the head moves (W29).
  F20 a head the authority refused to sign left unsigned by the next
      beat, an idle one, or signed over another range (W30).

Every witness runs BOTH verifiers: `proof/verify.py` in process and the
standalone `verifier/verify_libration_export.py` as a subprocess, the way a
stranger runs it. Fictional campuses only.
"""
import base64
import copy
import hashlib
import json
import os
import pathlib
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.paging import sweep_pages  # noqa: E402
from packages.spine.proof.export import (  # noqa: E402
    export_card, read_export, write_export)
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.app_role_fixture import install_app_login  # noqa: E402
from packages.spine.tests.fold_guard_util import assert_guard_census  # noqa: E402
from packages.spine.worker import _seal  # noqa: E402

ROOT = pathlib.Path(__file__).resolve().parents[3]
VERIFIER = str(ROOT / "verifier" / "verify_libration_export.py")
GOLDEN = pathlib.Path(__file__).resolve().parent / "golden"

# minted HERE, claimed nowhere else (the tenant-squatting door)
T1 = "00000000-0000-4000-8000-00000076250a"
T_FIX = "00000000-0000-4000-8000-00000076250f"
APPROVER = "dean-rivera"
ONCALL = "night-warden-imani"
AFTER_HOURS = lambda now: "after_hours"  # noqa: E731 — the window seam


def _long_lived_tsa(d, days, name="Proof Fixture TSA"):
    """A test authority whose certificates live `days` days — the repo's
    recipe (`local_tsa.py`, one-day, bound and unedited) with a longer
    life, for a fixture that must verify long after the day it was signed
    (`openssl ts -verify` checks validity when it runs)."""
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", str(days), "-nodes", "-subj",
        f"/CN={name} CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", f"/CN={name}")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", str(days),
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


def _campus(conn, tenant, slug):
    with conn.cursor() as cur:
        cur.execute(
            "INSERT INTO spine.tenants (tenant_id, slug, display_name, "
            "synthetic) VALUES (%s,%s,%s,true) ON CONFLICT DO NOTHING",
            (tenant, slug, f"{slug.title()} College"))
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        cur.execute(
            "INSERT INTO spine.oncall_contacts (tenant_id, contact_ref) "
            "VALUES (%s,%s) ON CONFLICT DO NOTHING", (tenant, ONCALL))


def _card_event(conn, tenant, note="n-1"):
    """A fresh card with one staged human act (folded by the caller)."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                    "(%s,'triaged') RETURNING card_id", (tenant,))
        card = str(cur.fetchone()[0])
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'notice.approved',%s)",
            (tenant, card, json.dumps({"notice_id": note, "_actor": {
                "type": "human", "ref": APPROVER}})))
    return card


def _card_free_page(conn, tenant):
    """The REAL writer of a card-free event: `sweep_pages`'s arm 2 pages the
    on-call over a fold-quarantined row with no card and `scope` `system`
    (`paging.py`, the quarantine branch). The quarantine row is the
    fixture; the page and its staged `page.sent` are the product's."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        cur.execute(
            "INSERT INTO spine.staging_quarantine (tenant_id, staging_row, "
            "reason) VALUES (%s, %s, 'witness: a seal the fold refused')",
            (tenant, json.dumps({"literal": "claim.ratified"})))
    out = sweep_pages(conn, tenant_id=tenant, window_at=AFTER_HOURS)
    assert out["quarantine_pages"] == 1, out


def _cli(path, ca_path, *extra):
    r = subprocess.run([sys.executable, VERIFIER, str(path), "--ca",
                        str(ca_path), *extra],
                       capture_output=True, text=True, timeout=300)
    return r.returncode, r.stdout


def _freeze_v1_fixture(out_dir):
    """How the frozen v1 fixture was made (D5) — run ONCE against
    029dfb7f1's unchanged producer (`export_card` writes no version there),
    on worker 7625's database. ponytail: its authority's certificates
    expire 3650 days after 2026-10-31 (2036-10-28); regenerate by running
    this function in a worktree at 029dfb7f1, committing the two files it
    writes, and updating V1_FIXTURE_SHA256 — a v1 bundle can only be
    written by a v1 producer. The authority's keys die with `d`."""
    db_util.start_db()
    conn = psycopg.connect(db_util.DSN, autocommit=True)
    d = tempfile.mkdtemp(prefix="libration-v1-fixture-")
    try:
        _long_lived_tsa(d, 3650)
        _campus(conn, T_FIX, "proof-v1-fixture")
        cards = [_card_event(conn, T_FIX, f"n-v1-{i}") for i in range(2)]
        fold_staging(conn, tenant_id=T_FIX)
        sign = local_tsa_signer(d)
        for card in cards:
            checkpoint_card(conn, tenant_id=T_FIX, card_id=card, sign=sign)
        write_export(os.path.join(out_dir, "proof_export_v1.json"),
                     export_card(conn, tenant_id=T_FIX, card_id=cards[0]))
        shutil.copy(os.path.join(d, "ca.crt"),
                    os.path.join(out_dir, "proof_export_v1_ca.pem"))
    finally:
        shutil.rmtree(d, ignore_errors=True)
        conn.close()


#: the frozen v1 fixture's sha256, as 029dfb7f1's producer wrote it (D5)
V1_FIXTURE_SHA256 = (
    "8b910d2db207ad1d11699d7d4cdee1d5126eae2da395b6b9f91ee4853a127247")
TA = "00000000-0000-4000-8000-00000076250b"
TB = "00000000-0000-4000-8000-00000076250c"
CARD_A = "00000000-0000-4000-8000-0000007625a1"
CARD_B = "00000000-0000-4000-8000-0000007625b1"
CARD_C = "00000000-0000-4000-8000-0000007625c1"
#: 029dfb7f1's verdict words for a v1 bundle (W4), measured there
M_COVERAGE = ("event seq {seq} (card None) is covered by no verified "
              "checkpoint — it cannot ride inside a green proof")
M_COVERAGE_CLI = "RED [coverage]: event seq {seq} rides under no verified checkpoint"
M_NOTHING = ("no checkpoint verified — the export anchors nothing, so it "
             "proves nothing")
M_NOTHING_CLI = "RED [coverage]: no checkpoint verified — this proves nothing"
UNKNOWN = ("the bundle declares a format_version this verifier does not "
           "know (it reads version 2, and a bundle that declares none as "
           "version 1) — it is not read as any other version")


def _canon(env):
    return json.dumps(env, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=True).encode()


def _chain(tenant, rows, prev=None):
    """Events as the fold writes them, from (seq, card_id) rows: a
    card-free row is a system page, as `paging.py` stages one."""
    events = []
    for seq, card in rows:
        payload = ({"notice_id": f"n-{seq}"} if card else
                   {"page_id": f"p-{seq}", "scope": "system"})
        lit = "notice.approved" if card else "page.sent"
        canon = _canon({"tenant_id": tenant, "seq": seq, "card_id": card,
                        "literal": lit, "actor": {"type": "system_job",
                                                  "ref": "paging.sweep"},
                        "payload": payload})
        rh = hashlib.sha256((prev or b"") + canon).digest()
        events.append({"event_id": f"e-{tenant[-4:]}-{seq}", "tenant_id": tenant,
                       "seq": seq, "card_id": card, "literal": lit,
                       "actor_type": "system_job", "actor_ref": "paging.sweep",
                       "payload": payload, "canonical_bytes": canon,
                       "prev_hash": prev, "row_hash": rh})
        prev = rh
    return events


def _rederive(events, start):
    """A forger's re-derivation: canonical bytes and the chain recomputed
    from position `start` on (nothing in them is keyed)."""
    prev = events[start - 1]["row_hash"] if start else None
    for e in events[start:]:
        e["canonical_bytes"] = _canon({
            "tenant_id": e["tenant_id"], "seq": e["seq"],
            "card_id": e["card_id"], "literal": e["literal"],
            "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
            "payload": e["payload"]})
        e["prev_hash"] = prev
        e["row_hash"] = hashlib.sha256((prev or b"") +
                                       e["canonical_bytes"]).digest()
        prev = e["row_hash"]
    return events


def _signed(sign, root, seq_from, seq_to, name):
    from packages.spine.store.anchor import checkpoint_digest, make_query
    token = sign(make_query(checkpoint_digest(root, seq_from, seq_to)))
    return {"checkpoint_id": name, "root_hash": root,
            "tsa1_ref": base64.b64encode(token).decode("ascii"),
            "seq_from": seq_from, "seq_to": seq_to}


def _bundle(sign, events, *, tenant_to="head", version=2):
    """What the producer writes: every card's leaves and checkpoint, and
    (unless `tenant_to` is None) one tenant checkpoint over seq first..
    `tenant_to` (the head by default), by `anchor.tenant_root`."""
    from packages.spine.store.merkle import leaf_hash, merkle_root
    cards, cps, leaves = {}, [], []
    for e in events:
        if e["card_id"]:
            cards.setdefault(e["card_id"], []).append(e)
    for i, (card, evs) in enumerate(sorted(cards.items())):
        ls = [leaf_hash(e["row_hash"]) for e in evs]
        leaves += [{"card_id": card, "event_id": e["event_id"],
                    "leaf_hash": lf} for e, lf in zip(evs, ls)]
        cps.append(_signed(sign, merkle_root(ls), evs[0]["seq"],
                           evs[-1]["seq"], f"card-{i}"))
    if tenant_to is not None:
        from packages.spine.store.anchor import tenant_root
        to = events[-1]["seq"] if tenant_to == "head" else tenant_to
        cps.append(_signed(sign, tenant_root(
            [e["row_hash"] for e in events if e["seq"] <= to]),
            events[0]["seq"], to, "tenant"))
    out = {"events": events, "card_merkle": leaves, "checkpoints": cps}
    if version is not None:
        out["format_version"] = version
    return out


def _to_file(bundle, path):
    """The bundle as `write_export` writes it: bytes as base64 text."""
    b = copy.deepcopy(bundle)
    for e in b["events"]:
        for k in ("canonical_bytes", "prev_hash", "row_hash"):
            if e[k] is not None:
                e[k] = base64.b64encode(e[k]).decode("ascii")
    for m in b["card_merkle"]:
        m["leaf_hash"] = base64.b64encode(m["leaf_hash"]).decode("ascii")
    for c in b["checkpoints"]:
        c["root_hash"] = base64.b64encode(c["root_hash"]).decode("ascii")
    write_export(path, b)


def _cli_layer(rc, out):
    first = out.partition("\n")[0]
    if first.startswith("GREEN"):
        return None
    if first.startswith("UNUSABLE"):
        return "unusable"
    return first.split("[", 1)[1].split("]", 1)[0]


class TenantCheckpointRules(unittest.TestCase):
    """DB-free: bundles shaped as the producer writes them, every case run
    through BOTH verifiers, whose layers must agree (D7)."""

    @classmethod
    def setUpClass(cls):
        cls.d = tempfile.mkdtemp(prefix="libration-ptc-rules-")
        _long_lived_tsa(cls.d, 2, name="Rules TSA")
        cls.ca_path = os.path.join(cls.d, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.d))
        # campus A: card A at 1 and 3, a card-free page at 2, card B at 4,
        # a card-free page at 5 (the head)
        cls.rows = [(1, CARD_A), (2, None), (3, CARD_A), (4, CARD_B),
                    (5, None)]

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.d, ignore_errors=True)

    def _both(self, bundle, *extra, head=None, file=None):
        path = file or os.path.join(self.d, f"b-{self.id()[-40:]}.json")
        if file is None:
            _to_file(bundle, path)
        res = verify_export(read_export(path), trusted_ca_pem=self.ca,
                            expected_head=head)
        if head is not None:
            extra = ("--head", f"{head['seq']}:{head['row_hash'].hex()}")
        rc, out = _cli(path, self.ca_path, *extra)
        said = f"in-process {res.failed_layer}: {res.detail!r}; CLI {rc}: {out!r}"
        self.assertEqual(res.failed_layer, _cli_layer(rc, out), said)
        self.assertEqual(rc, {None: 0, "unusable": 2}.get(res.failed_layer, 1),
                         said)
        return res, out, said

    def _campus(self, rows=None, tenant=TA, **kw):
        return _bundle(self.sign, _chain(tenant, rows or self.rows), **kw)

    def test_W1b_a_v2_bundle_with_card_free_events_is_GREEN_and_names_its_as_of(self):
        res, out, said = self._both(self._campus())
        self.assertTrue(res.ok, said)
        for text in (res.detail, out):
            self.assertIn("anchored: tenant chain seq 1..5 at ", text)
            self.assertIn("(checkpoint 'tenant')", text)

    def test_W3_the_frozen_v1_fixture_verifies_GREEN_from_its_bytes(self):
        path = GOLDEN / "proof_export_v1.json"
        self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(),
                         V1_FIXTURE_SHA256)
        res = verify_export(read_export(path), trusted_ca_pem=(
            GOLDEN / "proof_export_v1_ca.pem").read_bytes())
        rc, out = _cli(path, GOLDEN / "proof_export_v1_ca.pem")
        self.assertTrue(res.ok, res.detail)
        self.assertEqual(rc, 0, out)
        self.assertTrue(res.detail.startswith(
            "2 anchored card(s); all 2 events covered and verified"))
        self.assertTrue(out.startswith("GREEN: 2 anchored card(s); all 2 "
                                       "events covered and verified"))

    def test_W4a_a_v1_card_free_event_without_a_tenant_checkpoint_keeps_M_verdict(self):
        res, out, said = self._both(self._campus(tenant_to=None, version=None))
        self.assertEqual(res.detail.partition("\n")[0],
                         M_COVERAGE.format(seq=2), said)
        self.assertEqual(out.partition("\n")[0],
                         M_COVERAGE_CLI.format(seq=2), said)

    def test_W4b_a_v1_bundle_anchoring_nothing_keeps_M_verdict(self):
        events = _chain(TA, [(1, None)])
        bundle = {"events": events, "card_merkle": [], "checkpoints": [
            _signed(self.sign, hashlib.sha256(b"no card").digest(), 1, 1,
                    "stray")]}
        res, out, said = self._both(bundle)
        self.assertEqual((res.failed_layer, res.detail),
                         ("coverage", M_NOTHING), said)
        self.assertEqual(out, M_NOTHING_CLI + "\n", said)

    def test_W5a_a_v2_bundle_with_its_version_removed_is_judged_as_v1(self):
        bundle = self._campus()
        del bundle["format_version"]
        res, out, said = self._both(bundle)
        self.assertEqual(res.detail.partition("\n")[0],
                         M_COVERAGE.format(seq=2), said)
        self.assertEqual(out.partition("\n")[0],
                         M_COVERAGE_CLI.format(seq=2), said)

    def test_W5b_an_unknown_version_is_UNUSABLE_in_the_same_words(self):
        for v in (1, 3, "2", 2.0, True, None, [2]):
            with self.subTest(version=v):
                bundle = self._campus()
                bundle["format_version"] = v
                res, out, said = self._both(bundle)
                self.assertEqual((res.failed_layer, res.detail),
                                 ("unusable", UNKNOWN), said)
                self.assertEqual(out, f"UNUSABLE: {UNKNOWN}\n", said)

    # ── W6: forged card-free events ──
    def test_W6a_a_card_free_event_moved_to_a_wrong_position_fails(self):
        moved = self._campus()
        e = moved["events"][4]
        e["seq"] = 6  # the head page relabelled one seq on, re-derived
        _rederive(moved["events"], 4)
        res, out, said = self._both(moved)
        self.assertEqual(res.failed_layer, "coverage", said)
        self.assertNotIn("anchored: tenant", res.detail)
        # and moved inside the chain: the card after it breaks first
        inside = self._campus()
        evs = inside["events"]
        evs.insert(3, evs.pop(1))
        for i, ev in enumerate(evs, 1):
            ev["seq"] = i
        _rederive(evs, 1)
        res, out, said = self._both(inside)
        self.assertEqual(res.failed_layer, "merkle", said)

    def test_W6b_a_card_free_event_given_another_tenants_id_fails(self):
        for rederived in (False, True):
            with self.subTest(rederived=rederived):
                forged = self._campus()
                forged["events"][4]["tenant_id"] = TB
                if rederived:
                    _rederive(forged["events"], 4)
                res, out, said = self._both(forged)
                self.assertEqual(res.failed_layer,
                                 "coverage" if rederived else "canonical",
                                 said)

    def test_W6c_one_payload_byte_altered_fails(self):
        for rederived in (False, True):
            with self.subTest(rederived=rederived):
                forged = self._campus()
                forged["events"][4]["payload"]["page_id"] = "p-6"
                if rederived:
                    _rederive(forged["events"], 4)
                res, out, said = self._both(forged)
                self.assertEqual(res.failed_layer,
                                 "coverage" if rederived else "canonical",
                                 said)

    def test_W6d_another_tenants_genuine_event_and_checkpoint_spliced_in(self):
        other = self._campus([(1, CARD_C), (2, None)], tenant=TB)
        forged = self._campus()
        forged["events"][4] = copy.deepcopy(other["events"][1])
        forged["events"][4]["seq"] = 5
        forged["checkpoints"].append(copy.deepcopy(other["checkpoints"][-1]))
        res, out, said = self._both(forged)
        self.assertEqual(res.failed_layer, "canonical", said)
        # its bytes kept whole (seq 2 as signed): the chain refuses it
        spliced = self._campus()
        spliced["events"].append(copy.deepcopy(other["events"][1]))
        spliced["events"][-1]["seq"] = 6
        spliced["events"][-1]["canonical_bytes"] = _canon({
            "tenant_id": TB, "seq": 6, "card_id": None,
            "literal": "page.sent", "actor": {"type": "system_job",
                                              "ref": "paging.sweep"},
            "payload": other["events"][1]["payload"]})
        spliced["checkpoints"].append(copy.deepcopy(other["checkpoints"][-1]))
        res, out, said = self._both(spliced)
        self.assertEqual(res.failed_layer, "chain", said)

    # ── W7: dropped events, and the tail after the as-of checkpoint ──
    def test_W7a_a_card_free_event_dropped_from_inside_the_range_fails(self):
        dropped = self._campus()
        del dropped["events"][1]
        res, out, said = self._both(dropped)
        self.assertEqual(res.failed_layer, "chain", said)

    def test_W7b_a_card_free_event_AFTER_the_tenant_checkpoint_is_uncovered(self):
        late = self._campus(tenant_to=4)
        res, out, said = self._both(late)
        self.assertEqual(res.failed_layer, "coverage", said)
        self.assertTrue(out.startswith(M_COVERAGE_CLI.format(seq=5)), said)
        for text in (res.detail, out):
            self.assertIn("anchored: tenant chain seq 1..4 at ", text)

    def test_W7c_a_dropped_tail_names_its_as_of_and_fails_when_pinned(self):
        rows = self.rows[:4] + [(5, CARD_C)]  # a whole trailing card
        full = self._campus(rows, tenant_to=4)
        head = {"seq": 5, "row_hash": full["events"][-1]["row_hash"]}
        res, out, said = self._both(full, head=head)
        self.assertTrue(res.ok, said)
        cut = copy.deepcopy(full)
        del cut["events"][-1]
        res, out, said = self._both(cut)
        self.assertTrue(res.ok, said)  # unpinned: a clean tail drop, as at M
        for text in (res.detail, out):
            self.assertIn("anchored: tenant chain seq 1..4 at ", text)
            self.assertIn("HEAD NOT PINNED", text)
        res, out, said = self._both(cut, head=head)
        self.assertEqual(res.failed_layer, "truncation", said)

    # ── W8: checkpoint confusion, a failing token, a relabelled range ──
    def test_W8a_card_and_tenant_roots_never_coincide_one_event_tenant(self):
        from packages.spine.store.anchor import tenant_root
        from packages.spine.store.merkle import leaf_hash
        h = _chain(TA, [(1, CARD_A)])[0]["row_hash"]
        self.assertNotEqual(tenant_root([h]), leaf_hash(h))
        # the tenant checkpoint presented as the card's: the card is unanchored
        one = self._campus([(1, CARD_A)])
        del one["checkpoints"][0]
        res, out, said = self._both(one)
        self.assertEqual(res.failed_layer, "merkle", said)

    def test_W8b_a_card_checkpoint_presented_as_a_tenant_checkpoint_covers_nothing(self):
        two = self._campus([(1, CARD_A), (2, None)], tenant_to=None)
        card_cp = copy.deepcopy(two["checkpoints"][0])
        card_cp["checkpoint_id"] = "posing"
        two["checkpoints"].append(card_cp)
        res, out, said = self._both(two)
        self.assertEqual(res.failed_layer, "coverage", said)
        self.assertNotIn("tenant chain", res.detail)

    def test_W8c_a_tenant_checkpoint_whose_token_fails_covers_nothing(self):
        bad = self._campus()
        bad["checkpoints"][-1]["tsa1_ref"] = bad["checkpoints"][0]["tsa1_ref"]
        res, out, said = self._both(bad)
        self.assertEqual(res.failed_layer, "coverage", said)
        for text in (res.detail, out):
            self.assertIn("unverified: checkpoint 'tenant' [timestamp] over "
                          "the tenant chain through seq 5", text)

    def test_W8d_a_relabelled_range_covers_nothing(self):
        for seq_to in (4, 6):
            with self.subTest(seq_to=seq_to):
                bad = self._campus()
                bad["checkpoints"][-1]["seq_to"] = seq_to
                res, out, said = self._both(bad)
                self.assertEqual(res.failed_layer, "coverage", said)
                self.assertNotIn("anchored: tenant", res.detail)


    # ── the card-scoped route (the lead's D12; W12-W15, W17, W18) ──────────
    def _scoped(self, bundle, card, tenant_to=None):
        """The card-scoped shape from a full v2 bundle, as
        `export_card_scoped` writes it: the card's events only, each with
        its audit path (the producer's own `_tenant_path`) into the tenant
        tree over first..`tenant_to` (the tenant row's own range when
        None). Every checkpoint row is kept: rows carry no event."""
        from packages.spine.proof.export import _tenant_path
        b = copy.deepcopy(bundle)
        to = tenant_to or b["checkpoints"][-1]["seq_to"]
        seqs = [e["seq"] for e in b["events"]]
        hashes = [e["row_hash"] for e in b["events"] if e["seq"] <= to]
        b["events"] = [e for e in b["events"] if e["card_id"] == card]
        for e in b["events"]:
            e["tenant_path"] = _tenant_path(hashes, seqs.index(e["seq"]))
        b["card_merkle"] = [m for m in b["card_merkle"]
                            if m["card_id"] == card]
        return b

    def test_W11b_a_scoped_bundle_is_GREEN_under_the_scoped_first_line(self):
        res, out, said = self._both(self._scoped(self._campus(), CARD_A))
        self.assertTrue(res.ok, said)
        self.assertTrue(res.detail.startswith(
            "SCOPED proof, as of tenant checkpoint 'tenant' (tenant chain "
            "seq 1..5 at "), said)
        self.assertTrue(out.startswith(
            "GREEN (SCOPED): as of tenant checkpoint 'tenant' (tenant chain "
            "seq 1..5 at "), said)
        for text in (res.detail, out):
            self.assertIn("all 2 carried events covered and verified", text)

    def test_W12_one_of_the_cards_own_events_omitted_fails_at_merkle(self):
        bad = self._scoped(self._campus(), CARD_A)
        del bad["events"][0]  # seq 1, card A's first
        res, out, said = self._both(bad)
        self.assertEqual(res.failed_layer, "merkle", said)

    def test_W13_a_forged_audit_path_fails(self):
        good = self._scoped(self._campus(), CARD_A)
        flipped = copy.deepcopy(good)
        step = flipped["events"][1]["tenant_path"][0]
        step[1] = ("0" if step[1][0] != "0" else "1") + step[1][1:]
        # every path genuine, into the tree over 1..4, whose root no row
        # of this bundle carries
        into_other = self._scoped(self._campus(), CARD_A, tenant_to=4)
        unsigned = copy.deepcopy(good)  # the tenant row's token, flipped
        der = bytearray(base64.b64decode(unsigned["checkpoints"][-1]
                                         ["tsa1_ref"]))
        der[-1] ^= 0x01
        unsigned["checkpoints"][-1]["tsa1_ref"] = base64.b64encode(
            der).decode("ascii")
        theirs = self._scoped(self._campus(tenant=TB), CARD_A)
        borrowed = copy.deepcopy(good)  # another tenant's genuine path
        borrowed["events"][1]["tenant_path"] = (
            theirs["events"][1]["tenant_path"])
        spliced = copy.deepcopy(good)  # their genuine event, path and row
        spliced["events"][1] = theirs["events"][1]
        spliced["checkpoints"].append(dict(theirs["checkpoints"][-1],
                                           checkpoint_id="theirs"))
        for name, bad in (("one sibling byte", flipped),
                          ("into another checkpoint's root", into_other),
                          ("its checkpoint's token fails", unsigned),
                          ("another tenant's path", borrowed),
                          ("another tenant's event, path and row", spliced)):
            with self.subTest(name):
                res, out, said = self._both(bad)
                self.assertEqual(res.failed_layer, "chain", said)
                self.assertFalse(out.startswith("GREEN"), said)

    def test_W14_card_Bs_event_presented_as_card_As_fails(self):
        full = self._campus()
        b_event = copy.deepcopy(self._scoped(full, CARD_B)["events"][0])
        b_event["card_id"] = CARD_A
        as_is = self._scoped(full, CARD_A)
        as_is["events"].append(copy.deepcopy(b_event))
        res, out, said = self._both(as_is)
        self.assertEqual(res.failed_layer, "canonical", said)
        for keep_path, want in ((True, "chain"), (False, "merkle")):
            with self.subTest(keep_path=keep_path):
                rederived = self._scoped(full, CARD_A)
                rederived["events"].append(copy.deepcopy(b_event))
                _rederive(rederived["events"], 2)  # on its genuine prev
                if not keep_path:  # a linked event needs no path
                    del rederived["events"][2]["tenant_path"]
                res, out, said = self._both(rederived)
                self.assertEqual(res.failed_layer, want, said)

    def test_W15_a_full_chain_bundle_with_a_hole_never_gets_full_chain_words(self):
        """A full-chain v2 bundle with the page at seq 2 removed and audit
        paths added. With the page at seq 5 still carried it fails at
        `coverage` (the scoped route covers no card-free event); without
        it, it verifies ONLY under the scoped first line, which says the
        events it omits are not shown and that the signed tree is not
        proven to be the whole chain: it never claims every event."""
        from packages.spine.proof.export import _tenant_path
        for rows, want in ((self.rows, "coverage"), (self.rows[:4], None)):
            with self.subTest(head=rows[-1][0]):
                holed = copy.deepcopy(self._campus(rows))
                hashes = [e["row_hash"] for e in holed["events"]]
                for i, e in enumerate(holed["events"]):
                    e["tenant_path"] = _tenant_path(hashes, i)
                del holed["events"][1]
                res, out, said = self._both(holed)
                self.assertEqual(res.failed_layer, want, said)
                self.assertNotIn(f"all {len(rows) - 1} events covered",
                                 res.detail + out)
                if want is None:
                    self.assertTrue(res.detail.startswith("SCOPED proof"),
                                    said)
                    self.assertTrue(out.startswith("GREEN (SCOPED)"), said)
        without = copy.deepcopy(self._campus())
        del without["events"][1]  # and with no paths: the chain refuses
        res, out, said = self._both(without)
        self.assertEqual(res.failed_layer, "chain", said)

    def test_W17_a_pinned_head_on_a_scoped_bundle_is_never_reached_unproven(self):
        full = self._campus()
        head = {"seq": 5, "row_hash": full["events"][-1]["row_hash"]}
        res, out, said = self._both(self._scoped(full, CARD_A), head=head)
        self.assertEqual(res.failed_layer, "truncation", said)
        self.assertNotIn("head pinned and reached", res.detail + out)

    def test_W18_a_GAPPED_scoped_bundle_with_its_version_removed_fails_as_v1(self):
        bad = self._scoped(self._campus(), CARD_A)
        del bad["format_version"]
        res, out, said = self._both(bad)
        self.assertEqual(res.failed_layer, "chain", said)
        self.assertEqual(res.detail, "event seq 3: prev_hash is not the prior "
                         "row's row_hash (export must be genesis-rooted)",
                         said)

    def test_W27_the_one_pass_roots_equal_the_definitions_on_every_prefix(self):
        """F17: on seeded random chains (gaps in seq; events spread over
        several cards and card-free events), a stub cursor serves every row
        an honest producer could write: a tenant row at every prefix from
        the first seq (`anchor.tenant_root`) and each card's own row at
        every prefix of its events (`merkle.merkle_root` over its leaves).
        None is refused, so every root the one pass gives equals the
        definition's. Each row with one byte of its root changed is
        refused, naming that row and its own range; so is a tenant root
        served with its seq_from one past the first seq, and a row ending
        below the first seq."""
        import random
        from packages.spine.store.anchor import (
            _signed_rows_still_match, tenant_root)
        from packages.spine.store.merkle import leaf_hash, merkle_root

        class Cur:
            """The check's one SELECT, served in its ORDER BY."""

            def __init__(self, served):
                self.served = sorted(served,
                                     key=lambda r: (-r[2], r[1], r[0]))

            def execute(self, sql, params):
                self.sql = sql

            def fetchall(self):
                return list(self.served)

        refused = "the chain no longer matches checkpoint {} over seq {}..{}, "
        for seed in range(6):
            rnd = random.Random(7654 + seed)
            seq, chain = rnd.randint(1, 4), []
            cards = [f"card-{seed}-{i}" for i in range(rnd.randint(1, 4))]
            for _ in range(rnd.randint(1, 160)):
                chain.append((seq, rnd.randbytes(32),
                              rnd.choice(cards + [None])))
                seq += rnd.randint(1, 3)
            first, head = chain[0][0], chain[-1][0]
            honest = [(f"t-{i}", first, s, tenant_root(
                [h for _s, h, _c in chain[:i + 1]]))
                for i, (s, _h, _c) in enumerate(chain)]
            for card in cards:
                own = [(s, h) for s, h, c in chain if c == card]
                honest += [(f"{card}-{i}", own[0][0], s, merkle_root(
                    [leaf_hash(h) for _s, h in own[:i + 1]]))
                    for i, (s, _h) in enumerate(own)]
            whole = tenant_root([h for _s, h, _c in chain])
            odd = [("off-by-one", first + 1, head, whole),
                   ("below-first", first, first - 1, whole)]
            said = (f"seed {seed}: {len(chain)} events, seq {first}..{head}, "
                    f"{len(honest)} honest rows, {len(honest)} altered, "
                    f"{len(odd)} misplaced")
            print(f"\nW27 — {said}", file=sys.stderr)
            with self.subTest(seed=seed):
                self.assertIsNone(_signed_rows_still_match(
                    Cur(honest), "t", chain), said)
                for i, (k, f, t, r) in enumerate(honest):
                    bad = list(honest)
                    bad[i] = (k, f, t, bytes([r[0] ^ 1]) + r[1:])
                    with self.assertRaises(ValueError) as caught:
                        _signed_rows_still_match(Cur(bad), "t", chain)
                    self.assertEqual(str(caught.exception).partition(
                        "a row already")[0], refused.format(k, f, t), said)
                for k, f, t, r in odd:
                    with self.assertRaises(ValueError) as caught:
                        _signed_rows_still_match(
                            Cur(honest + [(k, f, t, r)]), "t", chain)
                    self.assertEqual(str(caught.exception).partition(
                        "a row already")[0], refused.format(k, f, t), said)

class CardFreeEventsOnARealCampus(unittest.TestCase):
    """The drive through the real writer, the real fold and the real
    chain organ (`worker._seal`), then a real export and both verifiers."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-ptc-tsa-")
        _long_lived_tsa(cls.tsa_dir, 2)
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))
        cls.workdir = tempfile.mkdtemp(prefix="libration-ptc-")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _export(self, tenant, card, name):
        path = os.path.join(self.workdir, name)
        write_export(path, export_card(self.conn, tenant_id=tenant,
                                       card_id=card))
        return path

    def test_W1_a_card_free_page_rides_inside_a_GREEN_proof(self):
        """F1. RED on 029dfb7f1 (both verifiers refuse at `coverage`, naming
        the page's seq); GREEN once `_seal` writes the tenant checkpoint."""
        _campus(self.conn, T1, "tenant-checkpoint")
        card = _card_event(self.conn, T1)
        _card_free_page(self.conn, T1)
        out = _seal(self.conn, fold_conn=self.conn, tenant_id=T1, sign=self.sign)
        self.assertEqual(out["sealed"], 2, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "AND card_id IS NULL AND literal = 'page.sent'",
                        (T1,))
            [(page_seq,)] = cur.fetchall()
        path = self._export(T1, card, "w1.json")
        res = verify_export(read_export(path), trusted_ca_pem=self.ca)
        rc, line = _cli(path, self.ca_path)
        said = (f"page seq {page_seq}; in-process: {res.failed_layer} / "
                f"{res.detail!r}; CLI exit {rc}: {line!r}")
        print(f"\nW1 verdicts — {said}", file=sys.stderr)
        self.assertTrue(res.ok, said)
        self.assertEqual(rc, 0, said)

    def test_W1c_the_chain_organ_signs_a_tenant_checkpoint_when_the_head_moved(self):
        """D11 (the lead's, round 2): owed is read from the record, as
        `_unanchored_cards` reads a card's: a chain head under no tenant
        checkpoint over first seq..head. One on every beat that folds an
        event (a card's or a card-free one), none on an idle beat, for a
        card-only campus and for a campus with a page alike. RED at
        beea991e9, whose rule signed only for a card-free event."""
        for tenant, slug, page_first in (
                ("00000000-0000-4000-8000-00000076270d", "cadence-cards", False),
                ("00000000-0000-4000-8000-00000076270e", "cadence-page", True)):
            with self.subTest(slug=slug):
                self._cadence(tenant, slug, page_first)

    def _cadence(self, tenant, slug, page_first):
        _campus(self.conn, tenant, slug)

        def seal():
            return _seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)

        def rows():
            """(card rows, tenant rows): a row is the tenant's when its
            range is first seq..head-at-signing and its root IS the tenant
            root over that range, recomputed here."""
            from packages.spine.store.anchor import tenant_root
            with self.conn.cursor() as cur:
                cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                            "tenant_id = %s ORDER BY seq", (tenant,))
                chain = [(s, bytes(h)) for s, h in cur.fetchall()]
                cur.execute("SELECT seq_from, seq_to, root_hash FROM "
                            "spine.checkpoints WHERE tenant_id = %s",
                            (tenant,))
                cps = cur.fetchall()
            ten = sum(1 for sf, st, r in cps if sf == chain[0][0] and
                      bytes(r) == tenant_root([h for s, h in chain
                                               if s <= st]))
            return len(cps) - ten, ten
        if page_first:  # a page alone first: the card-free beat
            _card_free_page(self.conn, tenant)
            self.assertEqual(seal(), {"sealed": 1, "quarantined": 0,
                                      "anchored": 0, "anchoring": "on",
                                      "tenant_anchored": 1})
            self.assertEqual(rows(), (0, 1))
            self.assertEqual(seal(), {"sealed": 0, "quarantined": 0,
                                      "anchored": 0, "anchoring": "on"})
            self.assertEqual(rows(), (0, 1))  # idle: nothing owed
        base = 1 if page_first else 0
        _card_event(self.conn, tenant, f"n-{slug}-1")
        self.assertEqual(seal(), {"sealed": 1, "quarantined": 0,
                                  "anchored": 1, "anchoring": "on",
                                  "tenant_anchored": 1})
        self.assertEqual(rows(), (1, base + 1))
        self.assertEqual(seal(), {"sealed": 0, "quarantined": 0,
                                  "anchored": 0, "anchoring": "on"})
        self.assertEqual(rows(), (1, base + 1))  # idle: nothing owed
        _card_free_page(self.conn, tenant)
        self.assertEqual(seal(), {"sealed": 1, "quarantined": 0,
                                  "anchored": 0, "anchoring": "on",
                                  "tenant_anchored": 1})
        self.assertEqual(rows(), (1, base + 2))
        self.assertEqual(seal(), {"sealed": 0, "quarantined": 0,
                                  "anchored": 0, "anchoring": "on"})
        self.assertEqual(rows(), (1, base + 2))  # idle: nothing owed
        _card_event(self.conn, tenant, f"n-{slug}-2")
        self.assertEqual(seal(), {"sealed": 1, "quarantined": 0,
                                  "anchored": 1, "anchoring": "on",
                                  "tenant_anchored": 1})
        self.assertEqual(rows(), (2, base + 3))  # every moving beat, one


    def _stage(self, tenant, card, literal, note):
        with self.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)",
                        (tenant,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s,%s,%s,%s)",
                (tenant, card, literal, json.dumps({"notice_id": note,
                 "_actor": {"type": "human", "ref": APPROVER}})))

    def test_W11_the_card_scoped_export_carries_one_card_and_verifies(self):
        """D12 through the real producer after a real beat: two cards and a
        card-free page; card A's scoped bundle is GREEN under the scoped
        first line and carries nothing of card B or the page. A later event
        of card B folded with no signer (past the tenant checkpoint, under
        no card checkpoint) leaves A's scoped proof GREEN, while A's
        full-chain export fails, as before."""
        from packages.spine.proof.export import export_card_scoped
        tenant = "00000000-0000-4000-8000-000000762711"
        _campus(self.conn, tenant, "card-scoped")
        card_a = _card_event(self.conn, tenant, "n-w11-alpha")
        card_b = _card_event(self.conn, tenant, "n-w11-bravo")
        _card_free_page(self.conn, tenant)
        _seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)

        def scoped(name):
            path = os.path.join(self.workdir, name)
            write_export(path, export_card_scoped(
                self.conn, tenant_id=tenant, card_id=card_a))
            return path
        path = scoped("w11-a.json")
        raw = pathlib.Path(path).read_bytes()
        for literal in (card_b, "n-w11-bravo", "page.sent", "quarantine"):
            self.assertNotIn(literal.encode(), raw, literal)
        bundle = read_export(path)
        self.assertEqual({e["card_id"] for e in bundle["events"]}, {card_a})
        for name, p in (("before", path),):
            res = verify_export(read_export(p), trusted_ca_pem=self.ca)
            rc, out = _cli(p, self.ca_path)
            said = f"in-process: {res.detail!r}; CLI exit {rc}: {out!r}"
            print(f"\nW11 scoped {name} — {said}", file=sys.stderr)
            self.assertTrue(res.ok, said)
            self.assertEqual(rc, 0, said)
            self.assertTrue(res.detail.startswith("SCOPED proof"), said)
            self.assertTrue(out.startswith("GREEN (SCOPED)"), said)
        self._stage(tenant, card_b, "notice.approved", "n-w11-bravo-2")
        self.assertEqual(_seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=None)
                         ["sealed"], 1)
        after = scoped("w11-a-after.json")
        res = verify_export(read_export(after), trusted_ca_pem=self.ca)
        rc, out = _cli(after, self.ca_path)
        said = f"in-process: {res.detail!r}; CLI exit {rc}: {out!r}"
        print(f"\nW11 scoped after — {said}", file=sys.stderr)
        self.assertTrue(res.ok, said)
        self.assertEqual(rc, 0, said)
        full = self._export(tenant, card_a, "w11-a-full.json")
        res = verify_export(read_export(full), trusted_ca_pem=self.ca)
        rc, out = _cli(full, self.ca_path)
        said = f"in-process: {res.failed_layer} / {res.detail!r}; CLI {rc}: {out!r}"
        print(f"\nW11 full-chain after — {said}", file=sys.stderr)
        self.assertEqual(res.failed_layer, "merkle", said)
        self.assertEqual(_cli_layer(rc, out), "merkle", said)

    def test_W16_the_scoped_producer_refuses_in_words(self):
        """D12(c): no partial bundle — a card no tenant checkpoint covers
        yet, and a card a `card.merged` event links."""
        from packages.spine.proof.export import export_card_scoped
        tenant = "00000000-0000-4000-8000-000000762716"
        _campus(self.conn, tenant, "card-scoped-refusals")
        card = _card_event(self.conn, tenant, "n-w16-1")
        _seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)
        late = _card_event(self.conn, tenant, "n-w16-2")
        _seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=None)  # folded, unsigned
        with self.assertRaisesRegex(ValueError, "no tenant checkpoint "
                                    "covers card .* newest event"):
            export_card_scoped(self.conn, tenant_id=tenant, card_id=late)
        export_card_scoped(self.conn, tenant_id=tenant, card_id=card)  # ok
        self._stage(tenant, card, "card.merged", "n-w16-merge")
        _seal(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)
        with self.assertRaisesRegex(ValueError, "linked by a card.merged "
                                    "event"):
            export_card_scoped(self.conn, tenant_id=tenant, card_id=card)

#: W2's and W10's own campuses (minted here, claimed nowhere else)
T_W2 = "00000000-0000-4000-8000-000000762702"
T_STRAY = "00000000-0000-4000-8000-000000762703"
T_W10 = "00000000-0000-4000-8000-000000762710"
#: round 5's campuses (W19-W23; minted here, claimed nowhere else)
T_W19 = "00000000-0000-4000-8000-000000197649"
T_W20 = "00000000-0000-4000-8000-000000207649"
T_W21 = "00000000-0000-4000-8000-000000217649"
T_W22 = "00000000-0000-4000-8000-000000227649"
T_W23 = "00000000-0000-4000-8000-000000237649"
#: round 6's campus (W24; minted here, claimed nowhere else)
T_W24 = "00000000-0000-4000-8000-000000247650"
#: the campuses (W25, W26, W28; minted here, claimed nowhere else)
T_W25 = "00000000-0000-4000-8000-000000257654"
T_W26 = "00000000-0000-4000-8000-000000267654"
T_W28 = "00000000-0000-4000-8000-000000287654"
#: W29's and W30's campuses (minted here, claimed nowhere else)
T_W29 = "00000000-0000-4000-8000-000000297655"
T_W30 = "00000000-0000-4000-8000-000000307655"
#: the chain organ's refusal (`anchor.checkpoint_tenant`), as the beat says it
REFUSED = "ValueError: the chain no longer matches checkpoint "
#: W10's witnessed seat: a fictional handle, and migration 0092's sandbox
#: password, documented there in the open (`test_console_ledger.py`'s PW)
SEAT, SEAT_PW = "registrar-quill", "meridian-sandbox"


def _gate_card(conn, tenant):
    """One card AT THE TERMINAL'S GATE (verified resolved, protection
    complete), carrying one staged event for the beat to fold and anchor:
    `test_terminal_organ.py`'s `_card`, re-stated for this module."""
    with conn.cursor() as cur:
        cur.execute("SELECT set_config('app.tenant_id',%s,false)", (tenant,))
        cur.execute(
            "INSERT INTO spine.cards (tenant_id, base, resolve, protect, "
            "overlay) VALUES (%s,'active','verified_resolved',"
            "'protect_complete','none') RETURNING card_id::text", (tenant,))
        card = cur.fetchone()[0]
        cur.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, "
            "payload) VALUES (%s,%s,'understand.pipeline_completed',%s)",
            (tenant, card, '{"degraded": false, "_actor": '
             '{"type": "ai_run", "ref": "understand.pipeline"}}'))
    return card


def _rewrite_at_rest(conn, tenant, seq):
    """An insider's rewrite of event `seq` IN PLACE (doors 7647 and 7648,
    B1): one key added to its payload, its canonical bytes re-made by the
    producer's own `_canonical`, its row hash, every later row's
    `prev_hash` and `row_hash` and the chain head re-derived, the
    insert-only trigger disabled and re-enabled `ENABLE ALWAYS` inside one
    transaction, as `test_terminal_organ.py`'s laundering test does. The
    chain stays consistent; only the rows already signed can say it
    changed."""
    from packages.spine.store.fold import _canonical
    before = conn.execute("SELECT current_setting('event_triggers')").fetchone()[0]
    with conn.transaction(), conn.cursor() as cur:
        # Administrator-only sabotage fixture; SET LOCAL ends at commit.
        cur.execute("SET LOCAL event_triggers = off")
        cur.execute("SELECT event_id, canonical_bytes, prev_hash FROM "
                    "spine.events WHERE tenant_id = %s AND seq >= %s "
                    "ORDER BY seq", (tenant, seq))
        rows = cur.fetchall()
        cur.execute("ALTER TABLE spine.events "
                    "DISABLE TRIGGER events_insert_only")
        prev = bytes(rows[0][2] or b"")
        for i, (event, canonical, _prev) in enumerate(rows):
            envelope = json.loads(bytes(canonical))
            if i == 0:
                envelope["payload"]["rewritten_at_rest"] = True
            canonical = _canonical(envelope)
            row_hash = hashlib.sha256(prev + canonical).digest()
            cur.execute("UPDATE spine.events SET payload = %s, "
                        "canonical_bytes = %s, prev_hash = %s, "
                        "row_hash = %s WHERE tenant_id = %s "
                        "AND event_id = %s",
                        (json.dumps(envelope["payload"]), canonical,
                         prev or None, row_hash, tenant, event))
            prev = row_hash
        cur.execute("UPDATE spine.chain_state SET head_hash = %s "
                    "WHERE tenant_id = %s", (prev, tenant))
        cur.execute("ALTER TABLE spine.events "
                    "ENABLE ALWAYS TRIGGER events_insert_only")
    if conn.execute("SELECT current_setting('event_triggers')").fetchone()[0] != before:
        raise AssertionError("admin fixture left event triggers suspended")
    assert_guard_census(conn)


def _drop_first_at_rest(conn, tenant, delete_leaves=False):
    """An insider's deletion of the chain's FIRST event at rest: the event
    deleted, every later event re-derived from a NULL `prev_hash` (the
    tail's payload gaining one key) and the chain head re-derived, with
    `events_insert_only` disabled and re-enabled `ENABLE ALWAYS` inside one
    transaction, as `_rewrite_at_rest` does; with `delete_leaves`, every
    `card_merkle` leaf of the tenant deleted too, its trigger handled the
    same way. `checkpoints_insert_only` is never touched."""
    from packages.spine.store.fold import _canonical
    before = conn.execute("SELECT current_setting('event_triggers')").fetchone()[0]
    with conn.transaction(), conn.cursor() as cur:
        # Administrator-only sabotage fixture; SET LOCAL ends at commit.
        cur.execute("SET LOCAL event_triggers = off")
        cur.execute("SELECT event_id, canonical_bytes FROM spine.events "
                    "WHERE tenant_id = %s ORDER BY seq", (tenant,))
        rows = cur.fetchall()
        cur.execute("ALTER TABLE spine.events "
                    "DISABLE TRIGGER events_insert_only")
        if delete_leaves:
            cur.execute("ALTER TABLE spine.card_merkle "
                        "DISABLE TRIGGER card_merkle_insert_only")
            cur.execute("DELETE FROM spine.card_merkle WHERE tenant_id = %s",
                        (tenant,))
        cur.execute("DELETE FROM spine.events WHERE tenant_id = %s "
                    "AND event_id = %s", (tenant, rows[0][0]))
        prev = b""
        for i, (event, canonical) in enumerate(rows[1:], 1):
            envelope = json.loads(bytes(canonical))
            if i == len(rows) - 1:
                envelope["payload"]["rewritten_at_rest"] = True
            canonical = _canonical(envelope)
            row_hash = hashlib.sha256(prev + canonical).digest()
            cur.execute("UPDATE spine.events SET payload = %s, "
                        "canonical_bytes = %s, prev_hash = %s, "
                        "row_hash = %s WHERE tenant_id = %s "
                        "AND event_id = %s",
                        (json.dumps(envelope["payload"]), canonical,
                         prev or None, row_hash, tenant, event))
            prev = row_hash
        cur.execute("UPDATE spine.chain_state SET head_hash = %s "
                    "WHERE tenant_id = %s", (prev, tenant))
        if delete_leaves:
            cur.execute("ALTER TABLE spine.card_merkle "
                        "ENABLE ALWAYS TRIGGER card_merkle_insert_only")
        cur.execute("ALTER TABLE spine.events "
                    "ENABLE ALWAYS TRIGGER events_insert_only")
    if conn.execute("SELECT current_setting('event_triggers')").fetchone()[0] != before:
        raise AssertionError("admin fixture left event triggers suspended")
    assert_guard_census(conn)


class TheDocumentedFlowsCarryACardFreeEvent(unittest.TestCase):
    """W2 (the worker terminal) and W10 (the console route), each through
    the real seams on a campus holding one card-free page by the real
    writer. Both RED on 029dfb7f1 at `coverage`; GREEN at this head.
    W19-W23 (round 5, doors 7647 and 7648) drive `worker.beat` with the
    signer and the pinned CA over a chain rewritten at rest, a sealing
    beat, and an honest campus. W24 (round 6) rewrites as W21 does and
    INSERTs a row past every signed row before the beat."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-ptc-flow-tsa-")
        _long_lived_tsa(cls.tsa_dir, 2, name="Flow TSA")
        cls.ca_path = os.path.join(cls.tsa_dir, "ca.crt")
        with open(cls.ca_path, "rb") as f:
            cls.ca = f.read()
        cls.sign = staticmethod(local_tsa_signer(cls.tsa_dir))
        cls.workdir = tempfile.mkdtemp(prefix="libration-ptc-flow-")

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        shutil.rmtree(cls.workdir, ignore_errors=True)

    def _base(self, tenant, card):
        with self.conn.cursor() as cur:
            cur.execute("SELECT base FROM spine.cards WHERE tenant_id = %s "
                        "AND card_id = %s", (tenant, card))
            return cur.fetchone()[0]

    def test_W2_the_terminal_SEALS_a_card_on_a_campus_with_a_page(self):
        """F1 through the worker terminal (organ 10): one card at the
        pending-proof gate and one card-free page by the real writer, then
        `worker.beat` with a test TSA signer and the pinned CA. RED on
        029dfb7f1 (the card held at `coverage`); GREEN here: the terminal
        resolves it and the seal names a checkpoint over the card's own
        root."""
        from packages.spine import worker
        from packages.spine.store.merkle import leaf_hash, merkle_root
        _campus(self.conn, T_W2, "terminal-page")
        card = _gate_card(self.conn, T_W2)
        _card_free_page(self.conn, T_W2)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_W2, sign=self.sign)
        self.assertEqual(out["errors"], {}, out)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_W2, sign=self.sign,
                          trusted_ca_pem=self.ca)
        said = f"terminal: {out.get('terminal')!r}; errors: {out['errors']!r}"
        print(f"\nW2 terminal — {said}", file=sys.stderr)
        self.assertEqual(out["errors"], {}, said)
        self.assertEqual(out["terminal"]["sealing"]["sealed"], 1, said)
        self.assertEqual({k: v for k, v in out["terminal"].items()
                          if k != "sealing"}, {"resolved": 1, "returned": 0,
                                           "held": []}, said)
        self.assertEqual(self._base(T_W2, card), "resolved")
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload->>'checkpoint_id' FROM "
                        "spine.event_staging WHERE tenant_id = %s AND "
                        "literal = 'card.proof_finalized'", (T_W2,))
            [(named,)] = cur.fetchall()
            cur.execute("SELECT root_hash, seq_to FROM spine.checkpoints "
                        "WHERE tenant_id = %s AND checkpoint_id = %s",
                        (T_W2, named))
            [(root, seq_to)] = cur.fetchall()
            cur.execute("SELECT row_hash FROM spine.events WHERE tenant_id "
                        "= %s AND card_id = %s AND seq <= %s ORDER BY seq",
                        (T_W2, card, seq_to))
            own = merkle_root([leaf_hash(bytes(h)) for (h,) in
                               cur.fetchall()])
        self.assertEqual(bytes(root), own,
                         "the seal names a checkpoint not over the card's "
                         "own root")

    def test_W2b_a_tenant_row_that_fails_is_never_SILENT_on_a_seal(self):
        """Door 4481 A2's law (`worker._terminal`: a stray row is never
        silent), for the tenant chain: on a GREEN that seals a card, an
        `unverified:` line over the tenant chain (a newer tenant row whose
        token fails, an older one covering every card-free event) is
        reported under `unverified`, as a card's is."""
        from packages.spine import worker
        _campus(self.conn, T_STRAY, "terminal-stray")
        card = _gate_card(self.conn, T_STRAY)
        _card_free_page(self.conn, T_STRAY)
        worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_STRAY, sign=self.sign)
        _card_event(self.conn, T_STRAY, "n-stray")  # the head moves on
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_STRAY, sign=self.sign)
        self.assertEqual(out["errors"], {}, out)
        before = self.conn.execute(
            "SELECT current_setting('event_triggers')").fetchone()[0]
        with self.conn.transaction(), self.conn.cursor() as cur:
            # Administrator-only tamper: guard suspension is transaction-local.
            cur.execute("SET LOCAL event_triggers = off")
            cur.execute("SELECT checkpoint_id::text, seq_to, tsa1_ref FROM "
                        "spine.checkpoints WHERE tenant_id = %s AND seq_from "
                        "= (SELECT min(seq) FROM spine.events WHERE "
                        "tenant_id = %s) ORDER BY seq_to DESC, issued_at "
                        "DESC LIMIT 1", (T_STRAY, T_STRAY))
            newest, seq_to, token = cur.fetchone()
            der = bytearray(base64.b64decode(token))
            der[-1] ^= 0x01  # the signature's last byte, flipped at rest
            cur.execute("ALTER TABLE spine.checkpoints "
                        "DISABLE TRIGGER checkpoints_insert_only")
            cur.execute("UPDATE spine.checkpoints SET tsa1_ref = %s "
                        "WHERE tenant_id = %s AND checkpoint_id = %s",
                        (base64.b64encode(der).decode("ascii"), T_STRAY,
                         newest))
            cur.execute("ALTER TABLE spine.checkpoints "
                        "ENABLE ALWAYS TRIGGER checkpoints_insert_only")
        self.assertEqual(self.conn.execute(
            "SELECT current_setting('event_triggers')").fetchone()[0], before)
        assert_guard_census(self.conn)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_STRAY, sign=self.sign,
                          trusted_ca_pem=self.ca)
        stray = (f"unverified: checkpoint {newest} [timestamp] over the "
                 f"tenant chain through seq {seq_to}")
        self.assertEqual(out["errors"], {}, out)
        self.assertEqual(out["terminal"]["sealing"]["sealed"], 1)
        self.assertEqual({k: v for k, v in out["terminal"].items()
                          if k != "sealing"}, {"resolved": 1, "returned": 0,
                                           "held": [],
                                           "unverified": [stray]})
        self.assertEqual(self._base(T_STRAY, card), "resolved")

    def test_W10_the_console_route_serves_a_bundle_both_verifiers_pass(self):
        """F1 through the documented flow (round 1's item 6): the real
        writer stages the page; the beat's `_seal` folds and signs; a
        witnessed operator signs in through the real login seam and
        `GET /api/console/cards/{card_id}/export` serves the bundle through
        the TestClient and the real guard; the served bytes go to a file;
        both verifiers verify that file. RED on 029dfb7f1 in both at
        `coverage`; GREEN here, with the tenant `anchored:` line."""
        from fastapi.testclient import TestClient
        from packages.spine.api.app import app
        _campus(self.conn, T_W10, "console-route-page")
        card = _card_event(self.conn, T_W10, "n-w10")
        _card_free_page(self.conn, T_W10)
        _seal(self.conn, fold_conn=self.conn, tenant_id=T_W10, sign=self.sign)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s,%s,'Registrar "
                "Quill',crypt(%s,gen_salt('bf')))", (T_W10, SEAT, SEAT_PW))
        app_dsn = install_app_login(self)
        for k, v in (("SPINE_DATABASE_URL", app_dsn),
                     ("SPINE_TENANT_ID", T_W10),
                     ("SPINE_SESSION_SECRET", "test-session-secret")):
            if k in os.environ:
                self.addCleanup(os.environ.__setitem__, k, os.environ[k])
            else:
                self.addCleanup(os.environ.pop, k, None)
            os.environ[k] = v
        client = TestClient(app)
        r = client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 401, "the guard let a cookieless "
                         "caller through")
        r = client.post("/api/console/session/login",
                        json={"handle": SEAT, "password": SEAT_PW})
        self.assertEqual(r.status_code, 200, r.text)
        r = client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(r.status_code, 200, r.text)
        path = os.path.join(self.workdir, "w10-served.json")
        with open(path, "wb") as f:
            f.write(r.content)
        res = verify_export(read_export(path), trusted_ca_pem=self.ca)
        rc, out = _cli(path, self.ca_path)
        said = (f"in-process: {res.failed_layer} / {res.detail!r}; "
                f"CLI exit {rc}: {out!r}")
        print(f"\nW10 verdicts — {said}", file=sys.stderr)
        self.assertTrue(res.ok, said)
        self.assertEqual(rc, 0, said)
        for text in (res.detail, out):
            self.assertIn("anchored: tenant chain seq 1..", text)

    # ── round 5 (doors 7647 and 7648): B1's witnesses, B3's, an honest campus
    def _count(self, tenant):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.checkpoints "
                        "WHERE tenant_id = %s", (tenant,))
            return cur.fetchone()[0]

    def _tenant_ranges(self, tenant):
        """The TENANT's rows, (checkpoint_id, seq_from, seq_to) by seq_to
        then issue: from the chain's first seq, over the tenant root of
        the chain as the store holds it, recomputed here."""
        from packages.spine.store.anchor import tenant_root
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                        "tenant_id = %s ORDER BY seq", (tenant,))
            chain = [(s, bytes(h)) for s, h in cur.fetchall()]
            cur.execute("SELECT checkpoint_id::text, seq_from, seq_to, "
                        "root_hash FROM spine.checkpoints WHERE tenant_id "
                        "= %s ORDER BY seq_to, issued_at", (tenant,))
            return [(k, f, t) for k, f, t, r in cur.fetchall()
                    if f == chain[0][0] and bytes(r) == tenant_root(
                        [h for s, h in chain if s <= t])]

    def _rewritten(self, tenant, slug, pages, target, staged_after=False,
                   outrun=False):
        """W19-W21: a bystander card and a card at the gate, anchored on a
        beat with the signer and no pinned authority; `pages` card-free
        pages by the real writer, each on a beat with the signer; then the
        event at chain position `target` rewritten at rest (with `outrun`,
        W24's row INSERTed past every signed row; and, with
        `staged_after`, one honest page staged, so the head moves); then
        ONE beat with the signer and the pinned CA. Nothing may be signed,
        the beat must say why, and the card holds at `coverage` in both
        verifiers."""
        from packages.spine import worker
        _campus(self.conn, tenant, slug)
        _card_event(self.conn, tenant, f"n-{slug}")  # the bystander
        card = _gate_card(self.conn, tenant)
        for i in range(pages + 1):
            if i:
                _card_free_page(self.conn, tenant)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)
            self.assertEqual(out["errors"], {}, out)
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "ORDER BY seq", (tenant,))
            rewritten = [s for (s,) in cur.fetchall()][target]
        _rewrite_at_rest(self.conn, tenant, rewritten)
        if outrun:
            # W24 (F14): one honest page folded on a beat with no signer
            # configured, so the head is past every signed row; then ONE
            # row INSERTed with no trigger disabled (the insert-only
            # trigger allows inserts), from the first seq to that head,
            # over the rewritten chain's root, carrying the newest row's
            # token: the authority's genuine signature over another root
            # and range, so it does not verify for this row's
            from packages.spine.store.anchor import tenant_root
            _card_free_page(self.conn, tenant)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=tenant)
            self.assertEqual(out["errors"], {}, out)
            with self.conn.cursor() as cur:
                cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                            "tenant_id = %s ORDER BY seq", (tenant,))
                chain = cur.fetchall()
                cur.execute("SELECT tsa1_ref FROM spine.checkpoints WHERE "
                            "tenant_id = %s ORDER BY seq_to DESC, "
                            "issued_at DESC LIMIT 1", (tenant,))
                [token] = cur.fetchone()
                cur.execute("INSERT INTO spine.checkpoints (tenant_id, "
                            "seq_from, seq_to, root_hash, tsa1_ref) VALUES "
                            "(%s,%s,%s,%s,%s)",
                            (tenant, chain[0][0], chain[-1][0], tenant_root(
                                [bytes(h) for _s, h in chain]), token))
        if staged_after:
            _card_free_page(self.conn, tenant)
        before = self._count(tenant)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        after = self._count(tenant)
        path = os.path.join(self.workdir, f"{slug}.json")
        write_export(path, export_card(self.conn, tenant_id=tenant,
                                       card_id=card))
        res, cli, said = TenantCheckpointRules._both(self, None, file=path)
        said = (f"rows {before} -> {after}; chain {out.get('chain')!r}; "
                f"errors {out['errors']!r}; terminal "
                f"{out.get('terminal')!r}; {said}")
        print(f"\n{slug} — {said}", file=sys.stderr)
        self.assertEqual(after, before, said)  # nothing at all is signed
        self.assertEqual(set(out["errors"]), {"chain"}, said)
        self.assertIn(REFUSED, out["errors"]["chain"], said)
        self.assertIn("a row already signed", out["errors"]["chain"], said)
        self.assertEqual(out["terminal"]["resolved"], 0, said)
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]),
                         (card, "coverage"), said)
        self.assertEqual(self._base(tenant, card), "resolved_pending_proof")
        # both verifiers (`_both` asserts they agree), naming the rewrite
        self.assertEqual(res.failed_layer, "coverage", said)
        self.assertIn(f"event seq {rewritten} ", res.detail, said)
        self.assertTrue(cli.startswith(
            f"RED [coverage]: event seq {rewritten} "), said)

    def test_W19_a_card_free_TAIL_rewritten_at_rest_is_never_re_signed(self):
        """B1 (7648's P4a): the page at the tail rewritten in place. At
        434e72f27 the next beat signed a tenant row over the rewritten
        chain, the terminal resolved the card and both verifiers read
        GREEN; the chain organ refuses now, and the card holds RED."""
        self._rewritten(T_W19, "rewrite-tail", pages=1, target=-1)

    def test_W20_a_card_free_event_rewritten_MID_CHAIN_is_never_re_signed(self):
        """B1 (7648's P4b1): pages at two seqs, the earlier rewritten and
        every later row re-derived."""
        self._rewritten(T_W20, "rewrite-mid", pages=2, target=2)

    def test_W21_a_rewrite_then_an_honest_event_is_never_re_signed(self):
        """B1: as W19, then one honest page staged, so the head the beat
        would sign over has moved past every row: the check still
        refuses."""
        self._rewritten(T_W21, "rewrite-then-move", pages=1, target=-1,
                        staged_after=True)

    def test_W24_an_INSERTED_row_past_every_signed_row_never_outruns_them(self):
        """F14 (round 6, B1's outrun route, maker 7649's disclosure): as
        W21, plus ONE row INSERTed after the rewrite, no trigger disabled,
        over the rewritten chain's root. Every row from the first seq is
        read, so the genuine rows behind it still refuse; the stop round 5
        shipped read it first and never reached them."""
        self._rewritten(T_W24, "rewrite-outrun", pages=1, target=-1,
                        staged_after=True, outrun=True)

    def test_W23_an_honest_campus_is_never_refused_and_signs_when_owed(self):
        """F12, B1's cure on the shapes main writes: the first event is
        card A's; A is anchored the way main anchors it, with no tenant
        row (two rows of A's from the first seq, the second over A's
        events around a page); then beats with the signer across several
        head moves, A gaining an event after a page, and the newest tenant
        row's token flipped at rest as W2b flips it. Every beat's errors
        are `{}`, a tenant row is signed on every beat that owes one, and
        none on the idle beat."""
        from packages.spine import worker
        t = T_W23
        _campus(self.conn, t, "honest-shapes")
        a = _card_event(self.conn, t, "n-honest-1")  # the chain's first
        fold_staging(self.conn, tenant_id=t)
        checkpoint_card(self.conn, tenant_id=t, card_id=a, sign=self.sign)
        _card_free_page(self.conn, t)
        CardFreeEventsOnARealCampus._stage(self, t, a, "notice.approved",
                                           "n-honest-2")
        fold_staging(self.conn, tenant_id=t)
        checkpoint_card(self.conn, tenant_id=t, card_id=a, sign=self.sign)
        self.assertEqual(self._tenant_ranges(t), [])  # main's shape

        def flip_newest():
            [newest, *_] = sorted(self._tenant_ranges(t),
                                  key=lambda r: r[2], reverse=True)
            before = self.conn.execute(
                "SELECT current_setting('event_triggers')").fetchone()[0]
            with self.conn.transaction(), self.conn.cursor() as cur:
                # Administrator-only tamper: guard suspension is tx-local.
                cur.execute("SET LOCAL event_triggers = off")
                cur.execute("SELECT tsa1_ref FROM spine.checkpoints WHERE "
                            "tenant_id = %s AND checkpoint_id = %s",
                            (t, newest[0]))
                der = bytearray(base64.b64decode(cur.fetchone()[0]))
                der[-1] ^= 0x01  # the signature's last byte, at rest
                cur.execute("ALTER TABLE spine.checkpoints "
                            "DISABLE TRIGGER checkpoints_insert_only")
                cur.execute("UPDATE spine.checkpoints SET tsa1_ref = %s "
                            "WHERE tenant_id = %s AND checkpoint_id = %s",
                            (base64.b64encode(der).decode("ascii"), t,
                             newest[0]))
                cur.execute("ALTER TABLE spine.checkpoints "
                            "ENABLE ALWAYS TRIGGER checkpoints_insert_only")
            self.assertEqual(self.conn.execute(
                "SELECT current_setting('event_triggers')").fetchone()[0], before)
            assert_guard_census(self.conn)
        steps = (
            ("landed: A's rows from the first seq, no tenant row", None, 1),
            ("a page", lambda: _card_free_page(self.conn, t), 1),
            ("card A again, after the page",
             lambda: CardFreeEventsOnARealCampus._stage(
                 self, t, a, "notice.approved", "n-honest-3"), 1),
            ("a page over a flipped tenant token",
             lambda: (flip_newest(), _card_free_page(self.conn, t)), 1),
            ("idle", None, 0))
        seen, want = [], []
        for label, before, owed in steps:
            if before:
                before()
            rows = len(self._tenant_ranges(t))
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign)
            seen.append((label, out["errors"],
                         out["chain"].get("tenant_anchored"),
                         len(self._tenant_ranges(t)) - rows))
            want.append((label, {}, 1 if owed else None, owed))
        print(f"\nW23 beats — {seen!r}", file=sys.stderr)
        self.assertEqual(seen, want)
        # round 6 (D38): card A's export GREEN in both verifiers, as of the
        # newest tenant row, over the six events the steps folded
        path = os.path.join(self.workdir, "honest-shapes.json")
        write_export(path, export_card(self.conn, tenant_id=t, card_id=a))
        res, cli, said = TenantCheckpointRules._both(self, None, file=path)
        print(f"\nW23 verdicts — {said}", file=sys.stderr)
        self.assertTrue(res.ok, said)
        self.assertIsNone(res.failed_layer, said)
        for text in (res.detail, cli):
            self.assertIn("anchored: tenant chain seq 1..6 at ", text, said)

    def test_W22_a_sealing_beat_signs_two_tenant_rows_and_reports_each(self):
        """F13 (door 7647 B3, the lead's D30): ONE `worker.beat` with the
        signer and the pinned CA, on a fresh campus with a card at the gate
        and a card-free page. The chain organ folds both and signs a tenant
        row over its head h1; the terminal seals the card, and its trailing
        `_seal` folds the seal and signs a second one over h2 > h1, the
        lead's D11 at work (the head moved again inside the beat). The
        beat's chain report counts the first; the terminal's nested sealing
        report counts the second. A second beat with nothing staged signs
        nothing."""
        from packages.spine import worker
        _campus(self.conn, T_W22, "sealing-beat")
        card = _gate_card(self.conn, T_W22)
        _card_free_page(self.conn, T_W22)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_W22, sign=self.sign,
                          trusted_ca_pem=self.ca)
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq, card_id::text, literal FROM spine.events "
                        "WHERE tenant_id = %s ORDER BY seq", (T_W22,))
            chain = cur.fetchall()
        ranges = [(f, t) for _k, f, t in self._tenant_ranges(T_W22)]
        said = f"chain {chain!r}; tenant rows {ranges!r}; beat {out!r}"
        print(f"\nW22 — {said}", file=sys.stderr)
        # h1: the chain organ's head (the card's event, then the page);
        # h2: the terminal's seal, folded by its trailing `_seal`
        self.assertEqual(ranges, [(1, 2), (1, 3)], said)
        self.assertEqual([(s, c, lit) for s, c, lit in chain],
                         [(1, card, "understand.pipeline_completed"),
                          (2, None, "page.sent"),
                          (3, card, "card.proof_finalized")], said)
        self.assertEqual(out["errors"], {}, said)
        self.assertEqual(out["chain"], {"sealed": 2, "quarantined": 0,
                                        "anchored": 1, "anchoring": "on",
                                        "tenant_anchored": 1}, said)
        self.assertEqual(out["terminal"]["sealing"],
                         {"sealed": 1, "quarantined": 0, "anchored": 1,
                          "anchoring": "on", "tenant_anchored": 1}, said)
        self.assertEqual({k: v for k, v in out["terminal"].items()
                          if k != "sealing"}, {"resolved": 1, "returned": 0,
                                           "held": []}, said)
        rows = self._count(T_W22)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=T_W22, sign=self.sign,
                          trusted_ca_pem=self.ca)
        self.assertEqual(out["errors"], {}, out)
        self.assertNotIn("tenant_anchored", out["chain"], out)
        self.assertEqual(self._count(T_W22), rows, "an idle beat signed")
        # round 6 (D38): the gate card's export GREEN in both verifiers, as
        # of the terminal's tenant row over seq 1..3
        path = os.path.join(self.workdir, "sealing-beat.json")
        write_export(path, export_card(self.conn, tenant_id=T_W22,
                                       card_id=card))
        res, cli, said = TenantCheckpointRules._both(self, None, file=path)
        print(f"\nW22 verdicts — {said}", file=sys.stderr)
        self.assertTrue(res.ok, said)
        self.assertIsNone(res.failed_layer, said)
        for text in (res.detail, cli):
            self.assertIn("anchored: tenant chain seq 1..3 at ", text, said)

    def _dropped(self, tenant, slug, delete_leaves):
        """W25 and W26: two card-free pages by the real writer, a bystander
        card, a card at the gate and a page, each folded and signed on its
        own beat with the signer; then the chain's first event deleted at
        rest (`_drop_first_at_rest`) and ONE beat with the signer and the
        pinned CA. No tenant row is signed, the beat names the newest row
        it can no longer match, and the card holds in both verifiers."""
        from packages.spine import worker
        _campus(self.conn, tenant, slug)
        card = None
        for i, step in enumerate(("page", "page", "bystander", "gate",
                                  "page")):
            if step == "page":
                _card_free_page(self.conn, tenant)
            elif step == "bystander":
                _card_event(self.conn, tenant, f"n-{slug}")
            else:
                card = _gate_card(self.conn, tenant)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign)
            self.assertEqual(out["errors"], {},
                             f"setup beat {i + 1} ({step}): {out!r}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "ORDER BY seq", (tenant,))
            old = [s for (s,) in cur.fetchall()]
            cur.execute("SELECT checkpoint_id::text FROM spine.checkpoints "
                        "WHERE tenant_id = %s", (tenant,))
            kept = {k for (k,) in cur.fetchall()}
        _drop_first_at_rest(self.conn, tenant, delete_leaves)
        before = self._count(tenant)
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=tenant, sign=self.sign,
                          trusted_ca_pem=self.ca)
        after = self._count(tenant)
        with self.conn.cursor() as cur:
            cur.execute("SELECT checkpoint_id::text, seq_from, seq_to FROM "
                        "spine.checkpoints WHERE tenant_id = %s "
                        "ORDER BY seq_to, seq_from", (tenant,))
            new = [(f, t) for k, f, t in cur.fetchall() if k not in kept]
        path = os.path.join(self.workdir, f"{slug}.json")
        write_export(path, export_card(self.conn, tenant_id=tenant,
                                       card_id=card))
        res, cli, said = TenantCheckpointRules._both(self, None, file=path)
        layer = "coverage" if delete_leaves else "merkle"
        said = (f"chain {old[0]}..{old[-1]}, seq {old[0]} deleted; rows "
                f"{before} -> {after}, new {new!r}; chain "
                f"{out.get('chain')!r}; errors {out['errors']!r}; terminal "
                f"{out.get('terminal')!r}; {said}")
        print(f"\n{slug} — {said}", file=sys.stderr)
        # W26: the card loop re-signs both cards before the refusal, as
        # the card route does on main; W25: nothing at all is signed
        self.assertEqual(after, before + (2 if delete_leaves else 0), said)
        self.assertEqual(new, [(old[2], old[2]), (old[3], old[3])]
                         if delete_leaves else [], said)
        self.assertEqual(self._tenant_ranges(tenant), [], said)
        self.assertEqual(set(out["errors"]), {"chain"}, said)
        self.assertIn(REFUSED, out["errors"]["chain"], said)
        self.assertIn(f"over seq {old[0]}..{old[-1]}, a row already signed",
                      out["errors"]["chain"], said)
        self.assertNotIn("tenant_anchored", out["chain"], said)
        self.assertEqual(out["terminal"]["resolved"], 0, said)
        [held] = out["terminal"]["held"]
        self.assertEqual((held["card_id"], held["layer"]), (card, layer),
                         said)
        self.assertEqual(self._base(tenant, card), "resolved_pending_proof")
        # both verifiers (`_both` asserts they agree)
        self.assertEqual(res.failed_layer, layer, said)
        self.assertTrue(cli.startswith(f"RED [{layer}]"), said)
        if delete_leaves:
            self.assertIn(f"event seq {old[1]} ", res.detail, said)

    def test_W25_the_chain_s_FIRST_event_deleted_at_rest_earns_no_signature(self):
        """F15 (the events trigger alone): every row from the old first seq
        is still read and refuses, so no tenant row is signed over the
        rewritten chain; the cards' stored leaves no longer match, so the
        card holds at `merkle`."""
        self._dropped(T_W25, "drop-first", delete_leaves=False)

    def test_W26_first_event_and_every_leaf_deleted_earns_no_tenant_row(self):
        """F16 (the events and card_merkle triggers; the checkpoints
        trigger untouched): the card loop re-signs both cards, the tenant
        row is refused, so the card-free events stay uncovered and the
        card holds at `coverage`; a GREEN here needs the checkpoints
        trigger too, the ceiling's first route."""
        self._dropped(T_W26, "drop-first-leaves", delete_leaves=True)

    def test_W28_an_honest_campus_with_re_anchored_cards_is_never_refused(self):
        """F18: G at the gate (the chain's first event), a page, H at the
        gate (a card whose first event is not the chain's first), a
        bystander B, a page, H again (its rows now from a later seq_from
        than the first), a page, G again, B again, a page, each folded and
        signed on its own beat; then a page and a sealing beat with the
        pinned CA, whose chain organ and trailing `_seal` sign two tenant
        rows; then two idle beats. Every beat's errors are `{}`, both cards
        at the gate resolve, and every card's export is GREEN in both
        verifiers."""
        from packages.spine import worker
        t, cards = T_W28, {}
        _campus(self.conn, t, "honest-every-row")
        steps = ("G at the gate, the chain's first event", "a page",
                 "H at the gate", "B, a bystander", "a page", "H again",
                 "a page", "G again", "B again", "a page")
        for i, label in enumerate(steps):
            if label == "a page":
                _card_free_page(self.conn, t)
            elif label.endswith(" again"):
                CardFreeEventsOnARealCampus._stage(
                    self, t, cards[label[0]], "notice.approved",
                    f"n-w28-{i}")
            elif label.startswith("B"):
                cards["B"] = _card_event(self.conn, t, "n-w28-b")
            else:
                cards[label[0]] = _gate_card(self.conn, t)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign)
            self.assertEqual(out["errors"], {}, f"step {i + 1}, {label}: "
                             f"{out!r}")
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq_from, seq_to FROM spine.checkpoints "
                        "WHERE tenant_id = %s AND seq_from = (SELECT "
                        "min(seq) FROM spine.events WHERE tenant_id = %s "
                        "AND card_id = %s) ORDER BY seq_to", (t, t,
                                                             cards["H"]))
            h_rows = cur.fetchall()
        self.assertEqual(len(h_rows), 2, h_rows)  # H's own, re-anchored
        self.assertGreater(h_rows[0][0], 1, h_rows)  # from a later seq
        _card_free_page(self.conn, t)
        ranges = len(self._tenant_ranges(t))
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign,
                          trusted_ca_pem=self.ca)
        said = (f"H's rows {h_rows!r}; sealing beat {out!r}; tenant rows "
                f"{ranges} -> {len(self._tenant_ranges(t))}")
        print(f"\nW28 — {said}", file=sys.stderr)
        self.assertEqual(out["errors"], {}, said)
        self.assertEqual(out["chain"].get("tenant_anchored"), 1, said)
        self.assertEqual(out["terminal"]["sealing"]["sealed"], 2, said)
        self.assertEqual({k: v for k, v in out["terminal"].items()
                          if k != "sealing"}, {"resolved": 2, "returned": 0,
                                           "held": []}, said)
        self.assertEqual(len(self._tenant_ranges(t)) - ranges, 2, said)
        for name in ("G", "H"):
            self.assertEqual(self._base(t, cards[name]), "resolved", name)
        for idle in (1, 2):
            rows = self._count(t)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign,
                              trusted_ca_pem=self.ca)
            self.assertEqual(out["errors"], {}, f"idle {idle}: {out!r}")
            self.assertNotIn("tenant_anchored", out["chain"], out)
            self.assertEqual(self._count(t), rows, f"idle {idle} signed")
        newest = max(to for _k, _f, to in self._tenant_ranges(t))
        for name, card in sorted(cards.items()):
            path = os.path.join(self.workdir, f"honest-every-row-{name}.json")
            write_export(path, export_card(self.conn, tenant_id=t,
                                           card_id=card))
            res, cli, said = TenantCheckpointRules._both(self, None,
                                                         file=path)
            print(f"\nW28 verdicts {name} — {said}", file=sys.stderr)
            self.assertTrue(res.ok, said)
            self.assertIsNone(res.failed_layer, said)
            for text in (res.detail, cli):
                self.assertIn(f"anchored: tenant chain seq 1..{newest} at ",
                              text, said)

    def test_W29_a_row_INSERTED_at_a_still_head_defers_the_refusal(self):
        """F19: a bystander card, a card at the gate and a page, each folded
        and signed on its own beat; the page rewritten at rest; then ONE row
        INSERTed with no trigger disabled, from the first seq to the head,
        over the rewritten chain's tenant root, carrying the token of the
        newest genuine tenant row. Beat A (the signer and the pinned CA,
        nothing staged): the head is under that row, so no row is owed and
        none is signed, `errors` is `{}`, and the card holds at
        `coverage`. Then an honest page and beat B: the head moved, a row
        is owed, and the refusal names the genuine row; none is signed and
        the card still holds."""
        from packages.spine import worker
        from packages.spine.store.anchor import tenant_root
        t, card = T_W29, None
        _campus(self.conn, t, "w29-deferred")
        for step in ("bystander", "gate", "page"):
            if step == "bystander":
                _card_event(self.conn, t, "n-w29")
            elif step == "gate":
                card = _gate_card(self.conn, t)
            else:
                _card_free_page(self.conn, t)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign)
            self.assertEqual(out["errors"], {}, f"setup, {step}: {out!r}")
        [genuine, *_] = sorted(self._tenant_ranges(t), key=lambda r: r[2],
                               reverse=True)
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq FROM spine.events WHERE tenant_id = %s "
                        "ORDER BY seq", (t,))
            head = [s for (s,) in cur.fetchall()][-1]
        _rewrite_at_rest(self.conn, t, head)
        with self.conn.cursor() as cur:
            cur.execute("SELECT seq, row_hash FROM spine.events WHERE "
                        "tenant_id = %s ORDER BY seq", (t,))
            chain = cur.fetchall()
            cur.execute("SELECT tsa1_ref FROM spine.checkpoints WHERE "
                        "tenant_id = %s AND checkpoint_id = %s",
                        (t, genuine[0]))
            [token] = cur.fetchone()
            cur.execute("INSERT INTO spine.checkpoints (tenant_id, seq_from, "
                        "seq_to, root_hash, tsa1_ref) VALUES (%s,%s,%s,%s,%s) "
                        "RETURNING checkpoint_id::text",
                        (t, chain[0][0], chain[-1][0], tenant_root(
                            [bytes(h) for _s, h in chain]), token))
            [inserted] = cur.fetchone()
        seen = []
        for name in ("A", "B"):
            if name == "B":
                _card_free_page(self.conn, t)
            before = self._count(t)
            out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign,
                              trusted_ca_pem=self.ca)
            seen.append((name, before, self._count(t), out["errors"],
                         out.get("terminal")))
        said = (f"genuine {genuine!r}; inserted {inserted}; head {head}; "
                f"beats {seen!r}")
        print(f"\nW29 — {said}", file=sys.stderr)
        (_a, a_before, a_after, a_errors, a_term), \
            (_b, b_before, b_after, b_errors, b_term) = seen
        # beat A: nothing owed, so nothing checked and nothing signed
        self.assertEqual(a_errors, {}, said)
        self.assertEqual(a_after, a_before, said)
        self.assertEqual(a_term["resolved"], 0, said)
        self.assertEqual([(h["card_id"], h["layer"]) for h in a_term["held"]],
                         [(card, "coverage")], said)
        # beat B: the head moved, so a row is owed and the check refuses
        self.assertEqual(set(b_errors), {"chain"}, said)
        self.assertIn(REFUSED, b_errors["chain"], said)
        self.assertIn(f"checkpoint {genuine[0]} over seq {genuine[1]}.."
                      f"{genuine[2]}, a row already signed",
                      b_errors["chain"], said)
        self.assertNotIn(inserted, b_errors["chain"], said)
        self.assertEqual(b_after, b_before, said)
        self.assertEqual(b_term["resolved"], 0, said)
        self.assertEqual([(h["card_id"], h["layer"]) for h in b_term["held"]],
                         [(card, "coverage")], said)
        self.assertEqual(self._base(t, card), "resolved_pending_proof")

    def test_W30_the_idle_beat_after_an_authority_refusal_signs_its_row(self):
        """F20: a bystander card folded and signed, so the head is under a
        tenant row; then an honest page and ONE beat whose injected signer
        raises (no card is owed on it, so the only signing is the tenant
        row's): the fold keeps the page, the chain organ's `errors` line is
        the signer's, and no row is signed. Then ONE beat with nothing
        staged and the good signer: the head is under no tenant row, so one
        is owed, and exactly one tenant row is signed, from the first seq to
        the head, with `errors` `{}`."""
        from packages.spine import worker
        t, words = T_W30, "the authority refused this beat (a test signer)"

        def refusing(_query):
            raise ValueError(words)

        def rows():
            with self.conn.cursor() as cur:
                cur.execute("SELECT checkpoint_id::text, seq_from, seq_to "
                            "FROM spine.checkpoints WHERE tenant_id = %s",
                            (t,))
                return set(cur.fetchall())
        _campus(self.conn, t, "w30-refused-then-idle")
        _card_event(self.conn, t, "n-w30")
        out = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign)
        self.assertEqual(out["errors"], {}, out)
        landed = [(f, to) for _k, f, to in self._tenant_ranges(t)]
        _card_free_page(self.conn, t)
        before = rows()
        refused = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=refusing)
        after_refusal = rows()
        idle = worker.beat(self.conn, fold_conn=self.conn, tenant_id=t, sign=self.sign)
        new = sorted((f, to) for _k, f, to in rows() - after_refusal)
        with self.conn.cursor() as cur:
            cur.execute("SELECT min(seq), max(seq) FROM spine.events WHERE "
                        "tenant_id = %s", (t,))
            first, head = cur.fetchone()
        said = (f"landed {landed!r}; refused beat {refused!r}; rows "
                f"{len(before)} -> {len(after_refusal)}; idle beat {idle!r}; "
                f"new {new!r}; chain {first}..{head}")
        print(f"\nW30 — {said}", file=sys.stderr)
        self.assertEqual(landed, [(first, first)], said)
        # the refused beat: the page folded, nothing signed, the line said
        self.assertEqual(refused["errors"], {"chain": f"ValueError: {words}"},
                         said)
        self.assertEqual(refused["chain"]["sealed"], 1, said)
        self.assertNotIn("tenant_anchored", refused["chain"], said)
        self.assertEqual(after_refusal, before, said)
        # the idle beat: nothing staged, and the owed row is signed
        self.assertEqual(idle["errors"], {}, said)
        self.assertEqual(idle["chain"]["sealed"], 0, said)
        self.assertEqual(idle["chain"].get("tenant_anchored"), 1, said)
        self.assertEqual(new, [(first, head)], said)
        self.assertIn((first, head), [(f, to) for _k, f, to
                                      in self._tenant_ranges(t)], said)

if __name__ == "__main__":
    unittest.main()
