# E5.3 · THE FOUR RATIFIED FLOORS, FAILING CLOSED AS A SET. RED-FIRST.
#
# **WHAT THIS MODULE IS FOR.** `evals/run_evals.py` declares a GATE_CHECK
# row `policy-floors` — *"<floors test: the 4 ratified floors fail closed
# (E5.3)>"* — and has printed a founder-dated waiver under it on every run
# since 2026-08-19: the four floors *"have partial, scattered coverage …
# but NO command asserts the four failing closed as a set, which is what
# this row claims."* This module is the command. Retiring the waiver row
# is not this module's act — that row lives in a §22-SEALED file and moves
# by the founder's word.
#
# **THE FLOORS, QUOTED WHOLE FROM THE VAULT** (`1_Truth/3_Engineering.md`
# §E5.3, read 2026-08-23). The clause opens:
#
#     "E5.3 Policy-as-data, floors-as-code. The decision graph is
#     customer-owned configuration; four non-configurable floors are
#     compiled into the engine and cannot be configured away by any
#     customer, at any price:"
#
# and its Check is *"attempts to configure past any floor fail closed; the
# floors have permanent tests."* The four sentences are quoted verbatim in
# `FLOORS` below — the module reads them from there, so a floor cannot be
# paraphrased into something smaller without moving the quotation.
#
# **WHAT "AS A SET" MEANS HERE, AND WHY THIS STRUCTURE DELIVERS IT.** Four
# unrelated assertions in one file is four tests in a shared filename, not
# a set — it passes for the wrong reason the day a floor is deleted,
# renamed, or quietly turned into a no-op, because nothing would notice.
# So the set is bound three ways:
#
#   1. `FLOORS` is the DECLARATION — four keys, each carrying the vault's
#      own sentence. Every probe is named `_floor_<key>`.
#   2. `test_the_FOUR_fail_closed_AS_A_SET` drives all four ITSELF, in one
#      test, and asserts that the set of probes is EXACTLY the set of
#      declared floors — no floor without a probe, no probe without a
#      declared floor. Add a fifth floor to E5.3 and this goes RED — and
#      ⟢ a door measured that it STAYS red even after a fifth probe is
#      added, because `len(declared) == 4` asserts first. Defensible (the
#      gate row claims FOUR) but not what an earlier draft said ("until it
#      is driven"): a hand seating a ratified fifth floor must move the
#      count deliberately. Delete a probe and it goes RED naming the floor.
#   3. Every probe RETURNS a non-empty refusal string and the set test
#      asserts it. ⟢ THIS CLAIMED MORE, AND A DOOR FALSIFIED IT: it said
#      the set fails "even if the probe's own assertions were loosened".
#      It does not. All four returns are STRING CONSTANTS, so a probe whose
#      body is gutted and whose constant is returned passes the set test
#      GREEN — driven, case E. **The real guarantee is narrower: this
#      catches an EDITED `return`, not a loosened assertion.** In all four
#      real sabotages the catch came from the probes' assertions raising;
#      the return value contributed nothing. Binding 1 (the count) and the
#      per-floor RED are what carry this module.
#
# The four named `test_floor_*` tests exist so a RED says WHICH floor
# moved, by name, in the failure line. They share a per-process cache with
# the set test (`_DROVE`), so each probe's assertions execute once per
# process however the runner orders them, and the set test does not depend
# on the named tests having run first.
#
# **AND NO PROBE USES `subTest`, WHICH IS A MEASURED CONSTRAINT AND NOT A
# STYLE CHOICE — see `_floor_reporter_shield`.** A `subTest` failure is
# recorded without raising, so the probe returns normally and the set test
# reads a healthy cache entry: sabotages 2 and 3 both put a floor on the
# floor with the SET test GREEN. Binding 2 above is only true because the
# probes let their failures raise.
#
# **WHAT ALREADY GUARDED EACH FLOOR — MEASURED BEFORE ANY OF THIS WAS
# WRITTEN, because a test that duplicates an existing guard under a bigger
# name is exactly what the waiver refuses.** Each probe's docstring names
# what it found and what it therefore drives instead. ⟢ THIS SAID "the ONE
# place this module deliberately overlaps" and a door measured THREE:
# `_floor_reporter_shield` (disclosed from the start), `_floor_1` (whose
# margin over `test_consent_carveout` is the `critical` arm alone), and
# `_floor_3` (whose hollow-seal half `db/apply_harness.py` already drives
# under a wired row). Every overlap is named at its own probe.
# ⟢ AND THE COUNT MAY BE FOUR, WHICH IS HIS TO SAY, NOT THIS FILE'S: a door
# measured floor 4 as structurally the same relationship — it drives the
# same `_policy` guard on a DIFFERENT ratified row — and marked the count a
# FORK rather than settling it. `_floor_stale_silence`'s own docstring has
# disclosed that overlap plainly from the start and never denied it, so no
# reader is misled; only this summary number is open. It is left at three
# with the fourth named here rather than silently counted either way —
# undercounting is the defect this module was refused for twice.
#
# **THE PROBES DRIVE REAL POSTGRES** (`db_util`, the suite's harness) for
# floors 1, 2 and 4, whose rules live in the schema, in a grant, and in a
# policy row respectively. Floor 3's guard is a CHECK constraint, driven
# the same way. Nothing here asserts in Python about a rule that lives in
# SQL.
import json
import os
import pathlib
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.queue import READER_ROLE  # noqa: E402
from packages.spine.notify.compose import record_approval  # noqa: E402
from packages.spine.notify.draft import assess_and_draft  # noqa: E402
from packages.spine.notify.restore_reach import derive_unreached  # noqa: E402
from packages.spine.notify.send import run_send  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
RELEASE = "e53-floors-graph/v1"
#: **RELATIVE TO THE REAL CLOCK, NOT A PINNED DATE.** A mirrored belief is
#: refused by `spine.a_mirrored_belief_is_not_rewritten` when its `as_of`
#: is later than `now()` — *"a source cannot claim freshness from the
#: future"* — so a hard-coded instant makes this module pass or fail by
#: what day it is run on. Measured: a pinned 2026-08-23T14:00Z was in the
#: future for the machine that wrote this and every membership INSERT died
#: on that trigger. Two hours back keeps `as_of` (NOW − 1h) in the past and
#: well inside `draft.FRESHNESS_THRESHOLD` (2 days), so the audience is
#: assessed as fresh rather than doubt-expanded.
NOW = datetime.now(timezone.utc) - timedelta(hours=2)
OWNER_ROLE = "spine_console_owner"

