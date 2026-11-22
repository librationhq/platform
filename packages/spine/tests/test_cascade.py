"""G-23 D3 — WHEN EACH CHANNEL MAY FIRE, and who is allowed to decide.

Canon, ARCHITECTURE.md:631-641: *"each notice carries an urgency class; a
routine notice honors the tenant's configured quiet-hours window (held for
morning, not pushed to 400 phones at 2:14 AM), while an urgent/safety
notice overrides it — the unreached timer runs from actual dispatch, so a
held routine notice is never falsely counted unreached."* And: a
`harm_correction` re-notify *"is urgency-classed at issuance with a safety
floor, overriding the window regardless of the original notice's class —
the confession outranks the comfort feature, always."*

**THE ASYMMETRY THAT DECIDES EVERY UNDECIDED CASE.** The notice page met a
symmetric unknown — guessing live and guessing closed were both harmful —
and answered by claiming neither. Here the harms are NOT symmetric:
holding a notice that was actually urgent means a person is not told about
a gas leak until morning; sending one that was actually routine means a
phone lights up at 2 AM. Canon settles it in the sentence that creates the
feature — quiet hours are *the comfort feature*, and the comfort feature
loses. So every uncertain case resolves to SEND, and the uncertainty is
recorded rather than hidden.

The uncertain cases, each named and none guessed silently:
  * `urgency IS NULL` (unclassified — no notice carried a class before
    0075) → not held;
  * `elevated` — WAS the second uncertain case; **Q-32 was RULED
    2026-08-07 (it OVERRIDES)** and it is placed law now, witnessed as
    such below;
  * the tenant has no timezone (Q-31) → the window cannot be evaluated at
    all, so a notice that WOULD be held is REFUSED and recorded instead —
    the only thing that can block is a routine notice at a misconfigured
    campus, which is a human's one-time fix, and no urgent notice is ever
    blocked because urgent never consults the window.
"""
import pathlib
import sys
import unittest
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.notify.cascade import plan_channels  # noqa: E402

QUIET = {"start": "21:00", "end": "08:00"}
WINDOW = 15
TZ = "America/Los_Angeles"
# 2026-08-07 09:14Z == 02:14 in Los Angeles — canon's own "2:14 AM".
NIGHT = datetime(2026, 8, 7, 9, 14, tzinfo=timezone.utc)
# 2026-08-07 21:00Z == 14:00 in Los Angeles.
DAY = datetime(2026, 8, 7, 21, 0, tzinfo=timezone.utc)


def plan(**kw):
    base = dict(urgency="routine", safety_adjacent=False,
                channels=("sms", "email"), tenant_timezone=TZ,
                quiet_hours=QUIET, cascade_window_minutes=WINDOW, now=NIGHT)
    base.update(kw)
    return {p.channel: p for p in plan_channels(**base)}


