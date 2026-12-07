"""Phase 3 [P1] Notify Channel Serious-Event Mode — zero-DB behavioral & kill-table tests.

Law: 3_Engineering.md §7 line 242 —
  "The notify channel: signed sends, caps, a kill switch, a serious-event mode"
  ("The notify channel has a serious-event mode; ordinary notices stay bounded").

Failure modes named before implementation (TDD red-first):
  FM-1  Unauthorized actor (non-approver/non-shield_officer, inactive, wrong zone)
  FM-2  Invisible, control, bidi, variation-selector, Braille-blank, or overlong reason
  FM-3  Unbounded/permanent/bool/invalid TTL or naive clock
  FM-4  Sticky/expired serious-event mode at or past expires_at (or before activated_at)
  FM-5  Non-causal timestamps, double stand-down, or silent overwrite of live mode
  FM-6  Ordinary notice privilege smuggling or loosening of quiet-hours/stagger/cap/rate
  FM-7  Zone-scope leakage (zoned serious-event mode leaking to other zones)
  FM-8  Cross-tenant leakage (Tenant A mode affecting Tenant B) + canonical UUID parity
  FM-9  Gate-6 send freeze (global or tenant) bypassed under serious-event mode
  FM-10 Member STOP / opt-out suppression loosened under serious-event mode
  FM-11 E9.2 blast-radius cap (150) bypassed unilaterally under serious-event mode
  FM-12 Hidden wall-clock reads inside serious_event.py (AST + SQL check)

All data is fictional (@example.edu, 555-01xx). Clocks are passed explicitly.
"""
from __future__ import annotations

import ast
import pathlib
import re
import unittest
from datetime import datetime, timedelta, timezone
from unittest import mock

from packages.spine.notify import serious_event as se

REPO = pathlib.Path(__file__).resolve().parents[3]
SERIOUS_EVENT_MOD = REPO / "packages" / "spine" / "notify" / "serious_event.py"

T_A = "00000000-0000-4000-8000-000000000001"
T_A_UPPER = "0000ABCD-0000-4000-8000-00000000000A"
T_B = "00000000-0000-4000-8000-000000000002"

# 2026-08-07 06:30 UTC == 2026-08-07 02:30 America/New_York (inside 22:00-07:00 quiet hours)
QUIET_NOW = datetime(2026, 8, 7, 6, 30, tzinfo=timezone.utc)
# 2026-08-07 15:00 UTC == 2026-08-07 11:00 America/New_York (daytime, outside quiet hours)
DAY_NOW = datetime(2026, 8, 7, 15, 0, tzinfo=timezone.utc)
QUIET_HOURS = {"start": "22:00", "end": "07:00"}
CASCADE_MIN = 15
CAMPUS_TZ = "America/New_York"


def _active_mode(
    *,
    tenant_id: str = T_A,
    mode_id: str = "00000000-0000-4000-8000-000000000101",
    activated_by: str = "dean-rivera",
    reason: str = "Confirmed gas main leak near Aspen Hall",
    scope_zone: str | None = None,
    activated_at: datetime = QUIET_NOW - timedelta(minutes=10),
    ttl_minutes: int = 60,
    ended_at: datetime | None = None,
    ended_reason: str | None = None,
    ended_by: str | None = None,
    end_reason_text: str | None = None,
    supersedes_mode_id: str | None = None,
) -> se.SeriousEventEpisode:
    return se.SeriousEventEpisode(
        tenant_id=tenant_id,
        mode_id=mode_id,
        activated_by=activated_by,
        reason=reason,
        scope_zone=scope_zone,
        activated_at=activated_at,
        ttl_minutes=ttl_minutes,
        expires_at=activated_at + timedelta(minutes=ttl_minutes),
        ended_at=ended_at,
        ended_reason=ended_reason,
        ended_by=ended_by,
        end_reason_text=end_reason_text,
        supersedes_mode_id=supersedes_mode_id,
    )