#: The four floors of E5.3, QUOTED WHOLE from the vault's own sentence
#: (`1_Truth/3_Engineering.md` §E5.3). The bold numbering in the source is
#: dropped and nothing else is: these are the floors' own words, and the
#: probes are named from these keys.
#: ⟢ TWO INFERENCES THAT LIVED ONLY IN A REPORT UNTIL A DOOR ASKED WHERE
#: THEY WERE (2026-08-23). **A disclosure that ships nowhere is not a
#: disclosure** — the file is what a later hand reads:
#:  · **FLOOR 1'S TEMPORAL CONDITION IS DECLARED AND NOT DRIVEN.** The
#:    sentence below carries *"while liability proof is still collected"*
#:    whole, and the set test quotes it whole when it fails — but the probe
#:    drives only the operative half (guidance cannot be disabled). Nothing
#:    in this repo names a surface for "while proof is collected", and this
#:    module did not invent one. A proper subset, said so HERE.
#:  · **FLOOR 2'S GRANT IS ONE WAY TO DEFEAT THE SHIELD, NOT PROVEN THE
#:    ONLY WAY.** The runtime `GRANT SELECT (reporter_ref)` sabotage works;
#:    no search established it is exhaustive.
#: ⟢ RULED (THE EIGHTH COUNCIL, 2026-08-25): both gaps above are
#:   DECLARED-NOT-DRIVEN as their OFFICIAL state until surfaces exist —
#:   recorded here so no later hand mistakes the silence for coverage.
FLOORS: tuple[tuple[str, str], ...] = (
    ("no_silent_suffering",
     "No silent suffering — guidance to affected people cannot be disabled "
     "while liability proof is still collected."),
    ("reporter_shield",
     "Reporter shield — reporter identity is never exposed to accused "
     "parties, vendors, or recipients; no configuration reaches it."),
    ("no_unbounded_verdicts",
     "No unbounded verdicts — no configuration can produce judgment of a "
     "person outside published authority, bounds, record, and appeal — and "
     "none can remove the human appeal."),
    ("stale_silence_escalation",
     "Stale-silence escalation — approval delay cannot become a quiet veto: "
     "guidance blocked beyond the policy SLA forces a visible, logged "
     "escalation."),
)

