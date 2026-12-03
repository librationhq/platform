"""R4b — THE STANDING WITNESS: one incident, every organ, one story.

**THE FOUNDER'S R4(b), FRONTIER COUNCIL 2026-08-12:** *"ONE standing
end-to-end witness through every organ (intake→assess→sign→dispatch→
bounce→escalate→resolve→seal→export+verify, incl. the confession path),
oracle-gated forever."* This is that witness. It is not a unit test of a
layer; it is ONE fictional incident walked from a member's report to a
sealed proof a skeptic verifies, through the REAL organs — the HTTP
routes where they exist, the library seams where they do not — and every
step asserts the covenant property that organ exists to keep.

**WHY ONE MODULE AND ONE METHOD.** The story IS the subject. Nine
witnesses each standing up their own campus would prove nine layers and
never prove that the joints hold; the defects this catches live between
organs (the count the human signed vs the count the wire drove, the
suppression the sweep must see, the events the chain must carry in
order). One method, one database, one card, numbered ①-⑩.

**ORGAN BY ORGAN — ROUTE vs SEAM, MEASURED AT TIP (2026-08-12), because
a witness that walked a library function while claiming to walk a route
would be exactly the presumed-shown-as-confirmed defect it exists to
catch:**

| step | organ | how this witness crosses it |
|---|---|---|
| ⓪ a member's STOP | `POST /webhooks/sms/inbound` | **ROUTE** (in the fixture — it predates the incident) |
| ① intake | `POST /api/reports` | **ROUTE** (the member web channel) |
| ② understand+route | `walk.understand_and_route` | **SEAM** — no HTTP route exists (and none is owed: see below) |
| ③ assess+draft | `notify.draft.assess_and_draft` | **SEAM** — no HTTP route exists (and none is owed: see below) |
| ④ sign | `POST /api/console/notices/{id}/approve` | **ROUTE** (hold-to-sign's) |
| ⑤ dispatch | `notify.send.run_send` | **SEAM** here — a WORKER drives it since ARC-δ |
| ⑥ confession | `notify.confession.authorize_confession_send` | **SEAM** here — a ROUTE exists since ARC-δ |
| ⑦ escalate | `GET /api/console/escalations` | **ROUTE** (read) + **SEAM** (the sweep) |
| ⑧ resolve | `POST /api/console/escalations/{id}/resolve` | **ROUTE** |
| ⑨ freeze | `POST /api/console/send-posture/freeze` + `/lift` | **ROUTE** |
| ⑩ seal+export | `GET /api/console/cards/{id}/export` | **ROUTE** (the seal itself is a SEAM) |

**THE FOUR ORGANS THAT HAD NO TRIGGER — AND WHAT ARC-δ DID ABOUT EACH
(founder ruling C2-1, 2026-08-13).** When this file was written, the
understand pipeline, the assessment/draft, the send worker and the
confession wiring were driven here as library calls because nothing in
`api/` exposed them and no process called them. That gap is now closed,
and NOT all in one direction — the shape was measured per organ:

  * understand and assess/draft are STATE-DRIVEN and need no route at all;
    `packages/spine/worker.py` walks a card off `received` and stops at the
    draft, which is exactly what §5.5/§5.6 say the machine may do alone;
  * the send worker IS that file — `run_send` and `fold_staging` had ZERO
    production callers, which is the measurement that ruled the arc;
  * the confession needed a HUMAN at both ends and got two routes:
    `POST /api/console/cards/{id}/corrections` and `…/confessions`.

**THIS FILE STILL DRIVES ALL FOUR AS LIBRARY CALLS, DELIBERATELY.** Its
subject is the ORGANS and the joints between them, and driving them
directly is what lets it place a refusal at an exact seam. The witness
that the LOOP MOVES ITSELF is `test_living_loop.py` — same story, no organ
call after intake, every machine act inside a worker beat and every human
act through a route. Two witnesses, two subjects; neither replaces the
other, and a reader who wants "is there a heartbeat?" wants that file.

**WHAT THIS CANNOT DO.** It proves the joints hold for ONE happy-ish path
and its two ruled refusals (fork #3, the freeze fence). It is not a
property suite and does not replace one: every organ's own module still
carries its adversarial witnesses, and this one would go green against a
system that was correct on this path and wrong on every other. Its job is
the joints, and the joints only.

**AND "EVERY ORGAN" IS THE FOUNDER'S ORGAN LIST, NOT THE ROUTER — SAID
HERE BECAUSE THE TITLE READS AS THE WIDER CLAIM (the re-door's rehearsal
P3-2, corrected 2026-08-21).** Measured on main: this walk crosses TEN
routes — `/webhooks/sms/inbound`, `/api/reports`,
`/api/console/session/login`, `…/notices/{id}/approve`,
`…/cards/{id}/notices`, `…/escalations`, `…/escalations/{id}/resolve`,
`…/send-posture/freeze`, `…/send-posture/freeze/lift`,
`…/cards/{id}/export` — of the ~~THIRTY-ONE~~ **FORTY-SEVEN** the two
routers define (~~`api/app.py` 10 · `api/console_api.py` 16 ·
`api/session.py` 5~~ **`api/app.py` 10 · `api/console_api.py` 32 ·
`api/session.py` 5**, counted from the decorator nodes themselves: a
`grep` over the same files answers more because two of `session.py`'s
sketch decorators and one of `console_api.py`'s cites live inside
DOCSTRINGS).
**RE-MEASURED 2026-08-30 (THE LAST MILE · arc 1), and the correction is
larger than the arc that found it.** `console_api.py` carried 29 decorator
nodes at `79f5665` and this sentence said 16 — THIRTEEN behind, under a
claim to have "counted from the decorator nodes themselves", which is the
exact defect the paragraph below spends nine lines naming. THE LAST MILE
added three (`/cards/{id}/holds`, `/cards/{id}/audiences/{idx}/discharge`,
`/notices/{id}/resolve`) and re-counted rather than inheriting the drift:
32 now, 47 in total. The walk still crosses TEN routes; only the
denominator moved, and it had moved long before this arc touched it. **This sentence said
THIRTY and 33 and `app.py` 9 when it landed, and its own stated method
disproved it — the sweep's door counted the nodes and found ten in
`app.py`. The tenth is the SPA catch-all `@target.get("/{spa_path:path}",
include_in_schema=False)` (`api/app.py:1210`), registered live by
`mount_console(app, CONSOLE_DIST)`, which serves `/console` and every deep
link: excluded from the OpenAPI document, never from the router. A number
corrected once and still wrong is the defect this whole docket is about,
so it is corrected here in the open rather than quietly.** Twenty-one are
uncrossed; two of them are worth naming rather than leaving to a count.
**The BOUNCE webhook `/webhooks/email/events` is not crossed at all** — R4(b)'s
own organ list says *bounce*, and what this walk exercises under that word
is a member's STOP and the endpoint SUPPRESSION it produces (⑤), which is
consent machinery and not a carrier bounce. **`/n/{token}` is not crossed
either** — the page a notified person actually opens. Crossing the bounce
webhook end-to-end is an ARC, not a limb: it needs a provider event
fixture and a delivery row to move under it. **Docketed as design.**

**AND ② RUNS ON A STUBBED MODEL — said HERE, in the file that joins the
oracle forever, and not only in `REHEARSAL.md`.** `_confident` below is
the `call` the pipeline invokes, so the eight `ai_run` entries this story
folds into the chain are honest seals **of a stub**: what they prove is
that the pipeline seals, orders and chains its runs, never that any model
answered anything. What IS real on that hop is everything around the
call — the U1-U8 pydantic contracts, the parse, the confidence/ambiguity
gates that decide `continue` vs `triage_review`, the spend and breaker
reads, and the `understanding → triaged` CAS. A real-provider walk is
`test_openai_adapter.py`'s and the wire gate's, not this file's.

**RED-FIRST — MEASURED, each applied to the finished tree and reverted
hash-verified, INCLUDING THE ONE THAT SURVIVED, because a sabotage log
that lists only its wins is the same false report this file exists to
catch:**

  * drop `not harm_correction` from `send.py::emergency_override`
    → ⑥ **RED** (the stopped endpoint is back on the wire);
  * blind `current_epoch`'s live-freeze refusal in `dispatch.py`
    → ⑨ **RED** (the refusal stops naming the FREEZE, so the operator
    who threw the switch would be told only that something went stale);
  * skip the final `fold_staging` → ⑩ **RED** (the export still
    VERIFIES — over a chain that stops at `correction.issued` — and it
    is the story-in-order check, not the verifier, that catches it);
  * attribute `console_resolve_escalation` to a constant instead of
    `operator.handle` → ⑧ **RED** (`night-desk != dean-rivera`);
  * make `restore_reach._high_need` return the empty set
    → ⑦ **RED** (the most-at-risk mark does not survive to the seat);
  * flip `NEWEST_SNAPSHOT`'s `ORDER BY … DESC` to `ASC` at the console's
    read only → ⑨ **RED** with `4 != 5` — P1-1's exact shape, the number
    on the screen and the number under the signature pulled apart.

  * **SURVIVED, and this is the honest ceiling of ⑨:** blinding the
    `freeze_legs` in `send.py::_move` (the `queued → sending` fence)
    changes nothing here, because `run_send` never reaches that row —
    `proceed_to_wire`/`current_epoch` refuses the whole outbox item
    first. The freeze is defended in depth and this witness rides the
    OUTERMOST leg only. The inner leg has its own witnesses and they
    are not this file's: `test_console_freeze.py::test_the_FENCE_
    REFUSES_A_SEND_under_a_route_thrown_freeze` drives `_move`
    directly, and `test_send_worker.py::test_a_MID_LOOP_freeze_STOPS_
    the_next_send_typed` throws mid-loop, after the epoch has passed.

**AND ONE WEAKNESS NAMED RATHER THAN DRESSED UP.** ④'s shown==bound
check is trivially satisfiable at the FIRST notice, where exactly one
snapshot exists: it compares two copies of one number and could not
tell a stale count from a fresh one. That is why ⑨ moves a fifth
resident into the hall between the two assessments — the follow-up's
number is genuinely 5 against the first signature's 4, which is what
the sabotage above actually bites on. Even that is a consistency check
at two values; the structural proof is that both reads go through
`compose.NEWEST_SNAPSHOT`'s ONE `ORDER BY`, and
`test_console_approve.py` holds it under live sabotage.
"""
import collections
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

