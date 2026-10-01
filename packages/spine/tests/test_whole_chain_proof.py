"""TH-1 · a proof over the whole campus chain, so a record with no card is
covered — the witnesses, written before the build (the founder's rulings of
2026-09-30 on the whole-campus proof and on the held verifier fix's order;
the hand's plan TH-1, its §5, and its door's advisories as the hand
adjudicated them).

A campus record that carries no card — a named human's ratification or
revocation of the emergency handoff, a page — rides today under no verified
checkpoint, so the published verifier refuses the campus's export at
COVERAGE (`proof/export.py`'s header names the residual "NOT DONE"), and the
terminal, which verifies that export before every proof seal, holds every
card of such a campus. The build adds a stamp over the chain's head (the
export's `chain_checkpoints[]`) and teaches both verifiers to read it. What
these witnesses verify is our own export format, on fictional campuses,
against local test authorities made here:

  W-1   a campus with card-free records exports a bundle the published CLI
        calls GREEN, the library agrees, and the head stamp verifies by
        hashlib and openssl alone (the digest vector);
  W-2   a card on such a campus reaches `resolved` at the terminal;
  W-3   a bundle without chain rows reads exactly as today;
  W-4…W-11  what a chain row never covers: an omitted, substituted or
        appended event; a relabeled row; crossed tokens; an authority the
        reader did not pin; a gapped or duplicated sequence; a malformed row;
  W-12  an all-card-free bundle that is covered is GREEN in true words;
  W-13  a campus with no card-free record gains no stamp and no byte (green
        before the build and after — a conservation witness);
  W-14…W-16  the producer: a covered campus is not stamped again; a lost
        stamp is named and made again; a record sealed while the head is
        being signed stays uncovered until the next stamp.

RED FIRST. At this module's base (`main` carrying the held verifier fix)
each witness but W-13 FAILS at an assertion, never an error: W-1 at the
CLI's exit status (RED [coverage] at seq 1), W-2 at the terminal's hold,
W-3…W-12 at `_rows` (the route exports three keys), W-14…W-16 at a beat
report that names no stamp. W-13 passes there and must still pass.

THE DIGEST, re-derived here with hashlib and never with a producer's
encoder: sha256(b"Libration:chain-head:v1\\x00" ‖ the campus id as 16
bytes ‖ seq_to as 8 big-endian bytes ‖ head_hash). Its preimage is 80
bytes and begins with the tag; a card checkpoint's is 48 and begins with a
Merkle root. Negatives are built from the lawful bundle's own file by one
named edit each, and every hash they need is re-derived here the same way.

THE BOUND FILES, relative to this base only: the base carries the held
fix, whose own landing re-binds the two digests it moves; from there the
build moves one bound digest of the fourteen in `tools/stranger_sources.json`
— the published CLI's — and `test_third_party_verifier.py` stays
byte-identical.

One class, one database. No waits, no clock override, no trigger
disablement, no network; the one bound here is a lock timeout on W-16's
second connection, so a head read that held a lock across the signing
FAILS in ten seconds instead of hanging.
"""
import base64
import copy
import hashlib
import importlib
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import uuid
from types import SimpleNamespace

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine import worker  # noqa: E402
from packages.spine.proof.export import read_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    local_tsa_signer, make_query)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
# Modules, never their TestCase classes: a class bound here would be
# collected again as this module's own.
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_terminal_organ as terminal  # noqa: E402
from packages.spine.tests.local_tsa import _generate_local_tsa  # noqa: E402
from packages.spine.tests.test_third_party_verifier import (  # noqa: E402
    VERIFIER)

TENANT = db_util.TENANT
#: the plan's digest tag, v1 — 24 bytes, the NUL included
TAG = b"Libration:chain-head:v1\x00"
#: the verdict's time, as both verifiers print a genTime
WHEN = r"\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ"
REPORT = {"reporter_ref": "wren@example.edu",
          "content_text": "The exit sign by the fictional east stair is dark"}
COVERAGE = "RED [coverage]: event seq {} rides under no verified checkpoint"


def _b64(raw):
    return base64.b64encode(raw).decode("ascii")


def _raw(text):
    return base64.b64decode(text, validate=True)


def _chain_digest(tenant, seq_to, head):
    """The 32 bytes a chain stamp signs, by hashlib alone (plan §1)."""
    return hashlib.sha256(TAG + bytes.fromhex(tenant.replace("-", ""))
                          + seq_to.to_bytes(8, "big") + head).digest()