class ReasonAndBoundsValidationTest(unittest.TestCase):
    """FM-2 & FM-3: visible reasons, bounded TTL, aware clock, zone name."""

    def test_valid_reason_is_accepted_verbatim_without_mutation(self):
        raw = "  Confirmed chemical spill in Aspen Hall lab 204  "
        self.assertEqual(se.validate_serious_event_reason(raw), raw)
        accented = "Incidente grave en edificio café norte"
        self.assertEqual(
            se.validate_serious_event_reason(accented), accented
        )

    def test_split_regex_and_khmer_invisible_reasons_are_refused(self):
        """Cure #5: split 2-char invisible payloads and Khmer U+17B4/U+17B5 are refused."""
        split_payloads = {
            "braille_plus_tag_space": "\u2800\U000e0020",
            "hangul_filler_plus_tag": "\u3164\U000e0020",
            "vs16_plus_shorthand_fmt": "\ufe0f\U0001bca0",
            "mongolian_fvs_plus_tag": "\u180b\U000e0020",
            "khmer_aq": "\u17b4",
            "khmer_aa": "\u17b5",
            "khmer_plus_pua": "\u17b4\ue000",
        }
        for label, value in split_payloads.items():
            with self.subTest(label=label):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_serious_event_reason(value)

    def test_0153_sql_visibility_regex_covers_0107_and_extra_invisible_ranges(self):
        """Cure #5: 0153 SQL CHECK regex unifies 0107 ranges + extra non-visible code points."""
        sql_text = (REPO / "db" / "migrations" / "0153_serious_event_mode.sql").read_text(
            encoding="utf-8"
        )
        for token in (
            r"\u17B4\u17B5",
            r"\uE000-\uF8FF",
            r"\U000110BD\U000110CD",
            r"\U00013430-\U0001343F",
            r"\U0001BCA0-\U0001BCA3",
            r"\U0001D173-\U0001D17A",
            r"\U000E0001\U000E0020-\U000E007F",
            r"\U000F0000-\U000FFFFD",
            r"\U00100000-\U0010FFFD",
            "serious_event_modes_linear_supersession",
        ):
            with self.subTest(token=token):
                self.assertIn(token, sql_text)

    def test_invisible_control_bidi_variation_braille_reasons_are_refused(self):
        bad_reasons = {
            "none": None,
            "empty": "",
            "spaces": "    ",
            "tab_newline": "\t\n\r",
            "zwsp": "\u200b",
            "zwj": "\u200d",
            "bom": "\ufeff",
            "ideographic_space": "\u3000",
            "variation_selector_16": "\ufe0f",
            "variation_selector_supp": "\U000e0100",
            "braille_blank": "\u2800",
            "braille_blanks": "\u2800\u2800\u2800",
            "hangul_filler": "\u3164",
            "hangul_halfwidth_filler": "\uffa0",
            "combining_grapheme_joiner": "\u034f",
            "bidi_rlo_alone": "\u202e",
            "bidi_rlo_embedded": "Gas leak \u202ein Aspen Hall",
            "bidi_lri_embedded": "Gas leak \u2066in Aspen Hall\u2069",
            "bidi_alm_embedded": "Gas leak \u061cin Aspen Hall",
            "control_newline_embedded": "Gas leak\nin Aspen Hall",
            "control_nul_embedded": "Gas leak\x00Aspen",
            "control_del_embedded": "Gas leak\x7fAspen",
            "line_sep_embedded": "Gas leak\u2028Aspen",
            "too_long": "A" * 513,
            "non_string": 12345,
        }
        for label, value in bad_reasons.items():
            with self.subTest(label=label):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_serious_event_reason(value)

    def test_ttl_bounds_are_strictly_bounded_and_never_permanent(self):
        self.assertEqual(se.validate_ttl_minutes(se.MIN_TTL_MINUTES), se.MIN_TTL_MINUTES)
        self.assertEqual(se.validate_ttl_minutes(se.MAX_TTL_MINUTES), se.MAX_TTL_MINUTES)
        self.assertEqual(se.validate_ttl_minutes(60), 60)

        for bad in (
            None,
            0,
            -10,
            se.MIN_TTL_MINUTES - 1,
            se.MAX_TTL_MINUTES + 1,
            10_000,
            True,
            False,
            60.0,
            "60",
        ):
            with self.subTest(bad=bad):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_ttl_minutes(bad)

    def test_naive_datetime_is_refused(self):
        with self.assertRaises(se.SeriousEventError):
            se.require_aware_utc(datetime(2026, 8, 7, 6, 30))
        aware = se.require_aware_utc(QUIET_NOW)
        self.assertEqual(aware, QUIET_NOW)

    def test_scope_zone_follows_shared_printable_ascii_name_law(self):
        self.assertIsNone(se.validate_scope_zone(None))
        self.assertEqual(se.validate_scope_zone("bldg-aspen"), "bldg-aspen")
        self.assertEqual(se.validate_scope_zone("A" * 64), "A" * 64)
        for bad in ("", " ", "bldg aspen", "bldg\x7faspen", "A" * 65, "café", 123):
            with self.subTest(bad=bad):
                with self.assertRaises(se.SeriousEventError):
                    se.validate_scope_zone(bad)


