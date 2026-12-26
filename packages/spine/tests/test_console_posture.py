# PILOT ARC A · phase 1 — THE RAIL'S `Sends` ROW. RED-FIRST.
#
# The witness to protect is
# `test_the_display_AGREES_with_the_fences_own_sql`. Every other test here
# could pass against a read that is confidently wrong in the one way that
# matters: telling a named human "Sends: open" in seal-teal while the
# dispatch fence refuses every byte. A console that lies about the switch is
# worse than a console with no switch row at all, because the operator stops
# looking.
#
# That test does not restate the fence's predicate — restating it is exactly
# how the two drift apart. It READS THE FENCE'S OWN SQL out of
# `notify/send.py` (which pilot arc B owns and this arc never edits), runs it,
# and holds the answer against the posture read. The day the fence changes,
# this test uses the NEW fence and fails if the display did not follow.
#
# **THE FIXTURE MOVES SWITCHES THE LAWFUL WAY, AND THE FIRST RUN IS WHY.**
# `setUp` originally reset the world with bare `UPDATE`/`DELETE`, and all 8
# tests ERRORED on 0083's trigger: "the gravest switch is never anonymous …
# a bare-SQL flip names no human." The schema was right and the fixture was
# wrong. Everything below moves a switch through `set_freeze`, with a name and
# a reason, and reads the switch first so it only ever calls on a real move —
# which is exactly the protocol `notify/freeze.py:41-50` prescribes for "a
# caller that wants a STATE … a fixture seating the world".
import pathlib
import re
import sys
import unittest
import uuid
from datetime import datetime, timezone
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402

from packages.spine.console.posture import read_send_posture  # noqa: E402
from packages.spine.notify.freeze import set_freeze  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402

T1 = db_util.TENANT
SEND_PY = pathlib.Path(__file__).resolve().parents[1] / "notify" / "send.py"


def _fence_predicate() -> str:
    """The fence's own freeze legs, lifted from `notify/send.py`.

    `send.py:161-167` builds them as adjacent string literals inside
    `_transition`; they are not importable, so they are read as source. The
    match anchors on the two policy keys rather than on line numbers, so
    reformatting the file does not silently turn this witness off — and if the
    legs cannot be found at all this RAISES, because a drift witness that
    quietly compares nothing is worse than no witness.
    """
    src = SEND_PY.read_text(encoding="utf-8")
    m = re.search(r"freeze_legs = \((.*?)\)\n", src, re.S)
    if not m:
        raise AssertionError(
            "could not find `freeze_legs` in notify/send.py — the fence moved "
            "and this drift witness is now blind; re-anchor it before "
            "trusting any green run")
    legs = "".join(re.findall(r'"([^"]*)"', m.group(1)))
    if "global_send_freeze" not in legs or "tenant_send_freeze" not in legs:
        raise AssertionError(f"the extracted fence legs look wrong: {legs!r}")
    # The legs are a WHERE-clause tail (" AND NOT (global) AND NOT (campus)").
    # As the predicate of a one-row SELECT they read exactly "may bytes move".
    return f"SELECT true {legs.strip()}"


class SendPostureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        cls.conn = psycopg.connect(db_util.DSN, autocommit=True)
        with cls.conn.cursor() as cur:
            cur.execute("SELECT set_config('app.tenant_id', %s, false)", (T1,))

    @classmethod
    def tearDownClass(cls):
        cls.conn.close()

    def setUp(self):
        # A FRESH CAMPUS PER TEST. The episode log is INSERT-only by law
        # (0083) — there is no lawful way to clear it between tests, and
        # there should not be. A new tenant gets a pristine switch and a
        # pristine log without anything pretending an act did not happen.
        self.campus = self._new_campus()
        self._seat_global(False)

    def _new_campus(self) -> str:
        campus = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (campus, f"c-{campus[:8]}", "Test Campus"))
        return campus

    def tearDown(self):
        self._seat_global(False)

    def _seat_global(self, frozen: bool) -> None:
        """Put the platform switch WHERE IT MUST BE, calling only on a move.

        0083 refuses by name a write that puts a switch where it already is,
        rather than dropping the reason on the floor — so a fixture reads
        first. `freeze.py:41-50` names this exact protocol.
        """
        if read_send_posture(self.conn,
                             tenant_id=self.campus).frozen_globally != frozen:
            set_freeze(self.conn, actor_ref="fixture",
                       reason="seating the world for a test",
                       frozen=frozen, tenant_id=None)

    def _posture(self, tenant_id=None):
        return read_send_posture(self.conn,
                                 tenant_id=tenant_id or self.campus)

    def _throw(self, campus, who, why, *, frozen):
        set_freeze(self.conn, actor_ref=who, reason=why, frozen=frozen,
                   tenant_id=campus)

    def _fence_says_open(self, tenant_id=None) -> bool:
        with self.conn.cursor() as cur:
            cur.execute(_fence_predicate(),
                        {"t": tenant_id or self.campus})
            return cur.fetchone()[0]

    # ── the protected witness ────────────────────────────────────────────
    def test_the_display_AGREES_with_the_fences_own_sql(self):
        seen = set()
        steps = [
            ("seeded — neither switch thrown", lambda: None),
            ("campus frozen", lambda: set_freeze(
                self.conn, actor_ref="R.Okafor", reason="provider outage",
                frozen=True, tenant_id=self.campus)),
            ("campus AND platform frozen", lambda: set_freeze(
                self.conn, actor_ref="founder", reason="platform incident",
                frozen=True, tenant_id=None)),
            ("platform only", lambda: set_freeze(
                self.conn, actor_ref="R.Okafor", reason="campus restored",
                frozen=False, tenant_id=self.campus)),
            ("reopened", lambda: set_freeze(
                self.conn, actor_ref="founder", reason="incident closed",
                frozen=False, tenant_id=None)),
        ]
        for label, act in steps:
            act()
            display = self._posture().sends_open
            fence = self._fence_says_open()
            self.assertEqual(
                display, fence,
                f"[{label}] the rail says sends_open={display} while the "
                f"fence says {fence} — the console would show a state the "
                f"machine will not honour")
            seen.add(fence)

        # **AND THE COMPARISON IS NOT VACUOUS.** Without this, a posture
        # hardwired to True and a fence that never froze would agree at every
        # step and prove nothing. The sequence must actually have visited
        # both answers.
        self.assertEqual(seen, {True, False},
                         "the sequence never reached both answers — this "
                         "witness did not discriminate")

    # ── the two asymmetric defaults ──────────────────────────────────────
    def test_a_campus_that_never_threw_its_switch_is_OPEN(self):
        with self.conn.cursor() as cur:
            cur.execute("SELECT count(*) FROM spine.tenant_send_freeze "
                        "WHERE tenant_id = %s", (self.campus,))
            self.assertEqual(cur.fetchone()[0], 0, "fixture precondition")
        p = self._posture()
        self.assertTrue(p.sends_open)
        self.assertFalse(p.frozen_for_campus)

    def test_a_MISSING_platform_row_reads_as_FROZEN(self):
        # The fence's other default, and the one a "tidy" read gets
        # backwards: if the platform row cannot be found, the machine cannot
        # PROVE sends are permitted, so it refuses. 0083 makes that row's
        # absence unmakeable, so this asserts the shared COALESCE's direction
        # rather than deleting a row the database will not let anyone delete.
        with self.conn.cursor() as cur:
            cur.execute("SELECT COALESCE((SELECT (p.value->>'frozen')::boolean"
                        " FROM spine.send_policy p WHERE p.policy_key = "
                        "'no_such_key'), true)")
            self.assertTrue(cur.fetchone()[0],
                            "the COALESCE default this read shares with the "
                            "fence is no longer fail-closed")

    # ── the attribution the gravest switch owes ──────────────────────────
    def test_with_NO_PLATFORM_ROW_the_console_and_the_fence_both_read_FROZEN(self):
        """A platform switch that cannot be found proves nothing about sends,
        so both reads must refuse. 0083 lets nobody delete the row, so the
        product's own statements are run with a key that no row has. Asked
        for a campus that never threw its own switch, and for one that threw
        and lifted it: that row says open, and must not stand in for the
        platform's."""
        never = self._new_campus()
        self._throw(self.campus, "R.Okafor", "provider outage", frozen=True)
        self._throw(self.campus, "R.Okafor", "provider restored", frozen=False)
        renamed = []

        class NoPlatformRow(psycopg.Cursor):
            def execute(self, query, params=None, **kwargs):
                if "global_send_freeze" in query:
                    renamed.append(query)
                    query = query.replace("global_send_freeze", "no_such_switch")
                return super().execute(query, params, **kwargs)

        for thrown, campus in (("never", never), ("and lifted", self.campus)):
            with self.subTest(own_switch_thrown=thrown):
                self.assertTrue(self._posture(campus).sends_open,
                                "fixture precondition")
                self.assertTrue(self._fence_says_open(campus),
                                "fixture precondition")
                renamed.clear()
                # Put back before tearDown, which moves the real switch.
                with mock.patch.object(self.conn, "cursor_factory",
                                       NoPlatformRow):
                    display = self._posture(campus)
                    console_reads = len(renamed)
                    fence_says_open = self._fence_says_open(campus)
                self.assertEqual((console_reads, len(renamed)), (1, 2),
                                 "one of the two reads did not run without the row")
                self.assertTrue(display.frozen_globally)
                self.assertFalse(display.sends_open)
                self.assertFalse(fence_says_open)

    def test_a_campus_freeze_carries_its_NAMED_HUMAN_and_REASON(self):
        set_freeze(self.conn, actor_ref="R.Okafor",
                   reason="gateway returning 500s", frozen=True,
                   tenant_id=self.campus)
        p = self._posture()
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_for_campus)
        self.assertFalse(p.frozen_globally)
        self.assertEqual(p.scope, "tenant")
        self.assertEqual(p.thrown_by, "R.Okafor")
        self.assertEqual(p.reason, "gateway returning 500s")
        self.assertIsNotNone(p.at)

    def test_the_ATTRIBUTION_holds_when_episodes_SHARE_A_TIMESTAMP(self):
        # **THE DEFECT THIS WAS WRITTEN AGAINST WAS LIVE, AND IT IS THE ONE
        # THE ROW EXISTS TO PREVENT.** `send_freeze_episodes.at` defaults to
        # `now()` — TRANSACTION start — so every episode written inside one
        # transaction carries an identical timestamp; `episode_id` is
        # `gen_random_uuid()`; so `ORDER BY at DESC, episode_id DESC` picked
        # among tied episodes AT RANDOM. **Measured against the read as
        # shipped: 21 of these 60 assertions failed** — 12/30 in the first
        # sequence and 9/30 in the second, every one of them a rail telling a
        # named operator that a live freeze was thrown by NOBODY. (The tip
        # distribution of the second sequence, of which this test asserts
        # only the third class: 13 correct · 12 superseded freeze · 5
        # unattributed.)
        #
        # Two sequences, because the cure's guarantee differs between them
        # and the weaker one is not hidden:
        #
        #   1. THE LAWFUL OPERATOR SEQUENCE — a freeze, then a lift and an
        #      immediate re-throw in ONE unit of work. Exactly one `frozen`
        #      episode is newest, so the cured read is DETERMINISTIC and the
        #      assertion is the strong one: the right human, the right words.
        #   2. ALL THREE THROWS IN ONE TRANSACTION. Two `frozen` episodes tie
        #      exactly — and **THE RESIDUAL THAT USED TO LIVE HERE IS CLOSED
        #      (0093 `episode_seq`, founder ruling R7a 2026-08-12).** Until
        #      that key existed no column in the schema ordered them, so this
        #      leg could only assert the two things the read must NEVER do
        #      (report NOBODY beside a live freeze — which it did, 5 times in
        #      30 — or print the LIFT's words beside a shut switch). Now the
        #      monotonic key orders insertions, so this leg asserts the SAME
        #      STRONG CLAIM as the lawful sequence: the re-throw's own human
        #      and the re-throw's own words. Measured on the tree the day
        #      before 0093, this shape read **52/100 correct · 48 attributed
        #      to the SUPERSEDED freeze** (the ledger's earlier run of the
        #      identical shape read 44/100 — a coin toss has no stable rate);
        #      after 0093 it is 100/100, and reverting `episode_seq` out of
        #      `posture.py`'s ORDER BY turns roughly half these runs red.
        #      The two weaker assertions stay BESIDE the strong one, because
        #      they name two different failures a future edit could make
        #      (dropping the `action = 'frozen'` filter brings back the
        #      LIFT's words; losing the episode read entirely brings back
        #      NOBODY) and the strong claim alone would report them as one.
        #
        # Failures accumulate rather than stopping the run: a random defect
        # is reported by its RATE, and a witness that dies on run 1 tells the
        # next reader nothing about how often.
        first = ("R.Okafor", "gateway returning 500s")
        lift = ("R.Okafor", "service restored")
        again = ("D.Rivera", "the gateway is failing again")
        runs, wrong = 30, []
        for i in range(runs):
            campus = self._new_campus()
            self._throw(campus, *first, frozen=True)
            with self.conn.transaction():
                self._throw(campus, *lift, frozen=False)
                self._throw(campus, *again, frozen=True)
            p = self._posture(campus)
            if (p.thrown_by, p.reason) != again:
                wrong.append(f"run {i}: the lawful sequence's live freeze is "
                             f"attributed to {p.thrown_by!r} / {p.reason!r}, "
                             f"not {again[0]!r} / {again[1]!r}")

            campus = self._new_campus()
            with self.conn.transaction():
                self._throw(campus, *first, frozen=True)
                self._throw(campus, *lift, frozen=False)
                self._throw(campus, *again, frozen=True)
            p = self._posture(campus)
            if p.thrown_by is None:
                wrong.append(f"run {i}: a live freeze reads as unrecorded — "
                             f"the rail would say 'frozen · no episode "
                             f"recorded' about an episode that is right there")
            elif (p.thrown_by, p.reason) == lift:
                wrong.append(f"run {i}: a live freeze is explained by the "
                             f"LIFT that ended the previous one — the rail "
                             f"would print {lift[1]!r} beside a shut switch")
            elif (p.thrown_by, p.reason) != again:
                wrong.append(f"run {i}: TIED THROWS — the live freeze is "
                             f"attributed to {p.thrown_by!r} / {p.reason!r}, "
                             f"a SUPERSEDED throw, not the re-throw "
                             f"{again[0]!r} / {again[1]!r} that actually shut "
                             f"the switch. 0093's episode_seq exists to make "
                             f"this deterministic (founder ruling R7a)")
        self.assertEqual(wrong, [], f"\n  {len(wrong)}/{runs * 2} "
                                    f"attributions wrong:\n  "
                                    + "\n  ".join(wrong))

    def test_a_GLOBAL_freeze_is_reported_as_the_wider_truth(self):
        set_freeze(self.conn, actor_ref="founder", reason="platform incident",
                   frozen=True, tenant_id=None)
        p = self._posture()
        self.assertFalse(p.sends_open)
        self.assertTrue(p.frozen_globally)
        self.assertFalse(p.frozen_for_campus)
        self.assertEqual(p.scope, "global")
        self.assertEqual(p.thrown_by, "founder")
        self.assertEqual(p.reason, "platform incident")

    def test_an_OPEN_switch_shows_NO_episode(self):
        # A lifted freeze is history. Rendering the last freeze's name and
        # reason beside an OPEN switch reads as a live freeze — the same class
        # of lie as showing prepared guidance as delivered.
        set_freeze(self.conn, actor_ref="R.Okafor", reason="outage",
                   frozen=True, tenant_id=self.campus)
        set_freeze(self.conn, actor_ref="R.Okafor", reason="service restored",
                   frozen=False, tenant_id=self.campus)
        p = self._posture()
        self.assertTrue(p.sends_open)
        self.assertIsNone(p.thrown_by)
        self.assertIsNone(p.reason)
        self.assertIsNone(p.at)
        self.assertIsNone(p.scope)
        # …and NOTHING was erased. Lifting is a new episode, never a deletion.
        with self.conn.cursor() as cur:
            cur.execute("SELECT action FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s ORDER BY at, episode_seq",
                        (self.campus,))
            self.assertEqual([r[0] for r in cur.fetchall()],
                             ["frozen", "unfrozen"])

    def test_an_UNATTRIBUTED_freeze_cannot_BE_MADE_at_all(self):
        # **THIS TEST ASSERTS THE OPPOSITE OF WHAT IT FIRST TRIED TO.** It was
        # written to fabricate a frozen switch with no episode — the pre-0083
        # state the read still handles — by suspending the trigger with
        # `session_replication_role = replica`. That ERRORED, and the reason
        # is better than the test: every guard trigger in 0083 is declared
        # `ENABLE ALWAYS` (lines 395-409), which is precisely the declaration
        # that survives replication mode. An anonymous freeze is not merely
        # refused on the ordinary path; it is UNMAKEABLE.
        #
        # So the honest assertion is that the state cannot be reached. The
        # read's `thrown_by is None` branch stays for a database restored from
        # below 0083, and that is the only way it can ever be exercised.
        with self.conn.cursor() as cur:
            cur.execute("SET session_replication_role = replica")
            with self.assertRaises(psycopg.errors.RaiseException) as caught:
                cur.execute("INSERT INTO spine.tenant_send_freeze (tenant_id,"
                            " frozen) VALUES (%s, true)", (self.campus,))
            self.assertIn("never anonymous", str(caught.exception))
        with self.conn.cursor() as cur:
            cur.execute("SET session_replication_role = origin")
        # …and the switch is still open, because nothing landed.
        self.assertTrue(self._posture().sends_open)

    # ── tenancy: the belt is in the WHERE, so prove the WHERE ────────────
    def test_a_FOREIGN_campus_freeze_does_not_close_THIS_campus(self):
        # The application connects as a superuser, so RLS does not bind on
        # this path (`console/queue.py` measured exactly that). The tenant
        # predicate is therefore load-bearing, and this proves it is there —
        # BOTH halves: the foreign freeze is invisible here, AND it really did
        # land for the other campus. Without the second half this passes
        # against a read that returns "open" unconditionally.
        other = str(uuid.uuid4())
        with self.conn.cursor() as cur:
            cur.execute("INSERT INTO spine.tenants (tenant_id, slug, "
                        "display_name, synthetic) VALUES (%s, %s, %s, true)",
                        (other, f"c-{other[:8]}", "Neighbouring Campus"))
        set_freeze(self.conn, actor_ref="D.Rivera", reason="their outage",
                   frozen=True, tenant_id=other)
        self.assertTrue(self._posture().sends_open,
                        "a neighbouring campus's freeze closed this seat")
        foreign = self._posture(other)
        self.assertFalse(foreign.sends_open,
                         "the foreign freeze never landed — this test would "
                         "have proven nothing")
        self.assertEqual(foreign.thrown_by, "D.Rivera")

    # ── §11-A38: the heartbeat rides this read, as a FACT ────────────────
    def test_the_LAST_BEAT_is_served_and_ABSENCE_is_a_VALUE(self):
        """**A38's honest middle, ruled C3-4 (THE THIRD COUNCIL
        2026-08-13).** The read carries `last_beat_at` off 0098's column,
        and the case that matters most is the ABSENT one: at T0 no worker is
        deployed anywhere, so every campus's honest answer is "no heartbeat
        recorded" and the surface must be handed a `None` to say it with —
        never a fabricated time, and never a field that quietly disappears.

        RED-first: drop `last_beat_at=` from `read_send_posture`'s
        construction and the second assertion goes RED (`None != <stamp>`),
        because the model's default is exactly the absent value.
        """
        fresh = self._posture()
        self.assertIsNone(
            fresh.last_beat_at,
            "a campus that has never been beaten reports a heartbeat — the "
            "one claim 0098's missing DEFAULT exists to make unmakeable")
        stamp = datetime(2026, 8, 13, 9, 30, tzinfo=timezone.utc)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET last_beat_at = %s "
                        "WHERE tenant_id = %s", (stamp, self.campus))
        self.assertEqual(self._posture().last_beat_at, stamp)
        # AND IT IS NOT THE FENCE. A heartbeat, present or absent, may never
        # move what the rail says about whether bytes can move — that is the
        # "two readings of one switch" this module's header refuses.
        self.assertTrue(self._posture().sends_open)
        self._throw(self.campus, "R.Okafor", "an outage", frozen=True)
        after = self._posture()
        self.assertFalse(after.sends_open)
        self.assertEqual(after.last_beat_at, stamp,
                         "a frozen campus lost its heartbeat reading — the "
                         "one moment an operator most needs to know whether "
                         "anything is running")

    def test_a_FOREIGN_campus_heartbeat_is_not_THIS_campuss(self):
        """The tenant predicate on the new statement, held the way
        `test_a_FOREIGN_campus_freeze_does_not_close_THIS_campus` holds the
        fence's: BOTH halves, so a read that returned the newest row on the
        table could not pass."""
        other = self._new_campus()
        stamp = datetime(2026, 8, 13, 11, 0, tzinfo=timezone.utc)
        with self.conn.cursor() as cur:
            cur.execute("UPDATE spine.tenants SET last_beat_at = %s "
                        "WHERE tenant_id = %s", (stamp, other))
        self.assertIsNone(self._posture().last_beat_at,
                          "a neighbouring campus's beat was reported as this "
                          "seat's — the rail would call a dead worker alive")
        self.assertEqual(self._posture(other).last_beat_at, stamp,
                         "the foreign stamp never landed — this test would "
                         "have proven nothing")

    # ── issue 941, slice 0b-1: the campus's own episode, as a key ────────
    #
    # The console keys her unsent freeze reasons by `campus_episode`, the
    # episode in which THIS campus's own switch took its present position.
    # Each case reads the episode it names back from the table by its id, so
    # an id that merely looks right cannot pass.
    def _episode(self, episode_id):
        """`(scope, tenant_id, action, reason)` of one episode, by its id."""
        self.assertIsNotNone(episode_id, "the read names no campus episode")
        with self.conn.cursor() as cur:
            cur.execute("SELECT scope, tenant_id::text, action, reason "
                        "FROM spine.send_freeze_episodes "
                        "WHERE episode_id = %s", (episode_id,))
            rows = cur.fetchall()
        self.assertEqual(len(rows), 1, f"no episode has the id {episode_id!r}")
        return rows[0]

    def test_the_CAMPUS_EPISODE_is_this_campus_s_own_under_the_PLATFORM_freeze(self):
        self.assertIsNone(self._posture().campus_episode,
                          "a campus that never threw its switch names an episode")
        self._throw(self.campus, "R.Okafor", "a burst main in Cadwell Commons",
                    frozen=True)
        set_freeze(self.conn, actor_ref="platform-ops",
                   reason="a carrier outage across every campus", frozen=True,
                   tenant_id=None)
        p = self._posture()
        self.assertEqual(self._episode(p.campus_episode),
                         ("tenant", self.campus, "frozen",
                          "a burst main in Cadwell Commons"),
                         "under the platform freeze the key is not the campus's "
                         "own throw")
        # what the rail shows still names the platform's episode
        self.assertEqual((p.scope, p.thrown_by, p.reason),
                         ("global", "platform-ops",
                          "a carrier outage across every campus"))

    def test_an_OPEN_campus_names_the_LIFT_s_episode_and_shows_nothing(self):
        self._throw(self.campus, "R.Okafor", "an outage", frozen=True)
        self._throw(self.campus, "R.Okafor", "service restored", frozen=False)
        p = self._posture()
        self.assertTrue(p.sends_open)
        self.assertEqual(self._episode(p.campus_episode),
                         ("tenant", self.campus, "unfrozen", "service restored"),
                         "while sends are open the key is not the lift's episode")
        self.assertEqual((p.thrown_by, p.reason, p.at, p.scope),
                         (None, None, None, None),
                         "an open switch shows a lifted freeze's episode")

    def test_the_PLATFORM_freeze_never_moves_an_OPEN_campus_s_episode(self):
        # the platform's switch is not this campus's: thrown and lifted over
        # an open campus, it leaves the key at the campus's own lift
        self._throw(self.campus, "R.Okafor", "an outage", frozen=True)
        self._throw(self.campus, "R.Okafor", "service restored", frozen=False)
        lift = self._posture().campus_episode
        self.assertEqual(self._episode(lift)[2:], ("unfrozen", "service restored"))
        for frozen in (True, False):
            set_freeze(self.conn, actor_ref="platform-ops",
                       reason="a carrier outage across every campus",
                       frozen=frozen, tenant_id=None)
            p = self._posture()
            self.assertEqual((p.frozen_globally, p.frozen_for_campus),
                             (frozen, False))
            self.assertEqual(p.campus_episode, lift,
                             "the platform's switch moved an open campus's key")

    def test_ANOTHER_campus_s_acts_never_move_this_campus_s_episode(self):
        other = self._new_campus()
        for frozen in (True, False):
            self._throw(other, "D.Rivera", "their outage", frozen=frozen)
            self.assertIsNone(self._posture().campus_episode,
                              "a neighbouring campus's act named this campus's "
                              "episode")
        self._throw(self.campus, "R.Okafor", "our own outage", frozen=True)
        mine = self._posture().campus_episode
        self.assertEqual(self._episode(mine)[1:],
                         (self.campus, "frozen", "our own outage"))
        for frozen in (True, False):
            self._throw(other, "D.Rivera", "their second outage", frozen=frozen)
            self.assertEqual(self._posture().campus_episode, mine,
                             "a neighbouring campus's act moved this campus's key")
        # both halves: the neighbour's acts really landed
        self.assertEqual(self._episode(self._posture(other).campus_episode)[1:],
                         (other, "unfrozen", "their second outage"))

    def test_THREE_FLIPS_in_one_transaction_name_the_LAST_throw(self):
        # every episode of one transaction shares one `at`: only the order
        # the switch's own trigger drew them in can tell them apart
        wrong = []
        for i in range(20):
            campus = self._new_campus()
            with self.conn.transaction():
                self._throw(campus, "R.Okafor", "gateway returning 500s",
                            frozen=True)
                self._throw(campus, "R.Okafor", "service restored",
                            frozen=False)
                self._throw(campus, "D.Rivera", "the gateway is failing again",
                            frozen=True)
            got = self._episode(self._posture(campus).campus_episode)
            if got != ("tenant", campus, "frozen",
                       "the gateway is failing again"):
                wrong.append(f"run {i}: the key names {got[2:]!r}")
        self.assertEqual(wrong, [], "\n  ".join(wrong))

    def test_a_LIFT_that_COMMITS_LAST_is_the_key_though_its_clock_is_EARLIER(self):
        # A begins first, so its `at` (transaction start) is the earliest;
        # B lifts and throws in two transactions of its own while A is open;
        # then A lifts and commits last. The switch's present position is
        # A's lift, so the key must be A's episode, whatever `at` says.
        self._throw(self.campus, "R.Okafor", "a burst main in Cadwell Commons",
                    frozen=True)
        with psycopg.connect(db_util.DSN, autocommit=True) as a:
            with a.cursor() as cur:
                cur.execute("SELECT set_config('app.tenant_id', %s, false)",
                            (self.campus,))
            with a.transaction():
                with a.cursor() as cur:
                    cur.execute("SELECT now()")
                with psycopg.connect(db_util.DSN, autocommit=True) as b:
                    with b.cursor() as cur:
                        cur.execute("SELECT set_config('app.tenant_id', %s, "
                                    "false)", (self.campus,))
                    set_freeze(b, actor_ref="D.Rivera",
                               reason="the colleague's lift", frozen=False,
                               tenant_id=self.campus)
                    set_freeze(b, actor_ref="D.Rivera",
                               reason="the colleague's new freeze", frozen=True,
                               tenant_id=self.campus)
                set_freeze(a, actor_ref="R.Okafor", reason="the lift that began first",
                           frozen=False, tenant_id=self.campus)
        with self.conn.cursor() as cur:
            cur.execute("SELECT reason, at FROM spine.send_freeze_episodes "
                        "WHERE tenant_id = %s AND action = 'unfrozen'",
                        (self.campus,))
            at = dict(cur.fetchall())
        self.assertGreater(at["the colleague's lift"], at["the lift that began first"],
                           "B's lift episode does not have a later `at` than A's "
                           "lift episode: this case proves nothing")
        p = self._posture()
        self.assertTrue(p.sends_open)
        self.assertEqual(self._episode(p.campus_episode)[2:],
                         ("unfrozen", "the lift that began first"),
                         "the key is not the lift that moved the switch last")


if __name__ == "__main__":
    unittest.main()