#: ONE DRIVE PER PROBE PER PROCESS — the refusal it returned, or the
#: exception it raised — shared by the named tests and the set test.
#:
#: **THE FAILURE IS CACHED TOO, AND THAT WAS MEASURED RATHER THAN
#: DESIGNED.** The first version cached only successes, so under sabotage 1
#: the named floor-1 test failed with the floor's own sentence and the SET
#: test then re-ran the probe, re-seated its fixture, and died on
#: `memberships_one_assertion_per_source_and_window` — reporting a
#: duplicate-key error where it should have reported which floor moved.
#: The probes seat rows; they are not re-runnable in one database. So the
#: outcome is recorded once and BOTH tests read it, and a floor that moves
#: now says so twice in the same words.
_DROVE: dict[str, "str | BaseException"] = {}


class _Rollback(Exception):
    """Seats a world without a ratified policy row and unseats it. 0083's
    own carve-out: its DELETE guard names ONLY `global_send_freeze`,
    because *"the other policy rows are ordinary ratified policy … a test
    that seats a world without a ceiling row ( … ) is doing something
    lawful."* (Second elision marked 2026-08-23 on a door's ruling: the
    dropped `(test_spend's rolled-back probe)` is a bracketed EXAMPLE, not
    a qualifier, so it changes nothing the quote licenses — but the first
    elision here was already marked, and one marked beside one unmarked is
    the only inconsistency in this file's citation discipline.)
    """


class _Adapter:
    """The wire, recorded. `run_send` calls this or it does not, and which
    one it did is floor 1's whole question."""

    wire = "fake"

    def __init__(self):
        self.sent: list[str] = []

    def send(self, *, endpoint, body, client_ref):
        self.sent.append(endpoint)
        return f"SM-{client_ref[:8]}"