class ClassificationAndAntiSmugglingTest(unittest.TestCase):
    """FM-6: strict separation between serious-event notices and ordinary notices."""

    def test_only_urgent_critical_safety_adjacent_or_harm_correction_are_serious_event(self):
        for kwargs in (
            dict(urgency="urgent", safety_adjacent=False, harm_correction=False),
            dict(urgency="critical", safety_adjacent=False, harm_correction=False),
            dict(urgency="routine", safety_adjacent=True, harm_correction=False),
            dict(urgency="elevated", safety_adjacent=True, harm_correction=False),
            dict(urgency="urgent", safety_adjacent=False, harm_correction=True),
            dict(urgency=None, safety_adjacent=True, harm_correction=False),
        ):
            with self.subTest(kwargs=kwargs):
                self.assertEqual(se.classify_notice_lane(**kwargs), se.LANE_SERIOUS_EVENT)

    def test_ordinary_notices_cannot_smuggle_into_serious_event_lane(self):
        ordinary_cases = (
            dict(urgency="routine", safety_adjacent=False, harm_correction=False),
            dict(urgency="elevated", safety_adjacent=False, harm_correction=False),
            dict(urgency=None, safety_adjacent=False, harm_correction=False),
        )
        for kwargs in ordinary_cases:
            with self.subTest(kwargs=kwargs):
                self.assertEqual(se.classify_notice_lane(**kwargs), se.LANE_ORDINARY)
                with self.assertRaises(se.SeriousEventRefused):
                    se.classify_notice_lane(claim_serious_event=True, **kwargs)

    def test_unknown_urgency_is_refused(self):
        with self.assertRaises(se.SeriousEventError):
            se.classify_notice_lane(
                urgency="super_urgent",
                safety_adjacent=False,
                harm_correction=False,
            )

    def test_non_bool_flags_and_unhashable_urgency_are_refused(self):
        """Cure #1: strict bool & str validation (never truthy strings or raw TypeError)."""
        for bad_urgency in (["urgent"], {"urgent": True}, 123, True):
            with self.subTest(bad_urgency=bad_urgency):
                with self.assertRaises(se.SeriousEventError):
                    se.classify_notice_lane(
                        urgency=bad_urgency,
                        safety_adjacent=False,
                        harm_correction=False,
                    )
        for bad_flag in ("false", "0", "yes", 1, 0, None, []):
            with self.subTest(flag="safety_adjacent", bad_flag=bad_flag):
                with self.assertRaises(se.SeriousEventError):
                    se.classify_notice_lane(
                        urgency="routine",
                        safety_adjacent=bad_flag,
                        harm_correction=False,
                    )
            with self.subTest(flag="harm_correction", bad_flag=bad_flag):
                with self.assertRaises(se.SeriousEventError):
                    se.classify_notice_lane(
                        urgency="routine",
                        safety_adjacent=False,
                        harm_correction=bad_flag,
                    )
            with self.subTest(flag="claim_serious_event", bad_flag=bad_flag):
                with self.assertRaises(se.SeriousEventError):
                    se.classify_notice_lane(
                        urgency="routine",
                        safety_adjacent=False,
                        harm_correction=False,
                        claim_serious_event=bad_flag,
                    )
        mode = _active_mode()
        for kw in ("global_frozen", "tenant_frozen", "recipient_opted_out"):
            for bad_flag in ("false", "0", "yes", 1, 0):
                with self.subTest(kw=kw, bad_flag=bad_flag):
                    with self.assertRaises(se.SeriousEventError):
                        se.plan_channels_under_mode(
                            urgency="routine",
                            safety_adjacent=False,
                            harm_correction=False,
                            channels=("sms",),
                            tenant_timezone=CAMPUS_TZ,
                            quiet_hours=QUIET_HOURS,
                            cascade_window_minutes=CASCADE_MIN,
                            now=DAY_NOW,
                            mode=mode,
                            tenant_id=T_A,
                            recipient_count=1,
                            **{kw: bad_flag},
                        )


class ModeWindowTenantAndZoneScopeTest(unittest.TestCase):
    """FM-4, FM-7, FM-8: strict expiry, causal bounds, tenant isolation, zone scope."""

    def test_mode_active_strictly_within_half_open_window(self):
        start = QUIET_NOW
        mode = _active_mode(activated_at=start, ttl_minutes=30)
        end = start + timedelta(minutes=30)

        self.assertFalse(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=start - timedelta(seconds=1)))
        self.assertTrue(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=start))
        self.assertTrue(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=end - timedelta(seconds=1)))
        # Strict boundary: now == expires_at is EXPIRED
        self.assertFalse(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=end))
        self.assertFalse(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=end + timedelta(seconds=1)))

    def test_stood_down_mode_is_immediately_inactive(self):
        mode = _active_mode(
            activated_at=QUIET_NOW - timedelta(minutes=10),
            ttl_minutes=60,
            ended_at=QUIET_NOW - timedelta(minutes=2),
            ended_reason="stood_down",
            ended_by="dean-rivera",
            end_reason_text="All clear confirmed by fire marshal",
        )
        self.assertFalse(se.is_mode_active_for_notice(mode, tenant_id=T_A, now=QUIET_NOW))

    def test_cross_tenant_mode_never_applies_and_canonical_uuid_matches(self):
        mode_a = _active_mode(tenant_id=T_A_UPPER.lower())
        self.assertTrue(se.is_mode_active_for_notice(mode_a, tenant_id=T_A_UPPER, now=QUIET_NOW))
        self.assertFalse(se.is_mode_active_for_notice(mode_a, tenant_id=T_B, now=QUIET_NOW))

    def test_zone_scoped_mode_applies_only_to_matching_zone(self):
        zoned = _active_mode(scope_zone="bldg-aspen")
        self.assertTrue(
            se.is_mode_active_for_notice(zoned, tenant_id=T_A, now=QUIET_NOW, notice_zone="bldg-aspen")
        )
        self.assertFalse(
            se.is_mode_active_for_notice(zoned, tenant_id=T_A, now=QUIET_NOW, notice_zone="bldg-maple")
        )
        self.assertFalse(
            se.is_mode_active_for_notice(zoned, tenant_id=T_A, now=QUIET_NOW, notice_zone=None)
        )