from packages.spine.console.queue import read_queue  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.confession import (  # noqa: E402
    authorize_confession_send, confession_reach)
from packages.spine.notify.correction import issue_correction  # noqa: E402
from packages.spine.notify.dispatch import EpochStale  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import (  # noqa: E402
    open_restore_reach_tasks)
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.notify.sms import SendRefused  # noqa: E402
from packages.spine.notify.templates import render_body  # noqa: E402
from packages.spine.notify.token import snapshot_commitment  # noqa: E402
from packages.spine.proof.export import read_export, write_export  # noqa: E402
from packages.spine.proof.verify import verify_export  # noqa: E402
from packages.spine.route.resolve import Assignment  # noqa: E402
from packages.spine.store.anchor import (  # noqa: E402
    checkpoint_card, checkpoint_tenant, local_tsa_signer)
from packages.spine.store.fold import fold_staging  # noqa: E402
from packages.spine.tests.test_console_approve import shown_digest  # noqa: E402,E501
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.understand.contracts import STEPS  # noqa: E402
from packages.spine.understand.health_store import DbProviderHealth  # noqa: E402
from packages.spine.understand.pipeline import NO_INPUT_KIND  # noqa: E402
from packages.spine.walk import understand_and_route  # noqa: E402

T1 = db_util.TENANT
RELEASE = "full-loop-rehearsal/v1"
#: In the real past — the membership mirror's freshness trigger (0051)
#: refuses an `as_of` later than the DB's wall clock.
NOW = datetime(2026, 8, 12, 14, 0, tzinfo=timezone.utc)
_NA1_AUTHORIZER = {"operator_id": "00000000-0000-4000-8000-0000000000a1",
                   "handle": "ops-lead"}
#: The seat the founder signs in as (migration 0092 seeds it, in the open).
SEAT = "dean-rivera"
PW = "meridian-sandbox"

#: The campus. Fictional, like everyone on it.
HALL = "space-rehearsal-hall"
ANNEX = "space-rehearsal-annex"
DESK = "seat-rehearsal-desk"

#: The four residents of the hall, and what happens to each on the wire.
#: `WREN` also DECLARES a dependency on the hall, which is §5.5 step 4's
#: most-at-risk mark — the person R5's high-need clock is about.
WREN = "rehearsal-wren"        # high-need; the carrier REFUSES the number
OKAFOR = "rehearsal-okafor"    # reached
NADIA = "rehearsal-nadia"      # said STOP months ago; suppressed
TAM = "rehearsal-tam"          # reached
#: Moves into the hall between the first notice and the follow-up (⑨), so
#: the second assessment's number is genuinely a different one.
IMANI = "rehearsal-imani"
EP = {WREN: "+12015550141", OKAFOR: "+12015550142", NADIA: "+12015550143",
      TAM: "+12015550144", IMANI: "+12015550145"}


class FakeWire:
    """The SMS seam's fake — the only wire in this repo. There is no
    provider, no credential and no network: what a witness can see is the
    endpoint the worker handed over, and a scripted refusal for one of
    them (`SendRefused` is what a carrier rejection looks like at this
    boundary)."""

    wire = "fake"

    def __init__(self, refuse=()):
        self.refuse = set(refuse)
        self.sent = []

    def send(self, *, endpoint, body, client_ref):
        if endpoint in self.refuse:
            raise SendRefused("the carrier refused this number")
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


def _generate_local_tsa(d):
    """A local RFC-3161 timestamping authority — the proof witnesses'
    fixture, verbatim (`test_walk_join.py`, `test_proof_verify.py`). The
    CA it mints is what the skeptic PINS at ⑩; the production TSA and
    which CA a real skeptic pins are founder/config choices."""
    def run(*args):
        subprocess.run(["openssl", *args], check=True, capture_output=True,
                       cwd=d, timeout=30)
    run("req", "-x509", "-newkey", "rsa:2048", "-keyout", "ca.key",
        "-out", "ca.crt", "-days", "1", "-nodes",
        "-subj", "/CN=Rehearsal TSA CA")
    run("req", "-newkey", "rsa:2048", "-keyout", "tsa.key",
        "-out", "tsa.csr", "-nodes", "-subj", "/CN=Rehearsal TSA")
    with open(os.path.join(d, "ext.cnf"), "w") as f:
        f.write("[ext]\nextendedKeyUsage=critical,timeStamping\n")
    run("x509", "-req", "-in", "tsa.csr", "-CA", "ca.crt", "-CAkey", "ca.key",
        "-CAcreateserial", "-out", "tsa.crt", "-days", "1",
        "-extfile", "ext.cnf", "-extensions", "ext")
    with open(os.path.join(d, "tsa.cnf"), "w") as f:
        f.write("[tsa]\nserial=./serial\ncrypto_device=builtin\n"
                "signer_cert=./tsa.crt\ncerts=./ca.crt\nsigner_key=./tsa.key\n"
                "signer_digest=sha256\ndefault_policy=1.2.3.4.1\n"
                "digests=sha256\naccuracy=secs:1\nclock_precision_digits=0\n"
                "ordering=yes\ntsa_name=yes\ness_cert_id_chain=no\n")
    with open(os.path.join(d, "serial"), "w") as f:
        f.write("01\n")