def _relink(events, start):
    """Re-derive `events[start:]` of an edited chain: each one's canonical
    bytes from its own columns (the test's own canonical oracle), linked to
    the event before it, genesis-rooted."""
    prev = _raw(events[start - 1]["row_hash"]) if start else b""
    for e in events[start:]:
        canonical = gh.handoff_bytes({
            "tenant_id": e["tenant_id"], "seq": e["seq"],
            "card_id": e["card_id"], "literal": e["literal"],
            "actor": {"type": e["actor_type"], "ref": e["actor_ref"]},
            "payload": e["payload"]})
        row_hash = hashlib.sha256(prev + canonical).digest()
        e.update(canonical_bytes=_b64(canonical),
                 prev_hash=_b64(prev) if prev else None,
                 row_hash=_b64(row_hash))
        prev = row_hash


class WholeChainProof(unittest.TestCase):
    """TH-1's sixteen witnesses (plan §5), one class, one database."""

    _second_tenant = gh.GovernedHandoffCutBRemaining._second_tenant
    _card = staticmethod(terminal.TheTerminalHolds._card)
    _base = staticmethod(terminal.TheTerminalHolds._base)

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls.tmp = tempfile.mkdtemp(prefix="fictional-whole-chain-")
        cls.addClassCleanup(shutil.rmtree, cls.tmp, ignore_errors=True)
        # the authority the reader pins: the worker's own seam, which checks
        # every reply against the pin before anything can store it
        pinned = os.path.join(cls.tmp, "pinned")
        os.mkdir(pinned)
        _generate_local_tsa(pinned)
        sign, _ = worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": pinned})
        cls.sign = staticmethod(sign)  # a function, never bound to `self`
        cls.ca = os.path.join(pinned, "ca.crt")
        # a second fictional authority the reader did not pin, named apart
        # (a same-named CA masks every other place openssl would look)
        foreign = os.path.join(cls.tmp, "foreign")
        os.mkdir(foreign)
        _generate_local_tsa(foreign, name="Foreign Chain TSA")
        cls.foreign_sign = staticmethod(local_tsa_signer(foreign))
        cls.foreign_ca = os.path.join(foreign, "ca.crt")
        cls.F = None

    def setUp(self):
        gh.handoff_fixture(self)

    # ── helpers ─────────────────────────────────────────────────────────
    def _file(self, obj):
        path = os.path.join(self.tmp, f"{uuid.uuid4()}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump(obj, f, sort_keys=True, indent=2)
            f.write("\n")
        return path

    def _head(self, tenant):
        """The campus's true head, as a reader pins it out of band."""
        seq, row_hash = self.conn.execute(
            "SELECT head_seq, head_hash FROM spine.chain_state "
            "WHERE tenant_id = %s", (tenant,)).fetchone()
        return seq, bytes(row_hash)

    def _export(self, card):
        """The route's export for `card`, downloaded by a signed-in
        operator of its campus: the served bytes, as a file."""
        gh.handoff_login(self)
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        path = os.path.join(self.tmp, f"{uuid.uuid4()}.json")
        with open(path, "wb") as f:
            f.write(served.content)
        return path, json.loads(served.content)

    def _beat(self, sign, **kwargs):
        return gh.cutc_beat(self, None, "fictional-whole-chain", sign=sign,
                            **kwargs)

    def _lawful(self):
        """F, the lawful fixture (plan §5), built once per class on the seed
        campus by whichever witness asks first: a named human ratifies the
        handoff (seq 1, no card); a beat; a member reports (card A); the
        human revokes (no card, staged after the report); a beat; the
        route's export, as a file. It makes no witness's assertion."""
        cls = type(self)
        if cls.F is None:
            ratified = gh.cutc_ratify(self)
            first = self._beat(self.sign)
            reported = self.client.post("/api/reports", json=REPORT)
            self.assertEqual(reported.status_code, 200, reported.text)
            card = reported.json()["card_id"]
            gh.cutc_revoke(self, ratified["artifact_id"])
            second = self._beat(self.sign)
            path, obj = self._export(card)
            cls.F = SimpleNamespace(path=path, obj=obj, card=card,
                                    beats=(first, second),
                                    head=self._head(TENANT))
        return cls.F

    def _rows(self, obj):
        """The bundle's chain rows by the head each names — once the export
        carries the fourth key. At the base the route exports three, and
        this is where W-3…W-12 are first red."""
        self.assertEqual(sorted(obj), ["card_merkle", "chain_checkpoints",
                                       "checkpoints", "events"])
        return {row["seq_to"]: row for row in obj["chain_checkpoints"]}

    def _both(self, path, cas, head=None):
        """The published CLI in its own process and the library on one
        file, which must agree — exit 0 ↔ `ok`, 1 ↔ the CLI's bracketed
        layer, 2 ↔ `unusable`, and every line after the first equal.
        Returns (exit status, the CLI's lines, the library's result). The
        library pins every CA given, concatenated into one PEM."""
        args = [sys.executable, VERIFIER, path]
        for ca in cas:
            args += ["--ca", ca]
        if head:
            args += ["--head", f"{head[0]}:{head[1].hex()}"]
        run = subprocess.run(args, capture_output=True, text=True,
                             timeout=120)
        lines = run.stdout.splitlines() or [""]
        pem = b"".join(pathlib.Path(ca).read_bytes() for ca in cas)
        try:
            lib = verify_export(read_export(path), trusted_ca_pem=pem,
                                expected_head=head and {
                                    "seq": head[0], "row_hash": head[1]})
        except Exception as exc:  # noqa: BLE001 — a raise is a named failure
            self.fail(f"the library raised {type(exc).__name__}: {exc} "
                      f"where the CLI said {run.stdout!r}")
        layer = re.match(r"RED \[(\w+)\]: ", lines[0])
        expected = {0: (True, None), 1: (False, layer and layer[1]),
                    2: (False, "unusable")}.get(run.returncode)
        self.assertEqual((lib.ok, lib.failed_layer), expected,
                         f"the CLI (exit {run.returncode}) and the library "
                         f"disagree:\n{run.stdout}{run.stderr}\n{lib.detail}")
        self.assertEqual(lib.detail.split("\n")[1:], lines[1:])
        return run.returncode, lines, lib

    def _chain_line(self, lines, seq_to, row, tenant=TENANT):
        """The verdict's one `anchored: chain` line names `row`, its head
        and its campus (plan §3)."""
        chain = [ln for ln in lines if ln.startswith("anchored: chain ")]
        self.assertEqual(len(chain), 1, lines)
        self.assertRegex(chain[0], rf"^anchored: chain seq 1\.\.{seq_to} of "
                         rf"campus {tenant} at {WHEN} \(chain checkpoint "
                         rf"{row['checkpoint_id']}\)$")

    def _with_row(self, F, row):
        """A copy of F's bundle to edit, and in it the copy of `row`."""
        n = copy.deepcopy(F.obj)
        return n, n["chain_checkpoints"][F.obj["chain_checkpoints"].index(row)]

    def _counted(self):
        """The pinned seam, counting the authority's replies."""
        replies = []

        def sign(query):
            replies.append(query)
            return self.sign(query)
        return sign, replies

    # ── W-1 · end to end: the decisive red ──────────────────────────────
    def test_W01_a_card_free_record_is_COVERED_and_the_published_verifier_says_GREEN(self):
        """Failure mode: a campus whose record has no card exports a proof
        the published verifier refuses. Red first at the CLI's exit status:
        `1 != 0 : RED [coverage]: event seq 1 rides under no verified
        checkpoint`."""
        F = self._lawful()
        code, lines, _ = self._both(F.path, [self.ca], F.head)
        self.assertEqual(code, 0, lines[0])
        self.assertEqual(lines[0], "GREEN: 1 anchored card(s); all 3 events "
                         "covered and verified against your CA bundle(s) "
                         "(head pinned and reached)")
        K = self._rows(F.obj)
        self.assertEqual(sorted(K), [1, 3])
        self.assertEqual(len(F.obj["checkpoints"]), 1)
        self.assertEqual(len(lines), 3, lines)
        self.assertRegex(lines[1], rf"^anchored: card {F.card} at {WHEN} "
                         rf"\(checkpoint {F.obj['checkpoints'][0]['checkpoint_id']}\)$")
        self._chain_line(lines, 3, K[3])
        # the reports: one stamp per beat that sealed a card-free record
        self.assertEqual([b.get("chain", {}).get("chain_head")
                          for b in F.beats], [1, 3])
        self.assertEqual([b["errors"] for b in F.beats], [{}, {}])
        # the digest vector, by hashlib and openssl alone
        events = F.obj["events"]
        for seq_to, row in K.items():
            self.assertEqual((row["version"], row["tenant_id"]), (1, TENANT))
            self.assertEqual(_raw(row["head_hash"]),
                             _raw(events[seq_to - 1]["row_hash"]))
        head = _raw(events[2]["row_hash"])
        preimage = (TAG + bytes.fromhex(TENANT.replace("-", ""))
                    + (3).to_bytes(8, "big") + head)
        self.assertEqual((len(TAG), len(preimage)), (24, 80))
        token = os.path.join(self.tmp, "k3.tsr")
        with open(token, "wb") as f:
            f.write(_raw(K[3]["tsa1_ref"]))
        checked = subprocess.run(
            ["openssl", "ts", "-verify", "-digest",
             hashlib.sha256(preimage).hexdigest(), "-in", token,
             "-CAfile", self.ca], capture_output=True, text=True, timeout=30)
        self.assertEqual(checked.returncode, 0, checked.stderr)
        self.assertIn("Verification: OK", checked.stdout + checked.stderr)

    # ── W-2 · end to end: the terminal ─────────────────────────────────
    def test_W02_a_card_on_a_campus_with_a_card_free_record_REACHES_resolved(self):
        """Failure mode: no card on such a campus ever finishes — the
        terminal verifies the whole campus's export before every proof
        seal. Red first at the terminal's report, which holds the card at
        `'layer': 'coverage'`."""
        other = self._second_tenant()
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            card = self._card(self.conn, other)
            one = self._beat(self.sign)
            two = self._beat(self.sign, trusted_ca_pem=pathlib.Path(
                self.ca).read_bytes())
            self.assertEqual(one["errors"], {})
            self.assertEqual(two["terminal"],
                             {"resolved": 1, "returned": 0, "held": []})
            self.assertEqual(self._base(self.conn, other, card), "resolved")
            self.assertEqual(one.get("chain", {}).get("chain_head"), 2)
            path, _ = self._export(card)
            code, lines, _ = self._both(path, [self.ca], self._head(other))
        self.assertEqual(code, 0, lines)
        self.assertRegex(lines[0], r"^GREEN: 1 anchored card\(s\); all \d+ "
                         r"events covered and verified against your CA "
                         r"bundle\(s\) \(head pinned and reached\)$")

    # ── W-3 · the converse: no chain rows, today's verdict ─────────────
    def test_W03_without_chain_rows_the_verdict_is_exactly_TODAYS(self):
        """Failure mode: without a chain row the verdict drifts from
        today's. F without the key → today's coverage refusal at seq 1, in
        both verifiers' own words. Red first at `_rows`."""
        F = self._lawful()
        self._rows(F.obj)
        n = copy.deepcopy(F.obj)
        del n["chain_checkpoints"]
        code, lines, lib = self._both(self._file(n), [self.ca], F.head)
        self.assertEqual((code, lines[0]), (1, COVERAGE.format(1)))
        self.assertEqual(lib.detail.split("\n")[0],
                         "event seq 1 (card None) is covered by no verified "
                         "checkpoint — it cannot ride inside a green proof")

    # ── W-4 · an omitted event ─────────────────────────────────────────
    def test_W04_an_OMITTED_event_is_never_covered(self):
        """Failure mode: a bundle that omits a middle or final event is
        covered. The middle leg has two guards (the chain row's `[chain]`
        and COVERAGE at seq 3); the final leg's pinned head is the
        truncation guard's. Red first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        unverified = f"unverified: chain checkpoint {K[3]['checkpoint_id']} [chain]"
        with self.subTest("the middle event omitted, the chain re-derived"):
            n = copy.deepcopy(F.obj)
            n["events"] = [n["events"][0], n["events"][2]]
            _relink(n["events"], 1)
            code, lines, _ = self._both(self._file(n), [self.ca])
            self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
            self.assertIn(unverified, lines)
        with self.subTest("the final event omitted"):
            n = copy.deepcopy(F.obj)
            n["events"] = n["events"][:2]
            path = self._file(n)
            code, lines, _ = self._both(path, [self.ca])
            self.assertEqual((code, lines[0]), (0, (
                "GREEN: 1 anchored card(s); all 2 events covered and verified "
                "against your CA bundle(s) (HEAD NOT PINNED — a deleted "
                "trailing card is undetectable; pass --head SEQ:ROWHASH_HEX "
                "to close it)")))
            self.assertIn(unverified, lines)
            code, lines, _ = self._both(path, [self.ca], F.head)
            self.assertEqual((code, lines[0]), (1, (
                "RED [truncation]: the chain head is seq 2, short of the "
                "pinned head seq 3 — the events after seq 2 are missing (a "
                "dropped tail)")))

    # ── W-5 · a substituted event ──────────────────────────────────────
    def test_W05_a_SUBSTITUTED_event_is_never_covered(self):
        """Failure mode: a payload or an actor substituted on seq 3, the
        chain re-derived, is covered. The row's head no longer is the
        chain's head: `[chain]`, and COVERAGE refuses seq 3. Red first at
        `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        for label, field, value in (
                ("payload", "payload", {**F.obj["events"][2]["payload"],
                                        "reason": "Fictional words, substituted."}),
                ("actor", "actor_ref", "fictional-other-human")):
            with self.subTest(label):
                n = copy.deepcopy(F.obj)
                n["events"][2][field] = value
                _relink(n["events"], 2)
                code, lines, _ = self._both(self._file(n), [self.ca])
                self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
                self.assertIn(f"unverified: chain checkpoint "
                              f"{K[3]['checkpoint_id']} [chain]", lines)

    # ── W-6 · a relabeled row ──────────────────────────────────────────
    def test_W06_a_RELABELED_chain_row_covers_nothing(self):
        """Failure mode: a row whose campus, range or head is changed is
        used. The campus → `[chain]`; the range (seq_to 2 over seq 2's
        row_hash) → `[timestamp]`; the head alone → `[chain]`. Each leaves
        seq 3 uncovered. Red first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        rh2 = F.obj["events"][1]["row_hash"]
        for label, changes, layer in (
                ("campus", {"tenant_id": "00000000-0000-4000-8000-00000000c0f1"},
                 "chain"),
                ("range", {"seq_to": 2, "head_hash": rh2}, "timestamp"),
                ("head", {"head_hash": rh2}, "chain")):
            with self.subTest(label):
                n, row = self._with_row(F, K[3])
                row.update(changes)
                code, lines, _ = self._both(self._file(n), [self.ca])
                self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
                self.assertIn(f"unverified: chain checkpoint "
                              f"{K[3]['checkpoint_id']} [{layer}]", lines)

    # ── W-7 · crossed tokens ───────────────────────────────────────────
    def test_W07_CROSSED_tokens_cover_nothing_and_no_chain_row_answers_for_a_card(self):
        """Failure mode: a card's token serves as the campus's, or the
        reverse. K3 carrying card A's token → `[timestamp]`, seq 3
        uncovered; card A carrying K3's token → RED [timestamp] for card A,
        although both chain rows are valid. Red first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        with self.subTest("the card's token on the chain row"):
            n, row = self._with_row(F, K[3])
            row["tsa1_ref"] = F.obj["checkpoints"][0]["tsa1_ref"]
            code, lines, _ = self._both(self._file(n), [self.ca])
            self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
            self.assertIn(f"unverified: chain checkpoint "
                          f"{K[3]['checkpoint_id']} [timestamp]", lines)
        with self.subTest("the chain row's token on the card"):
            n = copy.deepcopy(F.obj)
            n["checkpoints"][0]["tsa1_ref"] = K[3]["tsa1_ref"]
            code, lines, _ = self._both(self._file(n), [self.ca], F.head)
            self.assertEqual((code, lines[0]), (1, (
                f"RED [timestamp]: card {F.card} — the RFC-3161 token does "
                "not verify over the root+range digest against your CA "
                "bundle(s), by either path")))

    # ── W-8 · an authority the reader did not pin ──────────────────────
    def test_W08_an_UNPINNED_authority_covers_nothing(self):
        """Failure mode: an authority the reader did not pin covers the
        chain. K3 signed again, over the digest derived here, by the second
        authority: pinned CA only → `[timestamp]`, seq 3 uncovered; both
        CAs, in either order → GREEN. The library pins both as one PEM. Red
        first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        n, row = self._with_row(F, K[3])
        row["tsa1_ref"] = _b64(self.foreign_sign(make_query(_chain_digest(
            TENANT, 3, _raw(F.obj["events"][2]["row_hash"])))))
        path = self._file(n)
        code, lines, _ = self._both(path, [self.ca], F.head)
        self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
        self.assertIn(f"unverified: chain checkpoint {K[3]['checkpoint_id']} "
                      "[timestamp]", lines)
        for cas in ([self.ca, self.foreign_ca], [self.foreign_ca, self.ca]):
            with self.subTest(order=[os.path.basename(os.path.dirname(c))
                                     for c in cas]):
                code, lines, _ = self._both(path, cas, F.head)
                self.assertEqual(code, 0, lines)
                self._chain_line(lines, 3, K[3])
                self.assertEqual([ln for ln in lines
                                  if ln.startswith("unverified:")], [])

    # ── W-9 · an event appended past the signed head ───────────────────
    def test_W09_an_event_PAST_the_signed_head_is_never_covered(self):
        """Failure mode: an event appended past the signed head is covered.
        A card-free event at seq 4, linked → COVERAGE refuses seq 4; with
        the true head pinned → RED [truncation]. Red first at `_rows`."""
        F = self._lawful()
        self._rows(F.obj)
        n = copy.deepcopy(F.obj)
        n["events"].append({
            **copy.deepcopy(n["events"][2]), "seq": 4,
            "event_id": str(uuid.uuid4()), "literal": "page.sent",
            "actor_type": "system_job", "actor_ref": "paging.sweep",
            "payload": {"scope": "system", "subject_kind": "fold_quarantine"}})
        _relink(n["events"], 3)
        path = self._file(n)
        code, lines, _ = self._both(path, [self.ca])
        self.assertEqual((code, lines[0]), (1, COVERAGE.format(4)))
        code, lines, _ = self._both(path, [self.ca], F.head)
        self.assertEqual((code, lines[0]), (1, (
            "RED [truncation]: the chain head is seq 4, past the pinned head "
            "seq 3 — the bundle runs beyond the pinned head")))

    # ── W-10 · a gapped or duplicated sequence ─────────────────────────
    def test_W10_a_GAPPED_or_DUPLICATED_sequence_is_never_covered(self):
        """Failure mode: a gapped or duplicated sequence is covered. Each
        leg re-derives the chain and stamps its new head with the PINNED
        authority (a producer's error, modelled): the gap [1, 3′] under
        seq_to 3 → `[chain]` (two guards: the length and the seq list); a
        card-free duplicate [1, 2, 2′, 3′] under seq_to 4 → `[chain]` (the
        seq list); and a readable row naming seq_to 2**63 − 1 → `[chain]`,
        answered without building a list that long (the length check).
        Red first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)

        def stamped(obj, seq_to):
            head = _raw(obj["events"][-1]["row_hash"])
            row = {"checkpoint_id": str(uuid.uuid4()), "version": 1,
                   "tenant_id": TENANT, "seq_to": seq_to,
                   "head_hash": _b64(head), "tsa1_ref": _b64(self.sign(
                       make_query(_chain_digest(TENANT, seq_to, head))))}
            obj["chain_checkpoints"] = [K[1], row]
            return row["checkpoint_id"]

        with self.subTest("a gap: [1, 3′] under seq_to 3"):
            n = copy.deepcopy(F.obj)
            n["events"] = [n["events"][0], n["events"][2]]
            _relink(n["events"], 1)
            name = stamped(n, 3)
            code, lines, _ = self._both(self._file(n), [self.ca])
            self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
            self.assertIn(f"unverified: chain checkpoint {name} [chain]", lines)
        with self.subTest("a card-free duplicate: [1, 2, 2′, 3′] under seq_to 4"):
            n = copy.deepcopy(F.obj)
            twin = {**copy.deepcopy(n["events"][0]), "seq": 2,
                    "event_id": str(uuid.uuid4())}
            n["events"].insert(2, twin)
            _relink(n["events"], 2)
            name = stamped(n, 4)
            code, lines, _ = self._both(self._file(n), [self.ca])
            self.assertEqual((code, lines[0]), (1, COVERAGE.format(2)))
            self.assertIn(f"unverified: chain checkpoint {name} [chain]", lines)
        with self.subTest("a readable row naming seq_to 2**63 - 1"):
            n = copy.deepcopy(F.obj)
            huge = {**copy.deepcopy(K[3]), "checkpoint_id": str(uuid.uuid4()),
                    "seq_to": 2**63 - 1}
            n["chain_checkpoints"].append(huge)
            code, lines, _ = self._both(self._file(n), [self.ca], F.head)
            self.assertEqual(code, 0, lines)
            self.assertIn(f"unverified: chain checkpoint "
                          f"{huge['checkpoint_id']} [chain]", lines)

    # ── W-11 · a malformed row ─────────────────────────────────────────
    def test_W11_a_MALFORMED_chain_row_is_NAMED_and_covers_nothing(self):
        """Failure mode: a malformed row crashes a verifier or is used.
        Every defect class, in both verifiers, draws its named `malformed:`
        line and leaves seq 3 uncovered; a `chain_checkpoints` that is not
        an array is UNUSABLE, exit 2. Red first at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        name = K[3]["checkpoint_id"]
        index = F.obj["chain_checkpoints"].index(K[3])
        named = f"malformed: chain checkpoint row #{index} (checkpoint {name}) "
        unnamed = f"malformed: chain checkpoint row #{index} "
        drop = object()
        for changes, line in (
                (None, unnamed + "[row] not a JSON object"),
                ({"version": drop}, named + "[version] missing"),
                ({"version": None}, named + "[version] null"),
                ({"version": 2}, named + "[version] not 1"),
                ({"version": True}, named + "[version] not 1"),
                ({"tenant_id": drop}, named + "[tenant_id] missing"),
                ({"tenant_id": None}, named + "[tenant_id] null"),
                ({"tenant_id": "fictional-campus"}, named + "[tenant_id] not a UUID"),
                ({"seq_to": drop}, named + "[seq_to] missing"),
                ({"seq_to": None}, named + "[seq_to] null"),
                ({"seq_to": "3"}, named + "[seq_to] not an integer"),
                ({"seq_to": 3.0}, named + "[seq_to] not an integer"),
                ({"seq_to": True}, named + "[seq_to] not an integer"),
                ({"seq_to": 0}, named + "[seq_to] out of range"),
                ({"seq_to": 2**63}, named + "[seq_to] out of range"),
                ({"head_hash": drop}, named + "[head_hash] missing"),
                ({"head_hash": None}, named + "[head_hash] null"),
                ({"head_hash": "fictional!"}, named + "[head_hash] not base64"),
                ({"head_hash": _b64(bytes(31))}, named + "[head_hash] not 32 bytes"),
                ({"tsa1_ref": drop}, named + "[tsa1_ref] missing"),
                ({"tsa1_ref": None}, named + "[tsa1_ref] null"),
                ({"tsa1_ref": "fictional!"}, named + "[tsa1_ref] not base64"),
                ({"checkpoint_id": "fictional\nrow"},
                 unnamed + "[checkpoint_id] not printable")):
            with self.subTest(line):
                n, row = self._with_row(F, K[3])
                if changes is None:
                    n["chain_checkpoints"][index] = "a fictional row"
                else:
                    for field, value in changes.items():
                        if value is drop:
                            del row[field]
                        else:
                            row[field] = value
                code, lines, _ = self._both(self._file(n), [self.ca])
                self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
                self.assertIn(line, lines)
        for value in ({"fictional": "not a list"}, None, 7):
            with self.subTest(chain_checkpoints=value):
                n = copy.deepcopy(F.obj)
                n["chain_checkpoints"] = value
                code, lines, _ = self._both(self._file(n), [self.ca])
                self.assertEqual((code, lines), (2, [
                    "UNUSABLE: the bundle cannot be read (chain_checkpoints "
                    "is not an array)"]))

    # ── W-12 · an all-card-free bundle ─────────────────────────────────
    def test_W12_an_ALL_CARD_FREE_bundle_that_is_covered_is_GREEN_in_true_words(self):
        """Failure mode: an all-card-free bundle that is covered is refused
        with false words ("no checkpoint verified" while one did). F cut to
        seq 1 with K1 only, its head pinned → GREEN with 0 cards. Red first
        at `_rows`."""
        F = self._lawful()
        K = self._rows(F.obj)
        n = copy.deepcopy(F.obj)
        n["events"] = n["events"][:1]
        n["chain_checkpoints"] = [K[1]]
        code, lines, _ = self._both(
            self._file(n), [self.ca], (1, _raw(n["events"][0]["row_hash"])))
        self.assertEqual((code, lines[0]), (0, (
            "GREEN: 0 anchored card(s); all 1 events covered and verified "
            "against your CA bundle(s) (head pinned and reached)")))
        self._chain_line(lines, 1, K[1])

    # ── W-13 · conservation: no card-free record, no stamp, no byte ────
    def test_W13_a_campus_with_NO_card_free_record_gains_no_stamp_and_no_byte(self):
        """Failure mode: a campus with no card-free record gains stamps or
        bytes. A report and two beats: the chain organ's report is exactly
        today's, the authority signs once (the card) and then not at all,
        the export carries exactly today's three keys, and the published
        CLI says GREEN. Green before the build and after — this witness has
        no red first, by nature."""
        other = self._second_tenant()
        counted, replies = self._counted()
        with gh.cutc_on(self, other):
            reported = self.client.post("/api/reports", json=REPORT)
            self.assertEqual(reported.status_code, 200, reported.text)
            card = reported.json()["card_id"]
            beats, signed = [], []
            for _ in range(2):
                before = len(replies)
                beats.append(self._beat(counted))
                signed.append(len(replies) - before)
            self.assertEqual([b["errors"] for b in beats], [{}, {}])
            self.assertEqual([b["chain"] for b in beats], [
                {"sealed": 1, "quarantined": 0, "anchored": 1, "anchoring": "on"},
                {"sealed": 0, "quarantined": 0, "anchored": 0, "anchoring": "on"}])
            self.assertEqual(signed, [1, 0])
            path, obj = self._export(card)
            self.assertEqual(sorted(obj), ["card_merkle", "checkpoints", "events"])
            code, lines, _ = self._both(path, [self.ca], self._head(other))
        self.assertEqual((code, lines[0]), (0, (
            "GREEN: 1 anchored card(s); all 1 events covered and verified "
            "against your CA bundle(s) (head pinned and reached)")))

    # ── W-14 · no re-stamp ─────────────────────────────────────────────
    def test_W14_a_covered_campus_is_NOT_STAMPED_again(self):
        """Failure mode: a covered campus is stamped again. A campus with no
        card: ratify, beat → one stamp at head 1; beat → none; revoke, beat
        → one stamp at head 2. Red first at the first beat's report:
        `None != 1`."""
        other = self._second_tenant()
        counted, replies = self._counted()
        with gh.cutc_on(self, other):
            ratified = gh.cutc_ratify(self)
            one = self._beat(counted)
            self.assertEqual(one.get("chain", {}).get("chain_head"), 1)
            signed = [len(replies)]
            two = self._beat(counted)
            signed.append(len(replies) - sum(signed))
            gh.cutc_revoke(self, ratified["artifact_id"])
            three = self._beat(counted)
            signed.append(len(replies) - sum(signed))
        self.assertEqual([b["errors"] for b in (one, two, three)], [{}, {}, {}])
        self.assertEqual([b.get("chain", {}).get("chain_head")
                          for b in (one, two, three)], [1, None, 2])
        # The stamps, counted per beat as the authority's replies, never as
        # the order anything was read in. No ceiling on stamps is enforced
        # in code: the founder's provisional daily ceiling is a setting for
        # his ratification, and the build names its budget per worker
        # process in its own header.
        self.assertEqual(signed, [1, 0, 1])

    # ── W-15 · a lost stamp ────────────────────────────────────────────
    def test_W15_a_LOST_stamp_is_NAMED_and_the_next_beat_stamps(self):
        """Failure mode: a stamp is obtained and the beat dies before it is
        stored. A campus with no card (so only the chain step signs): the
        authority replies, then the seam raises; the beat names the refusal
        and reports no stamp; the next beat stamps — two replies for one
        row. Red first at the refusal's name: `None != 'chain_head
        ValueError: …'`."""
        other = self._second_tenant()
        counted, replies = self._counted()

        def lost(query):
            counted(query)
            raise ValueError("the fictional stamp was lost after signing")
        with gh.cutc_on(self, other):
            gh.cutc_ratify(self)
            one = self._beat(lost)
            self.assertEqual(one["errors"].get("chain"), "chain_head ValueError: "
                             "the fictional stamp was lost after signing")
            self.assertIsNone(one.get("chain", {}).get("chain_head"))
            two = self._beat(counted)
            self.assertEqual(two["errors"], {})
            self.assertEqual(two.get("chain", {}).get("chain_head"), 1)
            rows = self.conn.execute(
                "SELECT count(*) FROM spine.chain_checkpoints "
                "WHERE tenant_id = %s", (other,)).fetchone()[0]
        self.assertEqual((len(replies), rows), (2, 1))

    # ── W-16 · a record sealed while the head is being signed ──────────
    def test_W16_a_record_sealed_WHILE_the_head_is_signed_waits_for_the_next_stamp(self):
        """Failure mode: a record sealed while the head is being signed is
        covered. Card A anchored in an earlier beat; a ratification (seq
        2); a beat whose seam, on its first call, revokes through the route
        and folds it on a SECOND connection (seq 3), then returns the
        authority's real reply. The stamp covers 1..2 exactly; the export
        refuses seq 3 in both verifiers; the next beat stamps head 3 and the
        export is GREEN. Red first at the racing beat's report: `None !=
        2`."""
        other = self._second_tenant()
        calls = []

        def racing(query):
            if not calls:
                gh.cutc_revoke(self, ratified["artifact_id"])
                with psycopg.connect(db_util.DSN, autocommit=True) as second:
                    # a bound, never a wait: a head read that held a lock
                    # across the signing fails here instead of hanging
                    second.execute("SET lock_timeout = '10s'")
                    second.execute("SELECT set_config('app.tenant_id',%s,false)",
                                   (other,))
                    fold_staging(second, tenant_id=other)
            calls.append(query)
            return self.sign(query)
        with gh.cutc_on(self, other):
            reported = self.client.post("/api/reports", json=REPORT)
            self.assertEqual(reported.status_code, 200, reported.text)
            card = reported.json()["card_id"]
            self._beat(self.sign)
            ratified = gh.cutc_ratify(self)
            two = self._beat(racing)
            self.assertEqual(two.get("chain", {}).get("chain_head"), 2)
            self.assertEqual(two["errors"], {})
            head = self._head(other)
            self.assertEqual(head[0], 3)
            path, obj = self._export(card)
            code, lines, _ = self._both(path, [self.ca], head)
            self.assertEqual((code, lines[0]), (1, COVERAGE.format(3)))
            self._chain_line(lines, 2, self._rows(obj)[2], other)
            three = self._beat(self.sign)
            self.assertEqual(three.get("chain", {}).get("chain_head"), 3)
            path, _ = self._export(card)
            code, lines, _ = self._both(path, [self.ca], self._head(other))
        self.assertEqual((code, lines[0]), (0, (
            "GREEN: 1 anchored card(s); all 3 events covered and verified "
            "against your CA bundle(s) (head pinned and reached)")))


if __name__ == "__main__":
    unittest.main()