class ChannelPostureAndBoundsTest(unittest.TestCase):
    """FM-6, FM-9, FM-10, FM-11: serious-event posture vs bounded ordinary notices."""

    def test_serious_event_notice_gets_elevated_posture_with_audit_binding(self):
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="urgent",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=QUIET_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=40,
        )
        self.assertEqual(plan.lane, se.LANE_SERIOUS_EVENT)
        self.assertTrue(plan.mode_applied)
        self.assertEqual(plan.serious_event_mode_id, mode.mode_id)
        self.assertEqual(plan.priority_rank, 0)
        self.assertFalse(plan.stop_override_granted)
        self.assertFalse(plan.consent_suppressed)
        self.assertEqual([c.channel for c in plan.channels], ["sms", "email"])
        self.assertTrue(all(c.deferred_until is None and not c.refused for c in plan.channels))
        self.assertEqual(plan.audit_metadata["serious_event_mode_id"], mode.mode_id)
        self.assertEqual(plan.audit_metadata["activated_by"], "dean-rivera")

    def test_ordinary_routine_notice_stays_quiet_held_and_staggered_even_during_active_mode(self):
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="routine",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=QUIET_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=10,
        )
        self.assertEqual(plan.lane, se.LANE_ORDINARY)
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertEqual(plan.priority_rank, 1)
        self.assertFalse(plan.stop_override_granted)
        sms, email = plan.channels
        # Held until 07:00 America/New_York (11:00 UTC), email staggered +15m
        expected_morning = datetime(2026, 8, 7, 11, 0, tzinfo=timezone.utc)
        self.assertEqual(sms.deferred_until.astimezone(timezone.utc), expected_morning)
        self.assertEqual(
            email.deferred_until.astimezone(timezone.utc),
            expected_morning + timedelta(minutes=CASCADE_MIN),
        )

    def test_ordinary_notice_missing_timezone_still_refused_during_active_mode(self):
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="routine",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=None,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=QUIET_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=5,
        )
        self.assertFalse(plan.mode_applied)
        self.assertTrue(all(c.refused for c in plan.channels))

    def test_ordinary_notice_claiming_serious_event_is_refused(self):
        mode = _active_mode()
        with self.assertRaises(se.SeriousEventRefused):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                harm_correction=False,
                channels=("sms", "email"),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=CASCADE_MIN,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                claim_serious_event=True,
                recipient_count=5,
            )

    def test_elevated_non_safety_notice_stays_ordinary_and_staggered_during_active_mode(self):
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="elevated",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=DAY_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=10,
        )
        self.assertEqual(plan.lane, se.LANE_ORDINARY)
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        sms, email = plan.channels
        self.assertIsNone(sms.deferred_until)
        self.assertEqual(
            email.deferred_until.astimezone(timezone.utc),
            DAY_NOW + timedelta(minutes=CASCADE_MIN),
        )

    def test_global_and_tenant_freeze_always_refuse_even_under_active_serious_event_mode(self):
        mode = _active_mode()
        for freeze_kwargs in (
            dict(global_frozen=True, tenant_frozen=False),
            dict(global_frozen=False, tenant_frozen=True),
            dict(global_frozen=True, tenant_frozen=True),
        ):
            with self.subTest(freeze_kwargs=freeze_kwargs):
                with self.assertRaisesRegex(se.SeriousEventRefused, "freeze"):
                    se.plan_channels_under_mode(
                        urgency="critical",
                        safety_adjacent=True,
                        harm_correction=False,
                        channels=("sms", "email"),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=CASCADE_MIN,
                        now=QUIET_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        recipient_count=5,
                        **freeze_kwargs,
                    )

    def test_member_stop_opt_out_stays_suppressed_for_ordinary_notices_under_active_mode(self):
        mode = _active_mode()
        plan = se.plan_channels_under_mode(
            urgency="routine",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=DAY_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=5,
            recipient_opted_out=True,
        )
        self.assertTrue(plan.consent_suppressed)
        self.assertFalse(plan.stop_override_granted)
        self.assertFalse(plan.mode_applied)
        self.assertTrue(all(c.refused for c in plan.channels))

    def test_member_stop_opt_out_unconditionally_suppresses_all_classes_including_serious_and_harm_correction(self):
        """Cure #2: Ruling R1 & serious-event mode NEVER override member STOP opt-out."""
        mode = _active_mode()
        for label, kwargs in (
            ("urgent", dict(urgency="urgent", safety_adjacent=False, harm_correction=False)),
            ("critical_safety", dict(urgency="critical", safety_adjacent=True, harm_correction=False)),
            ("harm_correction", dict(urgency="urgent", safety_adjacent=True, harm_correction=True)),
        ):
            with self.subTest(label=label):
                plan = se.plan_channels_under_mode(
                    channels=("sms", "email"),
                    tenant_timezone=CAMPUS_TZ,
                    quiet_hours=QUIET_HOURS,
                    cascade_window_minutes=CASCADE_MIN,
                    now=QUIET_NOW,
                    mode=mode,
                    tenant_id=T_A,
                    recipient_count=5,
                    recipient_opted_out=True,
                    **kwargs,
                )
                self.assertTrue(plan.consent_suppressed)
                self.assertFalse(plan.stop_override_granted)
                self.assertFalse(plan.mode_applied)
                self.assertIsNone(plan.serious_event_mode_id)
                self.assertTrue(all(c.refused for c in plan.channels))

    def test_invalid_caps_notice_zone_and_policy_inputs_are_refused(self):
        """Cure #3 & #6: strict cap, cascade_window_minutes, quiet_hours, and notice_zone checks."""
        mode = _active_mode()
        for bad_cap in (0, -1, True, False, 151, "150", None):
            with self.subTest(bad_blast_radius_cap=bad_cap):
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="urgent",
                        safety_adjacent=False,
                        channels=("sms",),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=CASCADE_MIN,
                        now=DAY_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        recipient_count=1,
                        blast_radius_cap=bad_cap,
                    )
        for bad_ord_cap in (-1, True, False, "10", None):
            with self.subTest(bad_ordinary_cap=bad_ord_cap):
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="routine",
                        safety_adjacent=False,
                        channels=("sms",),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=CASCADE_MIN,
                        now=DAY_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        recipient_count=1,
                        ordinary_cap=bad_ord_cap,
                    )
        for bad_zone in ("", "bad zone", "zone\x7fname", 123):
            with self.subTest(bad_zone=bad_zone):
                with self.assertRaises(se.SeriousEventError):
                    se.is_mode_active_for_notice(
                        mode, tenant_id=T_A, now=QUIET_NOW, notice_zone=bad_zone
                    )
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="urgent",
                        safety_adjacent=False,
                        channels=("sms",),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=CASCADE_MIN,
                        now=DAY_NOW,
                        mode=mode,
                        tenant_id=T_A,
                        notice_zone=bad_zone,
                    )
        for bad_cascade in (-1, True, "15", None):
            with self.subTest(bad_cascade=bad_cascade):
                with self.assertRaises(se.SeriousEventError):
                    se.plan_channels_under_mode(
                        urgency="routine",
                        safety_adjacent=False,
                        channels=("sms",),
                        tenant_timezone=CAMPUS_TZ,
                        quiet_hours=QUIET_HOURS,
                        cascade_window_minutes=bad_cascade,
                        now=DAY_NOW,
                        mode=mode,
                        tenant_id=T_A,
                    )

    def test_blast_radius_and_ordinary_caps_remain_strictly_bounded(self):
        mode = _active_mode()
        # Ordinary notice exceeding ordinary_cap (even below 150) is refused
        with self.assertRaisesRegex(se.SeriousEventRefused, "ordinary"):
            se.plan_channels_under_mode(
                urgency="routine",
                safety_adjacent=False,
                harm_correction=False,
                channels=("sms",),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=CASCADE_MIN,
                now=DAY_NOW,
                mode=mode,
                tenant_id=T_A,
                recipient_count=se.DEFAULT_ORDINARY_CAP + 1,
                blast_radius_cap=150,
            )
        # Even a critical notice during serious-event mode cannot unilaterally bypass E9.2 150 cap
        with self.assertRaisesRegex(se.SeriousEventRefused, "150"):
            se.plan_channels_under_mode(
                urgency="critical",
                safety_adjacent=True,
                harm_correction=False,
                channels=("sms", "email"),
                tenant_timezone=CAMPUS_TZ,
                quiet_hours=QUIET_HOURS,
                cascade_window_minutes=CASCADE_MIN,
                now=QUIET_NOW,
                mode=mode,
                tenant_id=T_A,
                recipient_count=151,
                blast_radius_cap=150,
            )

    def test_expired_mode_reverts_immediately_to_normal_posture(self):
        mode = _active_mode(activated_at=QUIET_NOW - timedelta(minutes=60), ttl_minutes=60)
        plan = se.plan_channels_under_mode(
            urgency="urgent",
            safety_adjacent=False,
            harm_correction=False,
            channels=("sms", "email"),
            tenant_timezone=CAMPUS_TZ,
            quiet_hours=QUIET_HOURS,
            cascade_window_minutes=CASCADE_MIN,
            now=QUIET_NOW,
            mode=mode,
            tenant_id=T_A,
            recipient_count=10,
        )
        self.assertFalse(plan.mode_applied)
        self.assertIsNone(plan.serious_event_mode_id)
        self.assertEqual(plan.audit_metadata, {})