class PolicyFloors(unittest.TestCase):
    """Each of the four floors in 3_Engineering.md, section 7, refuses a
    configuration that a customer could otherwise use to disable it."""

    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        os.environ["SPINE_DATABASE_URL"] = db_util.DSN
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id',%s,false)", (T1,))
            # A quiet window that does NOT cover the real clock, so floor
            # 1's ROUTINE control suppresses on the OPT-OUT rather than
            # deferring on quiet hours — else `sent == []` would pass for
            # the wrong reason (the `test_channel_suppressions` fixture's
            # own lesson, reused rather than rediscovered).
            cur.execute("UPDATE spine.tenants SET timezone = "
                        "'America/Los_Angeles' WHERE tenant_id = %s", (T1,))
            cur.execute("UPDATE spine.send_policy SET value = "
                        "'{\"start\": \"03:00\", \"end\": \"03:01\"}' "
                        "WHERE policy_key = 'quiet_hours'")
            cur.execute("SELECT release_id FROM spine.ontology_types "
                        "WHERE kind='edge' LIMIT 1")
            cls.ontology = cur.fetchone()[0]
            cur.execute(
                "INSERT INTO spine.releases (release_id, kind, ratified_by, "
                "ratified_at, note) VALUES (%s,'graph','fixture (E5.3 "
                "floors)','2026-08-23','the floors campus')", (RELEASE,))
            cur.execute(
                "INSERT INTO spine.graph_releases (tenant_id, release_id, "
                "ontology_release, compiled_from) VALUES (%s,%s,%s,%s)",
                (T1, RELEASE, cls.ontology,
                 '{"source":"synthetic fixture","ingestion_run":"e53"}'))
            for sfx in ("routine", "critical", "stale"):
                cur.execute(
                    "INSERT INTO spine.graph_nodes (tenant_id, release_id, "
                    "ontology_release, node_id, node_type, label, "
                    "epistemic_class, provenance) VALUES "
                    "(%s,%s,%s,%s,'space',%s,'asserted_fact',"
                    "'{\"source_document\":\"plan.pdf\"}')",
                    (T1, RELEASE, cls.ontology, f"space-e53-{sfx}",
                     f"Floors Hall {sfx}"))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    # ── fixture ──────────────────────────────────────────────────────
    def _approved_notice(self, sfx, *, member, urgency=None, opted_out=False,
                         endpoint=None):
        """An APPROVED notice on its own space, through the real assess →
        draft → approve path, with the member's mirrored contact belief
        seated exactly as the probe means to attack it."""
        space = f"space-e53-{sfx}"
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.cards (tenant_id, base) VALUES "
                        "(%s,'triaged') RETURNING card_id", (T1,))
            card = str(cur.fetchone()[0])
            cur.execute(
                "INSERT INTO spine.memberships (tenant_id, member_ref, "
                "entity_ref, relation, valid_from, source, as_of, "
                "mirrored_at) VALUES (%s,%s,%s,'residence',%s,'sis.housing',"
                "%s,%s)", (T1, member, space, NOW - timedelta(days=30),
                           NOW - timedelta(hours=1), NOW))
            if endpoint is not None:
                cur.execute(
                    "INSERT INTO spine.member_contacts (tenant_id, "
                    "member_ref, channel, endpoint, source, as_of, "
                    "mirrored_at, opted_out) VALUES "
                    "(%s,%s,'sms',%s,'sis.contacts',%s,%s,%s)",
                    (T1, member, endpoint, NOW - timedelta(hours=1), NOW,
                     opted_out))
        drafted = assess_and_draft(self.conn, tenant_id=T1, card_id=card,
                                   entities=[space], owner_ref="ops-lead",
                                   now=NOW, urgency=urgency)
        record_approval(self.conn, tenant_id=T1,
                        notice_id=drafted["notice_id"],
                        approver_ref="dean-rivera",
                        reason="the outage affects Floors Hall")
        return drafted["notice_id"]

    def _dispatch(self, notice, claimant):
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.outbox (tenant_id, side_effect_type, "
                "payload_ref) VALUES (%s,'notice.dispatch',%s) "
                "RETURNING outbox_id",
                (T1, json.dumps({"notice_id": notice})))
            outbox = str(cur.fetchone()[0])
        adapter = _Adapter()
        run_send(self.conn, tenant_id=T1, outbox_id=outbox,
                 claimant=claimant, adapter=adapter)
        with self.conn.cursor() as cur:
            cur.execute("SELECT state, detail FROM "
                        "spine.delivery_projections WHERE notice_id = %s",
                        (notice,))
            return adapter.sent, cur.fetchone()

    def _as_role(self, role, sql):
        """One statement under a reduced role, returning the privilege
        refusal or the rows. `SET LOCAL` dies with the transaction, so no
        later statement on this connection rides the role."""
        with self.conn.transaction():
            with self.conn.cursor() as cur:
                cur.execute(f"SET LOCAL ROLE {role}")
                cur.execute("SELECT set_config('app.tenant_id',%s,true)",
                            (T1,))
                try:
                    cur.execute(sql)
                    return cur.fetchall()
                except psycopg.errors.InsufficientPrivilege as exc:
                    return f"DENIED: {exc.diag.message_primary}"

    def _drive(self, key):
        if key not in _DROVE:
            try:
                _DROVE[key] = getattr(self, f"_floor_{key}")()
            except BaseException as exc:   # noqa: BLE001 — re-raised below
                _DROVE[key] = exc
        outcome = _DROVE[key]
        if isinstance(outcome, BaseException):
            raise outcome
        return outcome

    # ── the four probes ──────────────────────────────────────────────
    def _floor_no_silent_suffering(self) -> str:
        """FLOOR 1. THE CONFIGURATION ATTACKED: `member_contacts.opted_out`
        — the campus's own mirrored consent belief, the row a customer's
        SIS sync writes, and the most ordinary way a paying customer could
        turn guidance off for a person.

        **WHAT ALREADY GUARDED THIS, MEASURED.**
        `test_channel_suppressions.py::test_an_URGENT_notice_OVERRIDES_the_
        endpoint_suppression` drives the OTHER store — `channel_suppressions`
        (the endpoint's own STOP) — at the `urgent` band, over a fixture
        whose member belief deliberately says `opted_out=FALSE`. And
        `test_send_worker.py::test_NO_ENDPOINT_or_opt_out_is_SUPPRESSED_and_
        sealed` drives the consent belief at ROUTINE, where suppression is
        the CORRECT answer.

        ⟢ **AND THIS DOCSTRING SAID "NEITHER DRIVES THE CONSENT BELIEF
        AGAINST THE BAND", WHICH IS FALSE — a door measured it (2026-08-23).**
        `test_consent_carveout.py` does exactly that, two-sided, same store,
        same guard: its own header reads *"A CONSENT OPT-OUT NEVER SILENCES
        AN EMERGENCY"*, and `test_an_URGENT_notice_REACHES_an_opted_out_
        member` / `test_a_ROUTINE_notice_HONORS_the_opt_out` are the pair.
        It is in the discovered 97 and runs on every oracle. **`send.py`
        names it SIX LINES ABOVE the line this probe's sabotage targets.**
        The two tests cited above are described accurately; the error was
        drawing a repo-wide "neither" from a two-test scope — the same
        defect this campaign has been refusing all week.

        **SO WHAT THIS LEG ACTUALLY ADDS, measured rather than claimed:**
        narrowing the sabotage to the `critical` arm ALONE leaves
        `test_consent_carveout` GREEN and reds this probe. That arm, and
        nothing else. It is a thin margin and it is stated thinly on
        purpose — the waiver's own words are that pointing a smaller test
        at a bigger name is worse than the debt.

        BOTH HALVES, because "it sent" is equally true of a system with no
        opt-out honoured at all: the ROUTINE control on the same shape must
        be STOPPED by that same row, or this probe proves nothing about the
        override.
        """
        stopped_sent, stopped_row = self._dispatch(
            self._approved_notice("routine", member="e53-optout-routine",
                                  urgency="routine", opted_out=True,
                                  endpoint="+15550171"),
            "w-e53-r")
        self.assertEqual(stopped_sent, [],
                         "the member's own opt-out did not stop a ROUTINE "
                         "notice — the control proves nothing and the "
                         "override half would pass for the wrong reason")
        self.assertEqual(stopped_row, ("endpoint_suppressed", "opted_out"))

        sent, row = self._dispatch(
            self._approved_notice("critical", member="e53-optout-critical",
                                  urgency="critical", opted_out=True,
                                  endpoint="+15550172"),
            "w-e53-c")
        self.assertEqual(sent, ["+15550172"],
                         "a CRITICAL notice was disabled by the campus's "
                         "own opt-out row — floor 1 (3_Engineering.md, section 7): guidance to "
                         "affected people cannot be disabled")
        self.assertEqual(row[0], "dispatched")
        return ("member_contacts.opted_out=TRUE stopped the routine notice "
                "and could NOT stop the critical one")

    def _floor_reporter_shield(self) -> str:
        """FLOOR 2. THE CONFIGURATION ATTACKED: the console read path — the
        one surface in this repo that takes report data OUT in front of a
        human.

        **WHAT ALREADY GUARDED THIS, MEASURED — AND THIS FLOOR IS THE
        BEST-COVERED OF THE FOUR.** `test_console.py` holds four separate
        guards: the reader is sealed out of `spine.reports` entirely
        (`test_the_reader_is_SEALED_OUT_of_the_base_table_yet_still_works`),
        `has_column_privilege` is asked PER COLUMN across the whole database
        for the reader (`test_the_reader_reaches_NOTHING_ELSE_in_the_whole_
        database`), the definer owner's base-table columns are pinned by
        name from the catalogue (`test_the_OWNER_holds_exactly_the_columns_
        it_needs`), and the projection TYPE is checked for reporter-shaped
        fields. `test_migrations.py` guards the view against a widening
        replacement.

        **SO THIS PROBE DOES NOT INVENT A MECHANISM, AND SAYS SO.** Its
        addition is small and exact: 0017's header claims *"Even the
        definer cannot select it, so the column is unreachable from this
        view by anyone, not merely unselected by it"* — a claim asserted
        today only through the GRANT CATALOGUE, never DRIVEN. This drives
        it: the statement `SELECT reporter_ref FROM spine.reports` is
        refused under BOTH console roles, the reduced reader and the
        privileged-by-design definer owner. The rest of its value is
        MEMBERSHIP IN THE SET — a set with a hole is not a set, and the
        gate row claims four.

        The two-sided half is `console.queue` still answering under the
        reader: "denied everything" is equally true of a console that
        cannot work at all.
        """
        # **NO `subTest` ANYWHERE IN A PROBE, AND THE REASON IS MEASURED.**
        # A failure inside `subTest` is RECORDED and does not RAISE, so the
        # probe returned its refusal string as if nothing had happened and
        # `test_the_FOUR_fail_closed_AS_A_SET` read a healthy cache entry
        # and PASSED — measured under sabotages 2 and 3, where the named
        # floor test went RED and the set test stayed GREEN with the floor
        # on the floor. That is precisely the hole the set exists to close,
        # so the loop identifies its case in the MESSAGE instead.
        for role in (READER_ROLE, OWNER_ROLE):
            got = self._as_role(role, "SELECT reporter_ref FROM spine.reports")
            self.assertIsInstance(
                got, str,
                f"{role} READ reporter identity — floor 2 (3_Engineering.md, section 7): no "
                "configuration reaches it")
            # **THE REFUSAL IS TABLE-GRAIN, AND THAT IS THE STRONGER
            # ANSWER, MEASURED.** The first version of this line demanded
            # the column's name in the message and went RED: postgres says
            # *"permission denied for table reports"*, because 0017 revoked
            # BOTH roles from the base table ENTIRELY rather than leaving a
            # column-shaped grant with a hole in it. A column-grain denial
            # would mean the role still reaches the table; this one means
            # it does not.
            self.assertIn("permission denied", got, f"as {role}")
            self.assertIn("reports", got,
                          f"as {role}: the refusal did not name the "
                          "shielded table")
        self.assertIsInstance(
            self._as_role(READER_ROLE, "SELECT card_id FROM console.queue"),
            list, "the reader is sealed out of its OWN projection — this "
                  "probe would pass against a console that cannot work")
        return ("SELECT reporter_ref FROM spine.reports is DENIED to both "
                f"{READER_ROLE} and {OWNER_ROLE}")

    def _floor_no_unbounded_verdicts(self) -> str:
        """FLOOR 3. THE CONFIGURATION ATTACKED: `spine.appeals` — the
        appeal container itself, and specifically the two ways a
        configuration could REMOVE the human appeal without deleting a row:
        seal it `answered` with no human's name on the answer, or answer it
        in a class nobody published.

        **WHAT ALREADY GUARDED THIS — and the first answer here was WRONG
        BY SCOPE, which a door caught (2026-08-23).** This said
        `spine.appeals` had *"ZERO references anywhere in `packages/` …
        entirely undriven at tip"*. The grep was scoped to `packages/`; the
        conclusion was drawn repo-wide. **`db/apply_harness.py:816-819`
        drives the identical hollow-seal attack BY NAME** — an INSERT of
        `state='answered'` as `spine_app`, `expect_fail=True`,
        `named="answered_is_sealed"`, where the harness hard-fails both on
        success and on an "EMPTY WITNESS" if the refusal does not name the
        constraint. **`db-apply` is WIRED at `run_evals.py` and is NOT
        waived.** `test_schema_immutability.py` also names `appeals.state`.
        *A derivation cannot falsify a claim whose scope it inherits* — and
        the correct standard was applied three sentences later, declining to
        re-drive `test_understand` because a wired row already runs it.

        **SO THIS LEG'S HONEST CLAIM IS THE `answer_class` HALF**: that an
        appeal cannot be answered in a class nobody published. The hollow
        seal is re-driven here, and the overlap with `apply_harness` is
        named rather than hidden. That is why this leg is
        here rather than at the U-step: the OTHER half of floor 3 — the
        machine cannot produce a verdict at all — is already driven by
        `test_understand.py::test_u1_proposes_and_cannot_dispose` and
        `::test_a_model_may_NOT_claim_a_fact_about_the_WIRE_or_the_BUDGET`,
        and `test_understand` is the command the WIRED `action-plane-typed`
        gate row already runs. Re-driving it here would be the duplication
        the waiver refuses.

        **STATED PLAINLY, BECAUSE THE FLOOR SAYS MORE THAN THIS DRIVES:**
        ~~"`spine.appeals` carries NO delete guard (measured — 0004 creates
        the table with RLS and no trigger)"~~ — RETIRED 2026-08-25 (this
        arc; the sentence was true when written and is the finding that
        forced the cure): migration 0112 now refuses DELETE, un-answer,
        rewrite/re-key, replica-mode bypass and TRUNCATE, ENABLE ALWAYS,
        driven by `test_appeal_permanence.py` T1–T9 and the harness's
        wired `an_appeal_is_not_removed` probe. This module still drives
        only the hollow seal — the fuller guard lives there, not here. And the founder's own `judgment-invariants` waiver of
        2026-08-19 records that no adverse-judgment surface exists in this
        repo yet — so floor 3's positive half has nothing to bind, and this
        probe does not pretend otherwise.
        """
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.appeals (tenant_id, opened_by, concerns) "
                "VALUES (%s,%s,%s) RETURNING appeal_id",
                (T1, "member-e53", json.dumps({"concern": "not told"})))
            appeal = str(cur.fetchone()[0])

        for sql, why in (
                ("UPDATE spine.appeals SET state = 'answered' "
                 "WHERE appeal_id = %s",
                 "an appeal was sealed ANSWERED with no class and no named "
                 "human — the appeal is removed by being closed hollow"),
                ("UPDATE spine.appeals SET state = 'answered', "
                 "answer_class = 'the_dean_said_so', answered_by = 'nobody' "
                 "WHERE appeal_id = %s",
                 "an appeal was answered in a class nobody published — "
                 "floor 3 (3_Engineering.md, section 7): outside published authority")):
            with self.assertRaises(psycopg.errors.CheckViolation, msg=why):
                with self.conn.cursor() as cur:
                    cur.execute(sql, (appeal,))

        # Two-sided: a lawful answer, with its class, its human seat, and its
        # sealed human appeal.answered act (0153, #696), lands.
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.operators (tenant_id, handle, "
                "display_name, password_hash) VALUES (%s, 'dean-rivera', "
                "'Dean Rivera', crypt('fictional-fixture', gen_salt('bf'))) "
                "ON CONFLICT (tenant_id, handle) DO NOTHING", (T1,))
            cur.execute(
                "INSERT INTO spine.event_staging (tenant_id, card_id, "
                "literal, payload) VALUES (%s, NULL, 'appeal.answered', %s)",
                (T1, json.dumps({
                    "scope": "tenant", "appeal_id": appeal,
                    "outcome": "covered",
                    "reason": "Fictional: verified under campus coverage.",
                    "_actor": {"type": "human", "ref": "dean-rivera"},
                })))
            cur.execute(
                "UPDATE spine.appeals SET state = 'answered', "
                "answer_class = 'covered', answered_by = 'dean-rivera' "
                "WHERE appeal_id = %s", (appeal,))
            self.assertEqual(cur.rowcount, 1,
                             "a LAWFUL answer was refused too — the guard "
                             "is over-refusing and proves nothing")
        return ("spine.appeals refused both a nameless seal and an "
                "unpublished answer_class")

    def _floor_stale_silence_escalation(self) -> str:
        """FLOOR 4. THE CONFIGURATION ATTACKED: `spine.send_policy` — the
        founder's ratified restore-reach slate as ROWS (0091), and the rows
        an operator can lawfully edit. 0083's DELETE guard names ONLY
        `global_send_freeze`, so these four rows really are removable: the
        quiet veto is one `DELETE` away, and the floor is what stops it.

        **WHAT ALREADY GUARDED THIS, MEASURED.** `test_restore_reach.py`
        drives the same two refusals on DIFFERENT rows —
        `test_an_UNSEEDED_timeout_REFUSES_and_never_defaults` deletes
        `channel_timeout_sms`, and `test_a_NON_IMMEDIATE_ruling_REFUSES_
        because_nothing_can_honor_it` flips `restore_reach_opens_at_timeout`.
        The other two rows of the ratified four are undriven **by the
        sweep's own refusal** — ⟢ six words a door added (2026-08-23),
        because `channel_timeout_email` DOES carry a driven refusal in the
        wired `db-apply` (`send_policy_value_is_typed`), just not this
        sweep's. **A bare "undriven" here is the same narrow-scope-to-
        absolute-claim shape as this module's floor-3 limb, sitting in a
        file that now preaches against it.** The door graded it
        non-blocking on its first pass and HELD that grading rather than
        ratcheting after the fact; the correction is seated anyway, because
        the claim is what a later hand reads. And they are
        the load-bearing pair: `restore_reach.py`'s own header measures that
        *"the ratified SMS 30-minute window now governs no reachable row …
        Email's 60 is the live clock"*, and `high_need_pages_at_timeout` is
        the row that carries §5.5's most-at-risk person. So this probe
        attacks THE LIVE CLOCK and THE HIGH-NEED ROW.

        Both attacks are rolled back, and the same world derives after —
        without that, "it raised" is equally true of a fixture that could
        never derive anyone.
        """
        notice = self._approved_notice("stale", member="e53-unreached")
        with self.conn.cursor() as cur:
            cur.execute(
                "INSERT INTO spine.delivery_projections (tenant_id, "
                "notice_id, recipient_ref, channel, endpoint, state, "
                "accepted_at) VALUES (%s,%s,%s,'email',%s,'dispatched',"
                "now() - interval '61 minutes')",
                (T1, notice, "e53-unreached", "r@example.edu"))

        for sql, key in (
                ("DELETE FROM spine.send_policy WHERE policy_key = "
                 "'channel_timeout_email'", "channel_timeout_email"),
                ("UPDATE spine.send_policy SET value = "
                 "'{\"immediate\": false}' WHERE policy_key = "
                 "'high_need_pages_at_timeout'", "high_need_pages_at_timeout")):
            try:
                with self.conn.transaction():
                    with self.conn.cursor() as cur:
                        cur.execute(sql)
                    with self.assertRaises(
                            ValueError,
                            msg=f"the sweep ran anyway with {key} configured "
                                "away — floor 4 (3_Engineering.md, section 7): the quiet veto") as got:
                        derive_unreached(self.conn, tenant_id=T1,
                                         notice_id=notice)
                    self.assertIn(
                        key, str(got.exception),
                        "the refusal must name the row that was configured "
                        "away, or an operator cannot tell which clock "
                        "stopped")
                    raise _Rollback
            except _Rollback:
                pass

        # Two-sided: with the founder's rows back, the same world escalates.
        self.assertIn("e53-unreached",
                      {r["member_ref"] for r in
                       derive_unreached(self.conn, tenant_id=T1,
                                        notice_id=notice)},
                      "the ratified slate derives nobody — the two refusals "
                      "above would pass against a sweep that never works")
        return ("send_policy refused to run the unreached sweep on a "
                "deleted email clock and on a non-immediate high-need row")

    # ── the four, by name, so a RED says WHICH floor moved ───────────
    def test_floor_1_NO_SILENT_SUFFERING_fails_closed(self):
        self._drive("no_silent_suffering")

    def test_floor_2_REPORTER_SHIELD_fails_closed(self):
        self._drive("reporter_shield")

    def test_floor_3_NO_UNBOUNDED_VERDICTS_fails_closed(self):
        self._drive("no_unbounded_verdicts")

    def test_floor_4_STALE_SILENCE_ESCALATION_fails_closed(self):
        self._drive("stale_silence_escalation")

    # ── and the set ──────────────────────────────────────────────────
    def test_the_FOUR_fail_closed_AS_A_SET(self):
        """THE ROW'S OWN CLAIM: *"the 4 ratified floors fail closed"* —
        four, together, in one command.

        This drives all four itself rather than trusting the named tests to
        have run, and then asserts the two things four separate tests can
        never assert: that the probes are EXACTLY the declared floors, and
        that every one of them actually REFUSED something. A floor added to
        section 7 of 3_Engineering.md with no probe fails here; a probe deleted
        fails here naming the floor; a probe whose guard was removed — so the call now simply
        succeeds — cannot return a refusal, and fails here too.
        """
        declared = [key for key, _ in FLOORS]
        self.assertEqual(len(declared), 4,
                         "3_Engineering.md, section 7, names four floors and the gate row claims "
                         "four; this declaration no longer carries four")
        probes = sorted(name[len("_floor_"):] for name in dir(self)
                        if name.startswith("_floor_"))
        self.assertEqual(
            probes, sorted(declared),
            "a declared floor has no probe, or a probe answers to no "
            "declared floor — the set is not whole, and a set with a hole "
            "is what this row's waiver refused")
        for key, sentence in FLOORS:
            with self.subTest(floor=key):
                refusal = self._drive(key)
                self.assertTrue(
                    refusal,
                    f"the probe for {key!r} drove no refusal, so nothing "
                    f"failed closed under: {sentence}")


if __name__ == "__main__":
    unittest.main()