#: **THE SEALED CHAIN THIS WALK REALLY PRODUCES — MEASURED, NOT CLAIMED.**
#:
#: `fix_plan.md`'s R4b/c entry said the standing witness ends in *"41
#: events"*. It ends in 47, and it always did: nothing anywhere asserted a
#: count, so the number in the ledger was free to be wrong from the day it
#: was written (the 2026-08-21 re-door's P2-1; the ledger carries a dated
#: CORRECTION line beneath the sentence, because a correction is an event).
#:
#: **PINNED AS A MULTISET AND NOT AS A TOTAL**, so the number cannot rot
#: unnamed: a walk that lost a `notice.approved` and gained a
#: `delivery.state_changed` sums to 47 and is a different story. Every count
#: here is a fact about the story above — three audiences carry the
#: per-audience threes, the 16 delivery moves are the wire's own transitions,
#: and the single `report.received` is the one incident this file walks.
#: A lawful change to the walk moves these numbers; move them in the same act
#: and say which organ moved.
#: ~~**MOVED 2026-09-24 (U11f): the CONFESSION organ** now seals §5.5's
#: `impact.expanded` beside the slot it seats — the statespec's
#: `impact_expanded` edge — so ⑥ adds one word, and the total is 48.~~
#: **MOVED BACK 2026-09-24 (U11f-b): the CONFESSION organ** seals no word of
#: its own for the reopen — the statespec's `audience_added` rides ⑥'s mint
#: `impact.assessed`, already one of the three — so ⑥ loses
#: `"impact.expanded": 1`, and the total is 47 again.
#: #618 adds three card-free access records before the final fold: the two
#: witnessed escalation queue reads and the response to the successful
#: resolve. The export's own record is staged after reading this bundle.
SEALED_CHAIN = {
    "access.member_view": 3,
    "correction.issued": 1,
    "delivery.endpoint_suppressed": 3,
    "delivery.state_changed": 16,
    "impact.assessed": 3,
    "notice.approved": 3,
    "notice.dispatched": 3,
    "notice.drafted": 3,
    "report.received": 1,
    "restore_reach.opened": 3,
    "restore_reach.resolved": 1,
    "route.resolved": 1,
    "understand.abstained": 1,
    "understand.pipeline_completed": 1,
    "understand.step_completed": 7,
}