class PrioritySchedulingAndOrdinaryRateBoundTest(unittest.TestCase):
    """FM-6, FM-7, FM-8: serious-event priority scheduling & bounded ordinary throughput."""

    def _item(self, notice_id, offset_s, urgency, *, safety_adjacent=False, zone=None, claim=False):
        return se.NoticeScheduleItem(
            notice_id=notice_id,
            created_at=QUIET_NOW - timedelta(seconds=offset_s),
            urgency=urgency,
            safety_adjacent=safety_adjacent,
            harm_correction=False,
            notice_zone=zone,
            claim_serious_event=claim,
        )

    def test_active_mode_prioritizes_serious_event_notices_and_caps_ordinary_per_beat(self):
        mode = _active_mode()
        items = [
            self._item("ord-1", 300, "routine"),
            self._item("ord-2", 250, "routine"),
            self._item("ord-3", 200, "elevated"),
            self._item("ord-4", 150, "routine"),
            self._item("ser-late", 10, "urgent"),
            self._item("ser-early", 50, "critical"),
        ]
        batch = se.schedule_pending_notices(
            items,
            mode=mode,
            tenant_id=T_A,
            now=QUIET_NOW,
            ordinary_max_per_beat=2,
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.serious_event_mode_id, mode.mode_id)
        self.assertEqual(
            [it.notice_id for it in batch.scheduled],
            ["ser-early", "ser-late", "ord-1", "ord-2"],
        )
        self.assertEqual(
            [it.notice_id for it in batch.deferred_ordinary],
            ["ord-3", "ord-4"],
        )

    def test_inactive_or_other_tenant_mode_keeps_normal_fifo_order(self):
        mode_b = _active_mode(tenant_id=T_B)
        items = [
            self._item("ord-1", 300, "routine"),
            self._item("ser-1", 10, "urgent"),
        ]
        batch = se.schedule_pending_notices(
            items,
            mode=mode_b,
            tenant_id=T_A,
            now=QUIET_NOW,
            ordinary_max_per_beat=1,
        )
        self.assertFalse(batch.mode_applied)
        self.assertIsNone(batch.serious_event_mode_id)
        self.assertEqual([it.notice_id for it in batch.scheduled], ["ord-1", "ser-1"])
        self.assertEqual(batch.deferred_ordinary, ())

    def test_zoned_mode_only_prioritizes_matching_zone_serious_notices(self):
        zoned = _active_mode(scope_zone="bldg-aspen")
        items = [
            self._item("ord-1", 300, "routine", zone="bldg-aspen"),
            self._item("ser-other-zone", 100, "urgent", zone="bldg-maple"),
            self._item("ser-aspen", 10, "urgent", zone="bldg-aspen"),
        ]
        batch = se.schedule_pending_notices(
            items,
            mode=zoned,
            tenant_id=T_A,
            now=QUIET_NOW,
            ordinary_max_per_beat=2,
        )
        self.assertTrue(batch.mode_applied)
        self.assertEqual(batch.scheduled[0].notice_id, "ser-aspen")
        # ser-other-zone is out-of-scope so it does not jump ahead of older items
        self.assertEqual([it.notice_id for it in batch.scheduled[1:]], ["ord-1", "ser-other-zone"])

    def test_smuggled_ordinary_item_in_schedule_is_refused(self):
        mode = _active_mode()
        items = [self._item("ord-smuggle", 10, "routine", claim=True)]
        with self.assertRaises(se.SeriousEventRefused):
            se.schedule_pending_notices(items, mode=mode, tenant_id=T_A, now=QUIET_NOW)

    def test_non_schedule_item_and_bad_zone_in_schedule_are_refused(self):
        """Cure #6: reject non-NoticeScheduleItem objects and malformed item.notice_zone."""
        mode = _active_mode()
        for bad_item in ({"notice_id": "x"}, "not-an-item", 42, None):
            with self.subTest(bad_item=bad_item):
                with self.assertRaises(se.SeriousEventError):
                    se.schedule_pending_notices([bad_item], mode=mode, tenant_id=T_A, now=QUIET_NOW)
        bad_zone_item = self._item("ord-bad-zone", 10, "routine", zone="bad zone")
        with self.assertRaises(se.SeriousEventError):
            se.schedule_pending_notices([bad_zone_item], mode=mode, tenant_id=T_A, now=QUIET_NOW)

    def test_renewal_chain_bounds_enforce_positive_elapsed_count_and_cumulative_duration(self):
        """Cure #4: pure renewal chain bounds reject zero-elapsed spin, >MAX_RENEWALS, and >MAX_CHAIN_DURATION."""
        root = QUIET_NOW
        # Zero-elapsed renewal (now == existing.activated_at) refused
        with self.assertRaises(se.SeriousEventError):
            se.validate_renewal_chain(
                prior_episode_count=1,
                root_activated_at=root,
                existing_activated_at=root,
                now=root,
                ttl_minutes=30,
            )
        # Valid renewal within count and duration passes
        se.validate_renewal_chain(
            prior_episode_count=se.MAX_RENEWALS_PER_CHAIN,
            root_activated_at=root,
            existing_activated_at=root + timedelta(minutes=60),
            now=root + timedelta(minutes=90),
            ttl_minutes=30,
        )
        # Exceeding MAX_RENEWALS_PER_CHAIN refused
        with self.assertRaises(se.SeriousEventRefused):
            se.validate_renewal_chain(
                prior_episode_count=se.MAX_RENEWALS_PER_CHAIN + 1,
                root_activated_at=root,
                existing_activated_at=root + timedelta(minutes=60),
                now=root + timedelta(minutes=90),
                ttl_minutes=30,
            )
        # Exceeding MAX_CHAIN_DURATION_MINUTES refused
        with self.assertRaises(se.SeriousEventRefused):
            se.validate_renewal_chain(
                prior_episode_count=1,
                root_activated_at=root,
                existing_activated_at=root,
                now=root + timedelta(minutes=se.MAX_CHAIN_DURATION_MINUTES - 10),
                ttl_minutes=60,
            )