class Cascade(unittest.TestCase):
    def test_URGENT_goes_PARALLEL_and_ignores_the_window(self):
        for urgency in ("urgent", "critical"):
            with self.subTest(urgency=urgency):
                p = plan(urgency=urgency)
                self.assertEqual(len(p), 2)
                for channel, plan_ in p.items():
                    self.assertIsNone(plan_.deferred_until,
                                      f"{channel} was held for an "
                                      f"{urgency} notice at 2:14 AM")
                    self.assertFalse(plan_.refused)

    def test_SAFETY_ADJACENT_overrides_the_class_it_rides_on(self):
        """The flag is not an urgency; it is a floor UNDER one. A routine
        notice about something safety-adjacent still overrides."""
        p = plan(urgency="routine", safety_adjacent=True)
        for channel, plan_ in p.items():
            self.assertIsNone(plan_.deferred_until,
                              f"{channel} was held despite safety_adjacent")

    def test_ROUTINE_at_night_is_HELD_FOR_MORNING_not_pushed_at_214am(self):
        p = plan()
        # 08:00 in Los Angeles on 2026-08-07 is 15:00Z (PDT, UTC-7).
        morning = datetime(2026, 8, 7, 15, 0, tzinfo=timezone.utc)
        self.assertEqual(p["sms"].deferred_until, morning,
                         "the primary channel was not held to the window's "
                         "end in the TENANT's timezone")
        self.assertIn("quiet", (p["sms"].reason or "").lower())
        # the fallback cascades from the primary's ACTUAL send moment, not
        # from now — otherwise the email would fire in the middle of the
        # night that the sms was just held out of.
        self.assertEqual(
            p["email"].deferred_until,
            datetime(2026, 8, 7, 15, 15, tzinfo=timezone.utc),
            "the fallback did not cascade from the held primary — it "
            "would have fired during the quiet hours the primary was "
            "held out of")

    def test_ROUTINE_by_day_sends_now_and_CASCADES_the_fallback(self):
        p = plan(now=DAY)
        self.assertIsNone(p["sms"].deferred_until,
                          "a routine notice was held in the afternoon")
        self.assertEqual(
            p["email"].deferred_until,
            datetime(2026, 8, 7, 21, 15, tzinfo=timezone.utc),
            "the fallback did not wait the cascade window")
        # `x and None` is None for EVERY x, so the first version of this
        # line passed whatever the reason was. The IMMEDIATE leg has
        # nothing to explain; the STAGGER leg now explains its own clock
        # (the re-door's P2-1 — the commonest held row must not be blank).
        self.assertIsNone(p["sms"].reason,
                          "an immediate leg carries a reason for a wait "
                          "that did not happen")
        self.assertIn("staggered", (p["email"].reason or ""),
                      "the stagger leg's clock is unexplained — an "
                      "operator sees a wait and a blank")

    def test_routine_cascade_counts_elapsed_time_after_the_local_quiet_end(self):
        local = datetime(2026, 11, 1, 1, 50, tzinfo=ZoneInfo(TZ))
        quiet = {"start": "21:00", "end": "01:55"}
        for now in (local.astimezone(timezone.utc), local):
            with self.subTest(now=now.isoformat()):
                p = plan(now=now, quiet_hours=quiet)
                for channel, hour, minute in (("sms", 8, 55), ("email", 9, 10)):
                    due = p[channel].deferred_until
                    self.assertIsNotNone(due)
                    self.assertEqual(due.astimezone(timezone.utc),
                                     datetime(2026, 11, 1, hour, minute, tzinfo=timezone.utc))
                    self.assertIn("released 2026-11-01T01:55:00-07:00", p[channel].reason)

    def test_NO_TENANT_TIMEZONE_REFUSES_and_says_so_never_guesses(self):
        """Q-31. The window is tenant-local and there is no tenant-local.
        A guess fails silently and per-tenant; a refusal is a gap a human
        can see."""
        p = plan(tenant_timezone=None)
        for channel, plan_ in p.items():
            self.assertTrue(plan_.refused,
                            f"{channel} was sent on a guessed clock")
            self.assertIn("timezone", (plan_.reason or "").lower())
            self.assertIsNone(plan_.deferred_until,
                              "a refusal is not a deferral — a deferral "
                              "claims a moment it will go, and we have no "
                              "clock to name one")

    def test_UNCLASSIFIED_resolves_to_SEND_and_is_RECORDED(self):
        """The one remaining uncertain class. It sends (the comfort
        feature loses to the possibility this was urgent) and says why on
        the record — never a silent exemption."""
        p = plan(urgency=None)
        self.assertIsNone(p["sms"].deferred_until,
                          "an unclassified notice was held — the "
                          "confession outranks the comfort feature")
        self.assertFalse(p["sms"].refused)
        self.assertIsNotNone(p["sms"].reason,
                             "an unclassified notice skipped quiet hours "
                             "silently")
        self.assertIn("unclassified", p["sms"].reason.lower())

    def test_ELEVATED_overrides_BY_RULING_and_carries_no_uncertainty(self):
        """Q-32, ruled 2026-08-07: `elevated` OVERRIDES the window. It is
        placed law now — no hold, no refusal, and NO uncertainty note,
        because a ruled class is not an exemption to explain. The channel
        axis is untouched by the ruling: elevated still CASCADES."""
        p = plan(urgency="elevated")
        self.assertIsNone(p["sms"].deferred_until,
                          "an elevated notice was held for morning — "
                          "against the ruling")
        self.assertIsNone(p["sms"].reason,
                          "a ruled override carries an uncertainty note — "
                          "the ruling made it law, not an exemption")
        # the WINDOW override does not become channel PARALLELISM: the
        # ruling said nothing about doubling messages. Wider-than-ruled
        # is as wrong as narrower.
        self.assertIsNotNone(p["email"].deferred_until,
                             "elevated went PARALLEL — the ruling covered "
                             "the window axis only")

    # ---- Piece A: harm_correction outranks every comfort feature -------
    def test_HARM_CORRECTION_is_NEVER_held_even_ROUTINE_at_214am(self):
        """The confession outranks the comfort feature, always. A
        routine-classed correction of guidance that harmed a person goes
        NOW at 2:14 AM — the one thing the comfort feature cannot win."""
        p = plan(urgency="routine", harm_correction=True)
        for ch in ("sms", "email"):
            self.assertFalse(p[ch].refused)
            self.assertIsNone(p[ch].deferred_until,
                              "a harm_correction is never held for morning")
        # the control: the SAME routine notice without the flag IS held.
        held = plan(urgency="routine")
        self.assertIsNotNone(held["sms"].deferred_until)

    def test_HARM_CORRECTION_fires_in_PARALLEL_never_queued(self):
        """A harm_correction fires like the safety floor it rides:
        every channel at once, no stagger, even at routine urgency (the
        confession must reach the harmed by every path now). Canon's
        'does not sit in a queue' (ARCHITECTURE:677) is the coherence-
        escalation, a DIFFERENT axis that piece C carries."""
        p = plan(urgency="routine", harm_correction=True)
        self.assertIsNone(p["email"].deferred_until,
                          "the fallback must not stagger behind a "
                          "confession")

    def test_HARM_CORRECTION_reaches_even_a_TENANT_WITH_NO_CLOCK(self):
        """A held class needs a clock to know WHEN to release; a
        confession is never held, so a missing clock cannot block it —
        while a routine notice at the same misconfigured tenant IS
        refused (the Q-31 backstop)."""
        p = plan(urgency="routine", harm_correction=True,
                 tenant_timezone=None)
        for ch in ("sms", "email"):
            self.assertFalse(p[ch].refused,
                             "the confession goes even without a clock")
        refused = plan(urgency="routine", tenant_timezone=None)
        self.assertTrue(refused["sms"].refused)

    def test_the_window_END_is_read_from_POLICY_not_from_a_literal(self):
        """The 21:00–08:00 pair is a SEED in `send_policy` awaiting
        ratification (slate H), so changing the policy must move the
        release moment. A worker with the hours baked in would ignore the
        founder's ruling on the day he makes it."""
        p = plan(quiet_hours={"start": "20:00", "end": "06:00"})
        self.assertEqual(
            p["sms"].deferred_until,
            datetime(2026, 8, 7, 13, 0, tzinfo=timezone.utc),
            "the release moment did not follow the policy — 06:00 in Los "
            "Angeles is 13:00Z")

    def test_a_notice_OUTSIDE_the_window_by_MINUTES_is_not_held(self):
        """08:01 local is not quiet hours. Off-by-one at the boundary is
        an hour of someone's morning."""
        just_after = datetime(2026, 8, 7, 15, 1, tzinfo=timezone.utc)
        p = plan(now=just_after)
        self.assertIsNone(p["sms"].deferred_until,
                          "08:01 local was treated as quiet hours")

    def test_a_notice_AT_the_window_START_is_held(self):
        """21:00 local exactly is inside the window — the boundary belongs
        to the quiet side, because the alternative sends at the moment the
        campus asked not to be disturbed."""
        at_start = datetime(2026, 8, 8, 4, 0, tzinfo=timezone.utc)
        p = plan(now=at_start)
        self.assertIsNotNone(p["sms"].deferred_until,
                             "21:00 local exactly was not held")


if __name__ == "__main__":
    unittest.main()