class FullLoopRehearsal(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        # The TestClient's process IS this process, so the routes read the
        # same database this fixture writes. A FIXED signing secret makes
        # sign-in deterministic (unset, `session.py` signs with an ephemeral
        # per-run key and no cookie survives its own request) — the
        # `test_console_approve.py` protocol.
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        os.environ["SPINE_TENANT_ID"] = T1
        os.environ["SPINE_SESSION_SECRET"] = "test-session-secret"
        from fastapi.testclient import TestClient

        from packages.spine.api.app import app
        cls.client = TestClient(app)
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            # The campus this story happens on — its own ratified graph
            # release, so nothing is invented on the seeded one.
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','founder (R4b)',"
                "'2026-08-12','the rehearsal campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"r4b"}'))
            for node, kind, label in ((HALL, "space", "Rehearsal Hall"),
                                      (ANNEX, "space", "Rehearsal Annex"),
                                      (DESK, "duty_seat",
                                       "Rehearsal Facilities Desk")):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,%s,%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, node, kind, label))
            # the hall routes to its desk — the resolver reads `route_to` ON
            # the resolved entity (measured; there is no ancestry walk).
            cur.execute(
                "INSERT INTO spine.graph_edges (tenant_id, release_id, "
                "ontology_release, edge_type, src_node, dst_node, "
                "epistemic_class, provenance, attrs) VALUES "
                "(%s,%s,%s,'route_to',%s,%s,'asserted_fact',"
                "'{\"source_document\":\"plan.pdf\"}',"
                "'{\"issue_class\":\"utility.electric_power\"}')",
                (T1, RELEASE, cls.ontology, HALL, DESK))
            for ref in (WREN, OKAFOR, NADIA, TAM):
                cur.execute(
                    "INSERT INTO spine.memberships (tenant_id, member_ref, "
                    "entity_ref, relation, valid_from, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                    "'sis.housing',%s,%s)",
                    (T1, ref, HALL, NOW - timedelta(days=30),
                     NOW - timedelta(hours=1), NOW))
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at) VALUES (%s,%s,'sms',%s,'sis.contacts',"
                    "%s,%s)",
                    (T1, ref, EP[ref], NOW - timedelta(hours=1), NOW))
            # §5.5 step 4 — the resident who DECLARED that this building
            # blocks them. The most-at-risk mark is not assigned by us; it
            # is the person's own statement about their own life.
            cur.execute(
                "INSERT INTO spine.declared_dependencies (tenant_id, "
                "member_ref, target_ref, target_kind, relation, placed_at) "
                "VALUES (%s,%s,%s,'space','depends on it',%s)",
                (T1, WREN, HALL, NOW - timedelta(days=5)))
        # …and the resident who texted STOP, long before any of this — HER
        # OWN AFFIRMATIVE ACT, through the route she would really use.
        # `POST /webhooks/sms/inbound` is the member's own edge and it
        # writes BOTH halves: it supersedes her live `member_contacts` row
        # for an `opted_out` one AND records the endpoint's suppression
        # (Q-37 — the STOP that must survive a roster sync that never saw
        # it). A hand INSERT would have set one half and called it consent.
        # A STOP keyword short-circuits before intake, so this mints no
        # card and no report: nothing enters the chain here.
        stopped = cls.client.post("/webhooks/sms/inbound",
                                  json={"from_number": EP[NADIA],
                                        "body": "STOP"})
        assert stopped.status_code == 200, stopped.text
        assert stopped.json()["disposition"] == "consent", stopped.text
        # **BOTH HALVES, ASSERTED — THE REPLY IS THE ANTI-ORACLE** (the
        # 2026-08-21 re-door's P2-2). `_sms_consent` writes two rows for one
        # STOP and the endpoint's reply is IDENTICAL either way, so dropping
        # EITHER half left this whole walk green: the member-belief half was
        # covered only by ⑤'s suppression (which the endpoint half also
        # produces) and the endpoint half by nothing at all. A STOP that lands
        # in one store and not the other is a consent act half-recorded — and
        # the half that survives a roster sync that never saw the number is
        # exactly the one nothing was holding.
        with cls.conn.cursor() as cur:
            # HALF 1 — the member's own belief, superseded THEN re-inserted:
            # the live row for her number now says opted_out, and the
            # superseded one beside it is the belief it replaced.
            cur.execute(
                "SELECT opted_out, source FROM spine.member_contacts WHERE "
                "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
                "superseded_at IS NULL", (T1, EP[NADIA]))
            live = cur.fetchall()
            assert live == [(True, "member_sms_stop")], (
                "the member-belief half of the STOP did not land: the live "
                f"member_contacts row for her number reads {live!r} — a "
                "consent act recorded in one store and not the other")
            cur.execute(
                "SELECT count(*) FROM spine.member_contacts WHERE "
                "tenant_id = %s AND channel = 'sms' AND endpoint = %s AND "
                "superseded_at IS NOT NULL", (T1, EP[NADIA]))
            assert cur.fetchone()[0] == 1, (
                "the STOP inserted a live opted-out row without SUPERSEDING "
                "the belief it replaces — member_contacts is append-only and "
                "the one-live index is what makes the mirror readable")
            # HALF 2 — the ENDPOINT's own opt-out (Q-37), on the one table
            # that can hold a STOP before we know whose number it is.
            cur.execute(
                "SELECT suppressed, source FROM spine.channel_suppressions "
                "WHERE tenant_id = %s AND channel = 'sms' AND endpoint = %s "
                "AND superseded_at IS NULL", (T1, EP[NADIA]))
            sup = cur.fetchall()
            assert sup == [(True, "sms_stop")], (
                "the ENDPOINT-suppression half of the STOP did not land: "
                f"channel_suppressions reads {sup!r}. This is the row a "
                "later roster sync must still find, and the member mirror "
                "cannot stand in for it")
        cls.tsa_dir = tempfile.mkdtemp(prefix="libration-rehearsal-tsa-")
        _generate_local_tsa(cls.tsa_dir)
        with open(os.path.join(cls.tsa_dir, "ca.crt"), "rb") as f:
            cls.trusted_ca = f.read()

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()
        shutil.rmtree(cls.tsa_dir, ignore_errors=True)
        db_util.stop_db()

    # ── the seams a story needs and no organ owns ───────────────────────
    @staticmethod
    def _confident(step):
        """A confident U1-U8 answer for the stubbed model call. `urgency`
        is `elevated` DELIBERATELY: Q-38's ratified band (2026-08-08) has
        `routine`/`elevated` HONOR a member's opt-out and
        `safety_adjacent`/`urgent`/`critical` override it, so an elevated
        notice is the class where a STOP really stops — which is what
        makes ⑤'s suppression a fact about consent rather than an
        accident of classing, and what makes ⑥'s refusal (a confession
        INSIDE the override band, refused anyway) load-bearing."""
        base = {"rationale": "because", "confidence": 0.9}
        return {
            "u1": {**base, "campus_relevant": True, "emergency_like": False,
                   "person_implicating": False},
            "u2": {**base, "leaf": "utility.electric_power"},
            "u3": {**base, "graph_release_ref": RELEASE,
                   "candidates": [{"entity_ref": HALL, "rank": 1,
                                   "score": 0.95},
                                  {"entity_ref": ANNEX, "rank": 2,
                                   "score": 0.20}]},
            "u4": {**base, "urgency": "elevated", "safety_adjacent": False,
                   "person_implicating": False},
            "u5": {**base},
            "u6": {**base},
            "u7": {**base, "issue_description": "the hall lost power"},
            "u8": {**base},
        }[step]

    def _sign_in(self, handle=SEAT):
        self.client.cookies.clear()
        r = self.client.post("/api/console/session/login",
                             json={"handle": handle, "password": PW})
        self.assertEqual(r.status_code, 200, r.text)

    def _arm(self, notice_id):
        """An item on §5.7's outbox rail for an ORDINARY notice — the hand
        INSERT every send witness in the repo uses, because nothing in
        `packages/` produces a `notice.dispatch` row for the ordinary path
        (the 1a witness's admitted pattern, inherited).

        **SCOPED TO THE ORDINARY PATH ON PURPOSE, AND THE UNSCOPED VERSION
        OF THIS SENTENCE WAS FALSE (a door's F1).** It used to say no
        producer exists *at tip*, which is wrong by one organ:
        `confession.py::authorize_confession_send` arms its own rail item
        inside the same transaction as the expiry it chose. ⑥ therefore
        READS that row instead of calling this — a hand-armed second item
        would have let the organ's own INSERT be deleted with the witness
        still green, which is a blind spot exactly where the confession is
        gravest."""
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice_id})))
            return str(cur.fetchone()[0])

    def _armed_by_the_organ(self, notice_id):
        """The rail item the CONFESSION armed for itself — found the way a
        worker finds it, by the notice it names (`test_confession.py`'s own
        `_armed_outbox`). Exactly one, or this is not the organ's arming."""
        with self.conn.cursor() as cur:
            cur.execute("SELECT outbox_id FROM spine.outbox WHERE "
                        "tenant_id=%s AND payload_ref->>'notice_id'=%s",
                        (T1, str(notice_id)))
            rows = cur.fetchall()
        self.assertEqual(
            len(rows), 1,
            "the confession is not armed EXACTLY ONCE on §5.7's rail — "
            "`authorize_confession_send` arms its own item in the same "
            "transaction as the expiry it chose, and a witness that armed "
            "its own would go green with that INSERT deleted")
        return str(rows[0][0])

    def _rows(self, notice_id):
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_ref, state, detail FROM "
                        "spine.delivery_projections WHERE tenant_id=%s AND "
                        "notice_id=%s ORDER BY recipient_ref", (T1, notice_id))
            return {m: (s, d) for m, s, d in cur.fetchall()}

    def _staged(self, card, literal):
        with self.conn.cursor() as cur:
            cur.execute("SELECT payload FROM spine.event_staging WHERE "
                        "tenant_id=%s AND card_id=%s AND literal=%s "
                        "ORDER BY created_at", (T1, card, literal))
            return [p for (p,) in cur.fetchall()]

    # ── THE STORY ───────────────────────────────────────────────────────
    def test_ONE_INCIDENT_WALKS_EVERY_ORGAN_AND_ENDS_PROVABLE(self):
        # ── ⓪ THE LAW THE TWO WALKS SHARE — FOLDED 2026-09-25 (the deletion
        # batch; INV-4538 §5, σ S51) from
        # `test_graph_release.GraphReleaseTest.test_routings_edge_set_is_DERIVABLE_from_the_ratified_ontology`:
        # ② routes along the `routing_never` edge types and ③ expands along
        # the rest, so an edge type with NO `expands` law is walked by
        # neither, silently.
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.ontology_types WHERE "
                        "release_id = %s AND kind = 'edge' AND "
                        "meta->>'expands' IS NULL", (self.ontology,))
            self.assertEqual(
                cur.fetchone()[0], 0,
                "an edge type carries NO `expands` law, so it falls into "
                "neither traversal — impact will not walk it and routing "
                "will not either, and nothing anywhere says so")
        # ── ① INTAKE — a member reports, through the REAL member-web route.
        # The covenant here is §5.0's: a tier is PROVENANCE, never a verdict.
        # The route IS the channel and the tier is only what the server can
        # witness, so a body asserting either is refused outright.
        forged = self.client.post(
            "/api/reports",
            json={"reporter_ref": "wren@example.edu",
                  "content_text": "the hall has no power",
                  "verification_tier": "operator"})
        self.assertEqual(forged.status_code, 422,
                         "the intake edge accepted a CLIENT-ASSERTED tier — "
                         "§5.0's 'a tier is provenance, never a verdict' "
                         "requires the provenance to be TRUE")
        r = self.client.post(
            "/api/reports",
            json={"reporter_ref": "wren@example.edu",
                  "content_text": "The whole hall lost power tonight and "
                                  "the outlets in every room are dead."})
        self.assertEqual(r.status_code, 200, r.text)
        self.assertEqual(r.json()["disposition"], "admitted", r.text)
        card = r.json()["card_id"]
        report_id = r.json()["report_id"]
        with self.conn.cursor() as cur:
            cur.execute("SELECT base, overlay FROM spine.cards WHERE "
                        "card_id = %s", (card,))
            self.assertEqual(cur.fetchone(), ("received", "none"),
                             "intake did not hand the walk a plain received "
                             "card")
            cur.execute("SELECT verification_tier, source_channel FROM "
                        "spine.reports WHERE report_id = %s", (report_id,))
            self.assertEqual(
                cur.fetchone(), ("unverified", "member_web"),
                "the sealed report claims a tier or a channel the server "
                "never witnessed")

        # ── ② UNDERSTAND + ROUTE — the front seam (no HTTP route exists).
        # The covenant: the machine routes only what it is CONFIDENT about,
        # and it seals the reasoning it routed on.
        walked = understand_and_route(
            self.conn, tenant_id=T1, card_id=card,
            call=lambda step, prompt, on_progress: self._confident(step),
            prompts={s: f"prompt for {s}" for s in STEPS},
            input_refs=[f"report:{report_id}"],
            model_for=lambda s: ("stub-model", "v0"),
            taxonomy_release="issue-taxonomy/v0",
            calendar_window="business_hours", now=NOW,
            health=DbProviderHealth(
                lambda: psycopg.connect(db_util.DSN, autocommit=True)))
        self.assertEqual(walked["route"], "continue")
        self.assertIsInstance(walked["outcome"], Assignment)
        self.assertEqual(walked["outcome"].owner_ref, DESK)
        self.assertEqual(walked["entities"], [HALL])
        self.assertTrue(self._staged(card, "route.resolved"),
                        "the route sealed no reasoning — an unexplainable "
                        "assignment (§5.2 asks for replayable)")
        # **FOLDED HERE — ruling 99's deletion batch (maker 4555).** Each
        # assertion below was made by ONE unit test and by no end-to-end
        # test; that test is deleted and named in full beside the line that
        # now carries its assertion. All are facts about this one pass.
        # (2026-09-26, door 4566 B1: two of the six carried a further
        # assertion no line here makes, and are RESTORED beside their
        # fold rather than replaced by it — each is marked below.)
        # (2026-09-26, door 4586 B1: three more carried a returned value no
        # line here reads, and are RESTORED beside their fold the same way;
        # the routing-seal witness is the one of the six still deleted.)
        with self.conn.cursor() as cur:
            # packages/spine/tests/test_pipeline.py::PipelineTest::test_all_eight_steps_run_and_are_sealed
            # packages/spine/tests/test_pipeline.py::PipelineTest::test_a_NON_STREAMING_client_that_answers_in_time_is_HONOURED
            # (the stub above never calls `on_progress`): every step of the
            # DAG leaves its own envelope.
            # NON_STREAMING's law (a completed call inside the budget IS
            # progress) is also carried by step ②'s route line above,
            # `walked["route"] == "continue"`, which reds first under it
            # (door 4586 A5).
            # RESTORED (door 4586 B1): both tests also pin the RETURNED
            # claims count (8), which no line here reads; they stay its
            # witness.
            cur.execute("SELECT count(*) FROM spine.ai_runs WHERE "
                        "tenant_id = %s AND card_id = %s", (T1, card))
            self.assertEqual(cur.fetchone()[0], 8,
                             "every step must leave its own envelope (§5.1)")
            # packages/spine/tests/test_pipeline.py::PipelineTest::test_U5_IS_NEVER_ASKED_and_the_ROW_SAYS_SO
            # — founder ruling C5-5: U5 costs nothing and its row says why.
            # RESTORED (door 4566 B1): the test also pins the seal's
            # wording ('no candidate list was available'), which this
            # row read does not; it stays the witness of that.
            cur.execute(
                "SELECT tokens_in, tokens_out, latency_ms, "
                "output->>'cause', output->>'failure_kind' "
                "FROM spine.ai_runs WHERE tenant_id = %s AND card_id = %s "
                "AND step = 'u5'", (T1, card))
            self.assertEqual(
                cur.fetchone(),
                (None, None, None, "not_dispatched", NO_INPUT_KIND),
                "U5 was paid for, or its row lost the honest structural-"
                "skip seal ('no candidate list was available')")
            # packages/spine/tests/test_walk_front.py::FrontSeam::test_the_ROUTING_SEAL_names_the_REAL_AI_RUN_that_chose_the_LEAF
            # — ruling 22 of 2026-09-02: the seal names THIS card's U2 run.
            cur.execute(
                "SELECT a.step FROM spine.event_staging s "
                "JOIN spine.ai_runs a ON a.tenant_id = s.tenant_id "
                "AND a.card_id = s.card_id "
                "AND a.run_id::text = s.payload->>'issue_class_run' "
                "WHERE s.tenant_id = %s AND s.card_id = %s "
                "AND s.literal = 'route.resolved'", (T1, card))
            self.assertEqual(
                cur.fetchall(), [("u2",)],
                "the routing seal names no run, or not this card's U2 run "
                "— a backfill has nothing to prove itself against")
        # packages/spine/tests/test_pipeline.py::PipelineTest::test_a_SKIPPED_U5_neither_DEGRADES_the_pass_nor_PULLS_A_HUMAN
        # RESTORED (door 4566 B1): the test also pins that the healthy
        # pass seals no `cause` (the outage word), which this line does
        # not; it stays the witness of that.
        self.assertEqual(
            [p["steps_degraded"] for p in
             self._staged(card, "understand.pipeline_completed")], [[]],
            "the structurally skipped U5 was sealed as a degraded step")
        # packages/spine/tests/test_pipeline.py::DegradedLandingTest::test_a_CLEANLY_understood_card_reads_UNDERSTOOD_end_to_end
        # RESTORED (door 4586 B1): the test also pins that a clean pass
        # RETURNS no degraded step, which this queue read does not; it
        # stays the witness of that.
        self.assertEqual(
            [r.assist_state for r in
             read_queue(self.conn, tenant_id=T1).rows if r.card_id == card],
            ["understood"],
            "the model read this card, resolved it and asked for no human "
            "— and the operator's queue says otherwise")

        # ── ③ ASSESS + DRAFT — the back seam (no HTTP route exists). The
        # covenant is the one the whole product turns on: THE MACHINE NEVER
        # APPROVES ITS OWN DRAFT.
        drafted = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card,
            entities=walked["entities"],
            owner_ref=walked["outcome"].owner_ref, now=NOW)
        notice = drafted["notice_id"]
        self.assertEqual(drafted["recipient_count"], 4,
                         "the audience is not the hall's four residents")
        # THE AUDIENCE AS SEALED — FOLDED 2026-09-25 (the deletion batch;
        # INV-4542 §5: each σ that reddened these tests reddens this one,
        # and each test's own assertion lives here now, on the four
        # residents this walk seals):
        #   test_criteria_dedupe.Dedupe.test_DEDUPE_PUTS_THE_PEOPLE_ON_THE_AUDIENCE_AND_KEEPS_THE_REASONS,
        #   test_criteria_declared.DeclaredDependencies.test_THE_UNION_ADDS_TO_WHAT_STEP_3_FOUND,
        #   test_criteria_people.ResolvePeople.test_A_TIED_SORT_KEY_RESOLVES_TO_THE_SAME_ROWS_EVERY_REPLAY,
        #   test_criteria_people.ResolvePeople.test_THE_CARD_BINDING_SURVIVES_INTO_THE_AUDIENCE.
        # One shape carried here; the test itself kept (doors 4569 and 4582:
        # a σ reddens each and leaves this walk green — D4569-M1 the first
        # three, D4569-N1 HIGH_NEED…, D4569-B2 DEDUPE_PRESERVES…):
        #   test_criteria_dedupe.Dedupe.test_ONE_PERSON_REACHED_TWICE_IS_ONE_RECIPIENT,
        #   test_criteria_dedupe.Dedupe.test_A_PERSON_IS_ONE_PERSON_ACROSS_ENTITIES_NOT_PER_ENTITY,
        #   test_criteria_dedupe.Dedupe.test_EVERY_REASON_SURVIVES_THE_MERGE_NOT_THE_FIRST_ONE_FOUND,
        #   test_criteria_dedupe.Dedupe.test_HIGH_NEED_SURVIVES_ANY_ORDINARY_MEMBERSHIP,
        #   test_criteria_dedupe.Dedupe.test_DEDUPE_PRESERVES_EVERY_FIELD_IT_DOES_NOT_OWN.
        # ponytail: WREN is reached twice through ONE entity by two sources,
        # her declaration last, and every sealed field sits at this walk's
        # own values — one shape. The five kept tests carry the shapes it
        # does not walk: several entities (ONE_PERSON…, A_PERSON…,
        # EVERY_REASON…), the high-need reason in either order (HIGH_NEED…)
        # and every field dedupe does not own, at a non-default value
        # (DEDUPE_PRESERVES…).
        with self.conn.cursor() as cur:
            cur.execute("SELECT member_ref, membership_id::text FROM "
                        "spine.memberships WHERE tenant_id = %s AND "
                        "entity_ref = %s", (T1, HALL))
            refs = {m: [ref] for m, ref in cur.fetchall()}
            cur.execute("SELECT dep_id::text FROM spine.declared_dependencies "
                        "WHERE tenant_id = %s AND member_ref = %s", (T1, WREN))
            refs[WREN] += [d for (d,) in cur.fetchall()]
            cur.execute("SELECT card_id::text, tenant_id::text, "
                        "inclusion_traces FROM spine.impact_snapshots "
                        "WHERE tenant_id = %s AND snapshot_id = %s",
                        (T1, drafted["snapshot_id"]))
            sealed_card, sealed_tenant, traces = cur.fetchone()
        self.assertEqual((sealed_card, sealed_tenant), (card, T1),
                         "the sealed audience lost its card binding")
        self.assertEqual(
            [t["reason_refs"] for t in traces],
            [refs[m] for m in sorted(refs)],
            "a person's reasons were dropped, merged, reordered or unlinked "
            "from their own rows — WREN is ONE recipient carrying her "
            "residence AND her declaration, in that order")
        self.assertEqual([t["high_need"] for t in traces],
                         [m == WREN for m in sorted(refs)],
                         "the most-at-risk mark is on the wrong people")
        [assessed] = self._staged(card, "impact.assessed")
        self.assertEqual(
            {k: v for k, v in assessed.items() if k != "snapshot_id"},
            {"_actor": {"type": "system_job", "ref": "criteria.assess"},
             "recipient_count": 4, "criteria_version": "criteria/v1",
             "graph_release_ref": RELEASE, "truncated_at_depth": False,
             "unfollowed": [], "unknown_seeds": [],
             "included_without_named_relation": [],
             "coverage_gap": ["registration", "role"], "stale_sources": [],
             "entities_without_people": [],
             "entities_whose_people_were_all_excluded": [],
             "entities_whose_declarations_were_all_revoked": [],
             "possible_ref_case_mismatch": [],
             "possible_member_ref_case_mismatch": []},
            "a narrowing step 3 found did not survive the union and the "
            "dedupe into the seal")
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, approval_id, owner_ref FROM "
                        "spine.notices WHERE notice_id = %s", (notice,))
            state, approval_id, owner = cur.fetchone()
        self.assertEqual((state, approval_id), ("draft", None),
                         "the machine advanced its own draft past the human")
        self.assertEqual(owner, DESK,
                         "the notice's owner is not the Assignment's — the "
                         "§5.6 triad hangs on nobody")

        # ── ④ SIGN — the witnessed human, through hold-to-sign's own route.
        # Three covenant properties, in order: there is NO machine path to an
        # approval; the count the console SHOWS is the count the signature
        # BINDS; and the name sealed is the SESSION's, never a caller string.
        # #493: the body is whole (the digest her seat's read serves), so
        # the refusal below is the missing session's alone
        self._sign_in()
        shown = shown_digest(self.client, notice)
        self.client.cookies.clear()
        blind = self.client.post(f"/api/console/notices/{notice}/approve",
                                 json={"reason": "no session",
                                       "reviewed_digest": shown})
        self.assertEqual(blind.status_code, 401,
                         "an UNWITNESSED caller approved a notice — the one "
                         "invariant the acting plane exists for")
        # What the console SHOWS is shown to a seat (ruling 213, #534: the
        # notices read needs a witnessed seat), so the seat signs in to read
        # the count it will bind.
        self._sign_in()
        shown = self.client.get(f"/api/console/cards/{card}/notices")
        self.assertEqual(shown.status_code, 200, shown.text)
        shown_count = shown.json()["notices"][0]["recipient_count"]
        # FOLDED (ruling 99's deletion batch) from
        # `test_console_notices.ConsoleNoticesTest.test_a_DRAFT_notice_names_no_approver`
        # and
        # `test_console_notices.ConsoleNoticesTest.test_an_UNSIGNED_notice_reads_its_OWN_COLUMNS_and_says_so`:
        # before the signature the read names NO approver, and its words are
        # the notice's own columns, rendered by the one guarded reader.
        draft_read = shown.json()["notices"][0]
        self.assertIsNone(draft_read["approval"],
                          "a draft carried an approver — the surface would "
                          "render an anonymous gravity as a signed one")
        self.assertEqual(draft_read["words"]["source"], "notice_columns",
                         "a draft claimed a signed source — there is no "
                         "artifact before a signature")
        self.assertIsNone(draft_read["words"]["refusal"])
        self.assertEqual(
            draft_read["words"]["body"],
            render_body(self.conn, tenant_id=T1, notice_id=notice),
            "the unsigned body is not what the one guarded reader renders")
        self._sign_in()
        signed = self.client.post(
            f"/api/console/notices/{notice}/approve",
            json={"reason": "the outage affects every Rehearsal Hall "
                            "resident",
                  "reviewed_digest": shown_digest(self.client, notice)})
        self.assertEqual(signed.status_code, 200, signed.text)
        self.assertEqual(signed.json()["approved_by"], SEAT,
                         "the sealed approver is not the seat the system "
                         "witnessed")
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT a.snapshot_digest, a.artifact->>'snapshot_id', "
                "       n.state "
                "FROM spine.approvals a JOIN spine.notices n "
                "  ON n.approval_id = a.approval_id "
                "WHERE n.notice_id = %s", (notice,))
            digest, bound_snapshot, notice_state = cur.fetchone()
        self.assertEqual(notice_state, "approved")
        self.assertEqual(
            bytes(digest),
            snapshot_commitment(self.conn, tenant_id=T1,
                                snapshot_id=bound_snapshot),
            "the approval does not bind the audience the machine sealed")
        with self.conn.cursor() as cur:
            cur.execute("SELECT recipient_count FROM spine.impact_snapshots "
                        "WHERE snapshot_id = %s", (bound_snapshot,))
            bound_count = cur.fetchone()[0]
        self.assertEqual(
            shown_count, bound_count,
            "SHOWN ≠ BOUND: the console showed the human one number of "
            "phones and their signature bound another")

        # ── ⑤ DISPATCH — the send worker drives the wire (driven here as a
        # library call; `packages/spine/worker.py` is what drives it in a
        # running process since ARC-δ). Four people, three outcomes, and
        # the covenant is that NOBODY IS SILENTLY DROPPED: a person not
        # messaged is RECORDED as withheld, with the reason.
        # FOLDED HERE (the deletion batch after ruling 99's fan-out, G3b's
        # dispositions §5): this notice is UNCLASSIFIED — ③ drafted it with
        # no urgency — on a campus with no configured timezone, so it goes
        # only because an unclassified notice resolves to SEND. σ G3b-011
        # (`_UNPLACED` loses its `None` key) makes it holdable and this call
        # refuses it, as that σ reddened the test it replaces:
        #   test_cascade.Cascade.test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED
        # RESTORED (door 4571 B1): that test is restored beside this fold,
        # not replaced by it, and carries the recorded "unclassified"
        # reason — door 4571's σ O1 (the reason dropped) reddened that test
        # and nothing in E*.
        wire = FakeWire(refuse={EP[WREN]})
        out = run_send(self.conn, tenant_id=T1, outbox_id=self._arm(notice),
                       claimant="rehearsal-worker", adapter=wire)
        self.assertEqual(
            (out["accepted"], out["failed"], out["suppressed"]), (2, 1, 1),
            f"the wire's own tally is not two accepted by the provider, one "
            f"failed, one "
            f"withheld: {out}")
        self.assertEqual(sorted(wire.sent), sorted([EP[OKAFOR], EP[TAM]]),
                         "the bytes went somewhere the tally does not admit")
        rows = self._rows(notice)
        self.assertEqual(rows[OKAFOR][0], "dispatched")
        self.assertEqual(rows[TAM][0], "dispatched")
        self.assertEqual(rows[WREN][0], "failed",
                         "a carrier refusal must land as failed, never "
                         "dressed as delivered")
        self.assertEqual(
            rows[NADIA], ("endpoint_suppressed", "opted_out"),
            "the member who said STOP has no honest row — a person not "
            "messaged must be recorded as withheld, with the reason")
        # PRESUMED ≠ CONFIRMED, AT THE READ THE OPERATOR ACTUALLY SEES.
        # since #512 a provider's accept is `dispatched` (the carrier's report
        # earns `gateway_accepted`, the ceiling sms can prove); nothing on
        # this surface may claim the message was read.
        ladder = self.client.get(
            f"/api/console/cards/{card}/notices").json()["notices"][0]
        rungs = {d["state"]: d for d in ladder["deliveries"]}
        self.assertEqual(rungs["dispatched"]["honesty"], "presumed",
                         "an sms accept was classed CONFIRMED — the console "
                         "would be claiming a delivery nobody can prove")
        self.assertFalse(any(d["claims_read"] for d in ladder["deliveries"]),
                         "the console claims someone READ a message")
        self.assertEqual(rungs["endpoint_suppressed"]["honesty"],
                         "did_not_go")

        # ── ⑥ THE CONFESSION FORK — a named human finds the guidance harmed
        # people, and says so. R1 (frontier council, 2026-08-12): A
        # HARM_CORRECTION NEVER TRANSMITS THROUGH A STOP. The apology is a
        # named human's to carry by hand; the machine binds its own power
        # where it feels most righteous.
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='notice.approved' "
                        "ORDER BY seq LIMIT 1", (T1, card))
            approved_event = str(cur.fetchone()[0])
        issue_correction(
            self.conn, tenant_id=T1, card_id=card,
            corrects_event_id=approved_event, corrects_notice_id=notice,
            actor_ref=SEAT,
            reason="the notice named the wrong wing; residents were sent "
                   "toward the closed stair",
            harmed_recipients=[NADIA, OKAFOR])
        fold_staging(self.conn, tenant_id=T1)
        with self.conn.cursor() as cur:
            cur.execute("SELECT event_id FROM spine.events WHERE tenant_id=%s "
                        "AND card_id=%s AND literal='correction.issued' "
                        "ORDER BY seq DESC LIMIT 1", (T1, card))
            correction_event = str(cur.fetchone()[0])
        confession = authorize_confession_send(
            self.conn, tenant_id=T1, card_id=card,
            correction_event_id=correction_event,
            expiry=datetime.now(timezone.utc) + timedelta(days=2),
            authorizer=_NA1_AUTHORIZER)
        # THE CONTROL THAT MAKES THE REFUSAL LOAD-BEARING: the confession
        # sits INSIDE Q-38's override band. Without this, "it refused"
        # would only mean nothing was overriding.
        with self.conn.cursor() as cur:
            cur.execute("SELECT urgency, safety_adjacent, harm_correction "
                        "FROM spine.notices WHERE notice_id = %s",
                        (confession,))
            c_urgency, c_safety, c_harm = cur.fetchone()
        self.assertTrue(c_harm, "the fixture is not a harm_correction")
        self.assertTrue(c_safety or c_urgency in ("urgent", "critical"),
                        "the confession is OUTSIDE Q-38's override band, so "
                        "the refusal below proves nothing about the override")
        # THE RAIL ITEM IS THE ORGAN'S OWN, NOT ONE THIS WITNESS MADE —
        # `authorize_confession_send` armed it inside the same transaction
        # as the expiry it chose, and reading it is what makes that INSERT
        # load-bearing here (deleting it now goes RED at the count).
        c_wire = FakeWire()
        run_send(self.conn, tenant_id=T1,
                 outbox_id=self._armed_by_the_organ(confession),
                 claimant="rehearsal-confessor", adapter=c_wire)
        self.assertEqual(
            c_wire.sent, [EP[OKAFOR]],
            "R1 VIOLATED: the harm_correction transmitted through a live "
            "STOP. A person who revoked consent was messaged anyway by the "
            "one class that feels most righteous about doing it")
        self.assertEqual(
            self._rows(confession)[NADIA],
            ("endpoint_suppressed", "opted_out"),
            "the refused confession left no honest row")
        tally = confession_reach(self.conn, tenant_id=T1,
                                 notice_id=confession)
        self.assertEqual(tally["harmed"][NADIA]["outcome"], "suppressed",
                         "the sealed reach tally called a suppressed "
                         "confession REACHED")
        # since #512 (ruling 161) the provider's accept is not reach: the
        # sealed tally reads the texted harmed resident `pending` until a
        # carrier reports
        self.assertEqual(tally["harmed"][OKAFOR]["outcome"], "pending")

        # ── ⑦ ESCALATE — the sweep opens the last-inch tasks (called directly
        # here; the worker's beat runs it in production since ARC-δ), and
        # the ONE console read that names a person
        # answers only to a witnessed seat (R3).
        opened = {(o["notice_id"], o["member_ref"]): o
                  for o in open_restore_reach_tasks(self.conn, tenant_id=T1)}
        self.assertEqual(
            opened[(notice, WREN)]["reason"], "channel_failed",
            "the high-need person's task opened on the wrong reason — a "
            "dead channel is not a clock that ran out (R6)")
        self.assertTrue(opened[(notice, WREN)]["high_need"],
                        "the resident who DECLARED this building blocks "
                        "them opened ORDINARY — §5.5's most-at-risk mark "
                        "did not survive to the seat")
        self.assertEqual(opened[(notice, NADIA)]["reason"],
                         "endpoint_suppressed",
                         "the obligation to the member who said STOP did "
                         "not survive her suppression")
        self.assertIn((confession, NADIA), opened,
                      "the suppressed CONFESSION opened no task — the "
                      "apology stops at the STOP and no human is told it "
                      "is owed, which is the silent drop R1 exists to "
                      "prevent")
        self.assertNotIn((notice, OKAFOR), opened,
                         "a REACHED person is on the last-inch queue — it "
                         "is the open work, not a roster")
        self.assertTrue(self._staged(card, "restore_reach.opened"),
                        "the sweep opened tasks and sealed nothing (R6)")

        self.client.cookies.clear()
        self.assertEqual(
            self.client.get("/api/console/escalations").status_code, 401,
            "the ONE console read that names an unreached PERSON answered "
            "a cookieless caller (R3)")
        self._sign_in()
        queue = self.client.get("/api/console/escalations")
        self.assertEqual(queue.status_code, 200, queue.text)
        listed = queue.json()["escalations"]
        self.assertTrue(listed[0]["high_need"],
                        "the most-at-risk person is not what the seat meets "
                        "first — high-need does not sort first")
        self.assertEqual(listed[0]["member_ref"], WREN)
        self.assertEqual(
            {(e["notice_id"], e["member_ref"]) for e in listed},
            set(opened),
            "the seat's queue and the record disagree about who is owed")

        # ── ⑧ RESOLVE — a named human closes the last inch, reasoned and
        # sealed (R4a). The covenant: what is recorded is a CLAIM, not a
        # receipt, and the name on it is the session's.
        task = listed[0]["task_id"]
        smuggled = self.client.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "walked it", "resolver_ref": "somebody-else"})
        self.assertEqual(smuggled.status_code, 422,
                         "a body NAMED the resolver and was not refused — "
                         "the one act whose whole evidence is who did it")
        closed = self.client.post(
            f"/api/console/escalations/{task}/resolve",
            json={"reason": "knocked on the door; spoke with them in "
                            "person and gave the guidance"})
        self.assertEqual(closed.status_code, 200, closed.text)
        left = self.client.get("/api/console/escalations").json()[
            "escalations"]
        self.assertNotIn(task, [e["task_id"] for e in left],
                         "the closed task is still on the live queue")
        self.assertEqual(len(left), len(listed) - 1)
        sealed = self._staged(card, "restore_reach.resolved")
        self.assertEqual(len(sealed), 1, "one close is one seal")
        self.assertEqual(sealed[0]["_actor"]["ref"], SEAT,
                         "the permanent record names somebody other than "
                         "the seat that closed it")
        self.assertEqual(sealed[0]["member_ref"], WREN)
        # FOLDED (ruling 99's deletion batch) from
        # `test_console_escalations.Escalations.test_a_RESOLVED_task_DROPS_OUT_of_the_open_queue`:
        # the person leaves the live queue and the ROW keeps the walk — who
        # closed it, and the words they typed.
        with self.conn.cursor() as cur:
            cur.execute("SELECT resolved_at, resolved_by, resolved_reason "
                        "FROM spine.restore_reach_tasks WHERE tenant_id = %s "
                        "AND task_id = %s", (T1, task))
            resolved_at, resolved_by, resolved_reason = cur.fetchone()
        self.assertIsNotNone(resolved_at, "the closed task has no close")
        self.assertEqual(resolved_by, SEAT)
        self.assertIn("knocked on the door", resolved_reason,
                      "the person came off the queue and the row forgot the "
                      "walk the human recorded")

        # ── ⑨ FREEZE — the gravest control. A follow-up notice for the same
        # incident is signed and armed; the operator throws the campus
        # switch through the route; the fence refuses the send; the lift
        # lets it through. Without this leg every other green line about
        # the switch is a report about a switch nothing reads.
        #
        # **THE LEG THIS RIDES, NAMED PRECISELY (measured — see the header's
        # surviving sabotage):** a route-thrown freeze is refused at
        # `current_epoch`'s live-freeze check, inside `proceed_to_wire`,
        # BEFORE any delivery row moves.
        #
        # **AND THERE ARE THREE FENCES, NOT TWO — CORRECTED 2026-08-21 (the
        # re-door's rehearsal P3-1).** This paragraph named the epoch check
        # and `send.py::_move`'s legs and stopped, which read as an
        # enumeration of the whole defence. The tree carries a third, and it
        # sits BETWEEN them: `proceed_to_wire`'s own `UPDATE spine.outbox …
        # SET state = 'executed'` carries the freeze legs IN THE FENCE
        # CLAUSE ITSELF (`dispatch.py`, "THE FREEZE LEGS ARE IN THE FENCE
        # ITSELF (Q-22 door P0-2)") — the Python recompute alone was
        # check-then-hope, and a throw landing in the recompute→UPDATE window
        # outran it. So: (1) `current_epoch`'s live-freeze refusal, which is
        # the leg THIS walk rides; (2) the outbox fence's own legs, one
        # statement later, which this walk never reaches because (1) already
        # refused; (3) `send.py::_move`'s `queued → sending` legs, the inner
        # fence for a freeze thrown mid-loop. Defence in depth, enumerated.
        #
        # And between the two assessments the mirror learns a FIFTH
        # resident has moved in — which is what makes the shown==bound
        # check below a real one: the follow-up's audience is a DIFFERENT
        # number from the one the first signature bound. (A new belief, not
        # a rewritten one: `spine.memberships` is a bitemporal mirror and
        # 0051's trigger refuses an in-place edit outright.)
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,"
                "'sis.housing',%s,%s)",
                (T1, IMANI, HALL, NOW - timedelta(days=1),
                 NOW - timedelta(hours=1), NOW))
            cur.execute(
                "INSERT INTO spine.member_contacts (tenant_id, member_ref, "
                "channel, endpoint, source, as_of, mirrored_at) VALUES "
                "(%s,%s,'sms',%s,'sis.contacts',%s,%s)",
                (T1, IMANI, EP[IMANI], NOW - timedelta(hours=1), NOW))
        followup = assess_and_draft(
            self.conn, tenant_id=T1, card_id=card, entities=[HALL],
            owner_ref=DESK, now=NOW)["notice_id"]
        self._sign_in()
        shown_followup = [
            n for n in self.client.get(
                f"/api/console/cards/{card}/notices").json()["notices"]
            if n["notice_id"] == followup][0]["recipient_count"]
        self.assertEqual(
            self.client.post(f"/api/console/notices/{followup}/approve",
                             json={"reason": "the repair window is set and "
                                             "the hall must be told",
                                   "reviewed_digest": shown_digest(
                                       self.client, followup)}
                             ).status_code, 200)
        with self.conn.cursor() as cur:
            cur.execute(
                "SELECT s.recipient_count FROM spine.notices n "
                "JOIN spine.approvals a ON a.approval_id = n.approval_id "
                "JOIN spine.impact_snapshots s "
                "  ON s.snapshot_id = (a.artifact->>'snapshot_id')::uuid "
                "WHERE n.notice_id = %s", (followup,))
            bound_followup = cur.fetchone()[0]
        self.assertEqual(
            shown_followup, bound_followup,
            "SHOWN ≠ BOUND on the second signature — the console showed "
            "the human one number of phones and their hold bound another")
        self.assertNotEqual(
            bound_followup, bound_count,
            "the resident who moved out is still in the follow-up's "
            "audience, so shown==bound above compares two copies of one "
            "number and could not tell a stale count from a fresh one")
        armed = self._arm(followup)
        thrown = self.client.post(
            "/api/console/send-posture/freeze",
            json={"reason": "a burst main in the west quad — stop every "
                            "send until the crews report"})
        self.assertEqual(thrown.status_code, 200, thrown.text)
        self.assertFalse(thrown.json()["sends_open"])
        self.assertEqual(thrown.json()["thrown_by"], SEAT,
                         "the gravest control is signed by a caller's "
                         "string rather than the witnessed seat")
        frozen_wire = FakeWire()
        with self.assertRaises(EpochStale) as caught:
            run_send(self.conn, tenant_id=T1, outbox_id=armed,
                     claimant="rehearsal-frozen", adapter=frozen_wire)
        self.assertIn("FREEZE", str(caught.exception))
        self.assertEqual(frozen_wire.sent, [],
                         "bytes left a FROZEN campus — the switch the "
                         "console throws is not the one that governs sends")
        lifted = self.client.post(
            "/api/console/send-posture/freeze/lift",
            json={"reason": "the main is capped and the crews are clear"})
        self.assertEqual(lifted.status_code, 200, lifted.text)
        self.assertTrue(lifted.json()["sends_open"])
        thawed = FakeWire()
        run_send(self.conn, tenant_id=T1, outbox_id=armed,
                 claimant="rehearsal-thawed", adapter=thawed)
        self.assertEqual(
            sorted(thawed.sent),
            sorted([EP[OKAFOR], EP[WREN], EP[TAM], EP[IMANI]]),
            "the lift did not re-open the fence — or the member who said "
            "STOP was reached by the follow-up, or the resident who moved "
            "in was not")

        # ── ⑩ SEAL + EXPORT + VERIFY — the whole story folded into the
        # hash chain, anchored with a REAL RFC-3161 token, served by the
        # export route, and verified by a skeptic who trusts none of our
        # producers and pins the CA out of band.
        fold_staging(self.conn, tenant_id=T1)
        sign = local_tsa_signer(self.tsa_dir)
        checkpoint_card(self.conn, tenant_id=T1, card_id=card, sign=sign)
        # The three campus-wide access records have no card Merkle leaves.
        checkpoint_tenant(self.conn, tenant_id=T1, sign=sign)
        # THE SEAT FROM ⑨ IS STILL SIGNED IN, AND SINCE C2-3 THAT MATTERS:
        # the export carries `Depends(require_operator)` because its payloads
        # name people. The walk needs no new ceremony — the operator who
        # approved, froze and lifted is the one who exports — but a future
        # reordering that clears the cookie before this line turns the 200
        # into the guard's flat 401, so the dependency is named here rather
        # than left for whoever debugs it.
        served = self.client.get(f"/api/console/cards/{card}/export")
        self.assertEqual(served.status_code, 200, served.text)
        d = tempfile.mkdtemp(prefix="libration-rehearsal-proof-")
        self.addCleanup(shutil.rmtree, d, True)
        path = os.path.join(d, "proof.json")
        # the file a skeptic is handed — written from the ROUTE's own bytes
        write_export(path, served.json())
        loaded = read_export(path)
        verdict = verify_export(loaded, trusted_ca_pem=self.trusted_ca)
        self.assertTrue(
            verdict.ok,
            f"the walked incident's own proof does not verify: "
            f"{verdict.failed_layer}/{verdict.detail}")

        # …and the STORY is in it, in order. A proof that verifies over a
        # chain missing the story's own acts would be a green tick on the
        # wrong record.
        ordered = sorted(loaded["events"], key=lambda e: e["seq"])
        chain = [e["literal"] for e in ordered]
        # **THE STORY WALK IS CARD-SCOPED; THE COUNT PIN IS NOT — and the
        # difference is the whole point (the re-door's rehearsal P3-3,
        # 2026-08-21).** A per-card export carries the WHOLE TENANT chain by
        # design (`proof/export.py`: the verifier proves genesis-rooting, so
        # a card-only slice could not be checked), so `chain` above is every
        # event this campus sealed. The COUNT is a fact about that whole
        # chain and stays measured against it. The ORDER-OF-THE-STORY walk
        # below is a claim about THIS CARD's story, and reading it off the
        # tenant-wide list would let one card's `notice.approved` satisfy
        # another card's spine. One card lives in this fixture, so nothing
        # here moves today — which is exactly why the scope had to be
        # written down before a second card makes the check a lie.
        this_card = [e["literal"] for e in ordered
                     if e["card_id"] == str(card)]
        # THE COUNT IS PART OF THE CLAIM (the re-door's P2-1). A proof that
        # verifies over a chain the walk did not actually produce is a green
        # tick on the wrong record, and until this line the only thing holding
        # the size of that record was a sentence in a ledger — which was
        # wrong by six.
        self.assertEqual(
            dict(collections.Counter(chain)), SEALED_CHAIN,
            "the walked incident's sealed chain is not the one this file "
            "pins. Every count is a fact about the story above; if an organ "
            "lawfully changed what it seals, move the pin in the same act "
            "and say which organ moved")
        self.assertEqual(len(chain), sum(SEALED_CHAIN.values()),
                         "the pin and the chain disagree about the total")
        reads = [(event["card_id"], event["actor_type"], event["actor_ref"],
                  event["payload"]["scope"], event["payload"]["subjects"].get("task", []))
                 for event in ordered if event["literal"] == "access.member_view"]
        self.assertEqual(reads, [
            (None, "human", SEAT, "console.escalations", sorted({row["task_id"] for row in listed})),
            (None, "human", SEAT, "console.resolve_escalation", [task]),
            (None, "human", SEAT, "console.escalations", sorted({row["task_id"] for row in left})),
        ])
        spine = ["report.received", "understand.pipeline_completed",
                 "route.resolved", "notice.approved", "notice.dispatched",
                 "correction.issued", "restore_reach.opened",
                 "restore_reach.resolved"]
        rest = list(this_card)
        for literal in spine:
            self.assertIn(literal, rest,
                          f"the verified chain does not carry {literal!r} "
                          f"AFTER the acts before it, ON THIS CARD — the "
                          f"story's order is not the record's ({this_card})")
            rest = rest[rest.index(literal) + 1:]
        self.assertIn(("notice.approved", "human"),
                      {(e["literal"], e["actor_type"]) for e in ordered
                       if e["card_id"] == str(card)},
                      "this card's verified chain carries no HUMAN approval")

        # …and the file cannot be quietly rewritten: one tampered byte of a
        # row_hash FAILS at `chain` (the standing sabotage every proof
        # witness in this repo carries).
        with open(path) as f:
            obj = json.load(f)
        rh = obj["events"][0]["row_hash"]
        obj["events"][0]["row_hash"] = ("B" if rh[0] != "B" else "A") + rh[1:]
        with open(path, "w") as f:
            json.dump(obj, f)
        self.assertEqual(
            verify_export(read_export(path),
                          trusted_ca_pem=self.trusted_ca).failed_layer,
            "chain",
            "a tampered proof of the walked incident was not caught")


if __name__ == "__main__":
    unittest.main()