class AuthorityAndStaticClockAuditTest(unittest.TestCase):
    """FM-1 & FM-12: role authorization check & zero wall-clock calls in serious_event.py."""

    def test_authorize_actor_accepts_approver_or_shield_officer_and_refuses_others(self):
        fake_conn = mock.MagicMock()

        def holds_approver(_conn, *, tenant_id, handle, role, zone=None):
            return handle == "dean-rivera" and role == "approver"

        def holds_shield(_conn, *, tenant_id, handle, role, zone=None):
            return handle == "shield-officer" and role == "shield_officer"

        def holds_none(_conn, *, tenant_id, handle, role, zone=None):
            return False

        with mock.patch("packages.spine.notify.serious_event.roles.holds", side_effect=holds_approver):
            self.assertEqual(
                se.require_serious_event_authority(
                    fake_conn, tenant_id=T_A, actor_ref="dean-rivera", scope_zone=None
                ),
                "approver",
            )
        with mock.patch("packages.spine.notify.serious_event.roles.holds", side_effect=holds_shield):
            self.assertEqual(
                se.require_serious_event_authority(
                    fake_conn, tenant_id=T_A, actor_ref="shield-officer", scope_zone=None
                ),
                "shield_officer",
            )
        with mock.patch("packages.spine.notify.serious_event.roles.holds", side_effect=holds_none):
            with self.assertRaises(se.SeriousEventUnauthorized):
                se.require_serious_event_authority(
                    fake_conn, tenant_id=T_A, actor_ref="r-okafor", scope_zone=None
                )

    def test_evaluate_posture_fails_closed_on_missing_approval_or_snapshot_or_malformed_policy(self):
        """Cure #3: unapproved notice, NULL recipient_count, or malformed policy fail closed."""
        nid = "00000000-0000-4000-8000-000000000201"
        src = SERIOUS_EVENT_MOD.read_text(encoding="utf-8")
        # Must use safe ::text comparison rather than raw ::uuid cast on untrusted JSONB
        self.assertNotIn("a.artifact->>'snapshot_id')::uuid", src)
        self.assertNotIn("o.payload_ref->>'notice_id')::uuid", src)

        def _make_conn(notice_row, policy_rows):
            cur = mock.MagicMock()
            cur.__enter__.return_value = cur
            cur.fetchone.side_effect = [notice_row, (CAMPUS_TZ,)]
            cur.fetchall.return_value = policy_rows
            conn = mock.MagicMock()
            conn.cursor.return_value = cur
            return conn

        valid_policy = [
            ("quiet_hours", QUIET_HOURS),
            ("fallback_cascade_window", {"minutes": 15}),
            ("blast_radius_cap", {"cap": 150}),
        ]
        # Missing approval_id -> SeriousEventRefused
        conn_unapproved = _make_conn((None, "urgent", True, False, 5), valid_policy)
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), mock.patch(
            "packages.spine.notify.serious_event.send_frozen", return_value=(False, False)
        ):
            with self.assertRaisesRegex(se.SeriousEventRefused, "approval"):
                se.evaluate_notice_dispatch_posture(
                    conn_unapproved, tenant_id=T_A, notice_id=nid, now=QUIET_NOW
                )

        # Missing recipient_count -> SeriousEventRefused
        conn_no_snap = _make_conn(
            ("00000000-0000-4000-8000-000000000301", "urgent", True, False, None),
            valid_policy,
        )
        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), mock.patch(
            "packages.spine.notify.serious_event.send_frozen", return_value=(False, False)
        ):
            with self.assertRaisesRegex(se.SeriousEventRefused, "recipient_count"):
                se.evaluate_notice_dispatch_posture(
                    conn_no_snap, tenant_id=T_A, notice_id=nid, now=QUIET_NOW
                )

        # Malformed fallback_cascade_window -> SeriousEventRefused
        for bad_fcw in ("bad", {"minutes": True}, {"minutes": -1}, {"minutes": "15"}, {}):
            with self.subTest(bad_fcw=bad_fcw):
                bad_policy = [
                    ("quiet_hours", QUIET_HOURS),
                    ("fallback_cascade_window", bad_fcw),
                    ("blast_radius_cap", {"cap": 150}),
                ]
                conn_bad_pol = _make_conn(
                    ("00000000-0000-4000-8000-000000000301", "urgent", True, False, 5),
                    bad_policy,
                )
                with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), mock.patch(
                    "packages.spine.notify.serious_event.send_frozen", return_value=(False, False)
                ):
                    with self.assertRaises(se.SeriousEventRefused):
                        se.evaluate_notice_dispatch_posture(
                            conn_bad_pol, tenant_id=T_A, notice_id=nid, now=QUIET_NOW
                        )

    def test_activate_checks_authority_inside_transaction_and_maps_unique_violation(self):
        """Cure #6: transactional authority check + UniqueViolation -> SeriousEventRefused."""
        import psycopg.errors

        events = []

        class _TxCtx:
            def __enter__(self):
                events.append("tx_enter")
                return self

            def __exit__(self, exc_type, exc, tb):
                events.append("tx_exit")
                return False

        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        cur.fetchone.return_value = None

        def _exec(sql, params=None):
            if "INSERT INTO spine.serious_event_modes" in sql:
                raise psycopg.errors.UniqueViolation("duplicate live mode")

        cur.execute.side_effect = _exec
        conn = mock.MagicMock()
        conn.transaction.side_effect = _TxCtx
        conn.cursor.return_value = cur

        def _auth(*args, **kwargs):
            events.append("auth_check")
            return "approver"

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"), mock.patch(
            "packages.spine.notify.serious_event.require_serious_event_authority", side_effect=_auth
        ):
            with self.assertRaises(se.SeriousEventRefused):
                se.activate_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    actor_ref="dean-rivera",
                    reason="Concurrent activation witness",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                )
        self.assertEqual(events[:2], ["tx_enter", "auth_check"])

    def test_renew_and_stand_down_reject_unauthorized_actor_before_mode_existence(self):
        """Cure #6: unauthorized actor gets SeriousEventUnauthorized even for missing mode_id."""
        missing_id = "00000000-0000-4000-8000-000000000999"
        cur = mock.MagicMock()
        cur.__enter__.return_value = cur
        # First query checks role existence -> False; mode lookup must never even execute
        cur.fetchone.return_value = (False,)
        conn = mock.MagicMock()
        conn.transaction.return_value.__enter__.return_value = None
        conn.cursor.return_value = cur

        with mock.patch("packages.spine.notify.serious_event.assert_session_tenant"):
            with self.assertRaises(se.SeriousEventUnauthorized):
                se.renew_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    mode_id=missing_id,
                    actor_ref="r-okafor",
                    reason="Unauthorized probe of missing mode",
                    now=QUIET_NOW,
                    ttl_minutes=30,
                )
            with self.assertRaises(se.SeriousEventUnauthorized):
                se.stand_down_serious_event_mode(
                    conn,
                    tenant_id=T_A,
                    mode_id=missing_id,
                    actor_ref="r-okafor",
                    reason="Unauthorized probe of missing mode",
                    now=QUIET_NOW,
                )

    def test_serious_event_module_never_reads_wall_clock_or_sql_now(self):
        src = SERIOUS_EVENT_MOD.read_text(encoding="utf-8")
        tree = ast.parse(src, filename=str(SERIOUS_EVENT_MOD))
        docs = {
            id(n.body[0].value)
            for n in ast.walk(tree)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef))
            and n.body
            and isinstance(n.body[0], ast.Expr)
            and isinstance(n.body[0].value, ast.Constant)
            and isinstance(n.body[0].value.value, str)
        }
        sql_clock = re.compile(
            r"\b(?:now\s*\(|current_timestamp|clock_timestamp|statement_timestamp|transaction_timestamp)\b",
            re.IGNORECASE,
        )
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                attr = node.func.attr
                base = node.func.value
                bname = base.id if isinstance(base, ast.Name) else None
                if attr in ("now", "utcnow", "today") and bname in ("datetime", "date"):
                    self.fail(f"wall-clock call {bname}.{attr} found in serious_event.py")
                if attr in ("time", "time_ns", "monotonic") and bname == "time":
                    self.fail(f"wall-clock call time.{attr} found in serious_event.py")
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and id(node) not in docs
                and sql_clock.search(node.value)
            ):
                self.fail(f"SQL clock read found in serious_event.py: {node.value!r}")


if __name__ == "__main__":
    unittest.main()
