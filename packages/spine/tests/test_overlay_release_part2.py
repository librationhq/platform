"""M5a — THE RELEASE (part 2): `NeverRenderedWebCardIsOwnedAndEnds`, moved
verbatim from `test_overlay_release.py` so the non-waiting classes run in their
own module while this class keeps its shared `_TOGETHER` database-clock wait.
"""
import importlib
import json
import pathlib
import sys
import unittest
import uuid

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.tests import test_living_loop as living  # noqa: E402
from packages.spine.tests import test_overlay_release as orl  # noqa: E402

_R1 = orl._R1
_R2 = orl._R2
_label = orl._label


# ═════════════════════════════════════════════════════════════════════════
# A WEB DISTRESS CARD WITH NO RENDER CONFIRMATION FROM ITS PAGE — the
# founder's ruling 246 (`exchange/RULINGS_2026-10-11.md:49`) and the option
# he chose, cited by that line alone. In code, pass 1c takes and pages a card
# whose age exceeds the PROVISIONAL minutes (PS-108, under ruling 72; its
# 2 minutes equal ruling 189's cadence); from then on, the act of ruling 126
# applies as on a texted card. Investigator 4955 (INV-J6) found that a crash,
# a shut tab, a stale bundle or a queued report leaves it `engaged`: no episode, page, clock,
# no human. Written by maker 4956 on 2026-10-11, RED on EM-1's tip
# `df4ffa79` before pass 1c, the widened act and the claimed owner's clock.
#
# THE CLOCKS, AND HOW EACH IS CONTROLLED. A card's age is
# `spine.cards.created_at`, which no trigger guards; these witnesses
# backdate it (`test_paging`'s and `test_stale_clock`'s precedent) — three
# minutes for a card past the provisional two, nothing for a young one. The
# claimed owner's clock starts at the claim, a staged fact the 0127 guard
# keeps immutable, so W-J6-3 waits on the DATABASE clock instead
# (`gh.cutc_until`, test_governed_handoff's own way). No trigger disabled,
# no skip. Fictional campuses, handles and wording only.
# ═════════════════════════════════════════════════════════════════════════
_R3 = "Fictional: third call-back from the desk; line busy."
_R4 = "Fictional: fourth call-back from the desk; no answer."
_R5 = "Fictional: fifth call-back from the desk; voicemail left."
#: The never-rendered web card's whole verified chain once it has ended.
_WEB_END = ["report.received", "redirect.handoff_progress", "page.sent",
            "redirect.handoff_progress", "redirect.contact_attempted",
            "redirect.handoff_confirmed", "redirect.handoff_progress"]

# ═════════════════════════════════════════════════════════════════════════
# THE EIGHT WAIT TOGETHER (maker 7076, 2026-11-03, root 6319's ruling of that
# day on investigator 7072's measure). Eight witnesses of the class below wait
# on the DATABASE clock while ruling 189's real cadence passes: about seventeen
# minutes one after another, and CI's statespec shard holding this module ran
# past its cap. Each already builds its own isolated campus, so their clocks
# are independent, and they now wait TOGETHER: the module waits about as long
# as the longest chain (W-J6-17's), not the sum.
#
# How. The first of the eight that unittest runs starts all eight bodies, each
# in its own thread on its own instance of the class. They take TURNS: one lock
# is held by whichever body is acting and is handed over only inside a wait
# (`_until`, which calls `gh.cutc_until` itself, with the same condition, bound
# and message). No two bodies act at once; only their waits overlap. Each test
# then raises its OWN body's failure, so a red names its scenario.
#
# How this could go wrong, each named first, and what holds it:
#  1. a test reports green though its body never ran or never ended: every
#     outcome starts as an error, and only a body that returns having passed
#     at least one of its waits clears it (each of the eight has one or more);
#  2. a failure reported under another test's name, or hidden by an earlier
#     one: one outcome per test name, each raised by its own test;
#  3. a body acting on another body's campus: the campus lives in two process
#     globals (`db_util.TENANT`, and `SPINE_TENANT_ID` in the environment), so
#     each turn restores its own, and every fixture starts from the base, so
#     each patch a fixture starts restores the base, in whatever order;
#  4. a bound loosened or a wait shortened: the wait is `gh.cutc_until`,
#     entered at the same point with the same arguments;
#  5. two bodies acting at once on the one app: the turn lock;
#  6. the last body's campus leaking into the tests after the eight: the base
#     is restored once all eight have ended.
# ponytail: threads taking turns in one process. Ceiling: a FIXTURE window (an
# attempt or a render "still under two minutes old") also absorbs the turns of
# the other bodies acting meanwhile, seconds against windows of about a minute;
# if turns ever grow near a window, run each body in its own process instead.
import os  # noqa: E402
import threading  # noqa: E402


def _campus():
    """The two process globals a campus lives in (failure mode 3)."""
    return db_util.TENANT, dict(os.environ)


def _enter(campus):
    """Make a campus from `_campus()` the process's own again."""
    tenant, env = campus
    db_util.TENANT = tenant
    for key in set(os.environ) - set(env):
        del os.environ[key]
    os.environ.update(env)


def _run_together(cls):
    """Run the bodies of `cls._TOGETHER` TOGETHER (above): {test name: the
    failure its body raised, or None once its body returned}."""
    turn, base = threading.Lock(), _campus()
    outcomes = {name: RuntimeError(f"{name}: its body never ended beside the other waiting witnesses")
                for name in cls._TOGETHER}

    def body(case):
        name = case._testMethodName
        with turn:
            _enter(base)
            try:
                getattr(case, name)()
                outcomes[name] = None if case._waits else RuntimeError(
                    f"{name}: its body returned without passing a single wait")
            except Exception as failure:  # noqa: BLE001 — raised again by its own test
                outcomes[name] = failure
            if not case.doCleanups() and outcomes[name] is None:
                outcomes[name] = RuntimeError(f"{name}: a cleanup failed")

    threads = []
    for name in cls._TOGETHER:
        case = cls(name)
        case._turn = turn
        threads.append(threading.Thread(target=body, args=(case,), name=name, daemon=True))
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()
    _enter(base)
    return outcomes


class NeverRenderedWebCardIsOwnedAndEnds(unittest.TestCase):
    """Ruling 246: a web distress card with no render confirmation from its
    page is taken and paged once past PS-108's provisional minutes, and
    a named human may then record their own attempt exactly as on a texted
    card, and a claimed owner's silence escalates on ruling 189's cadence.

    The class builds its own database. W-J6-1 runs on the seed campus (the
    one the living loop's stranger exports); W-J6-2 and W-J6-3 each on a
    fresh isolated campus.
    """
    _sign_in = living.LivingLoop._sign_in
    _authority = living.LivingLoop._authority
    _skeptic = living.LivingLoop._skeptic
    _overlay_of = orl.SmsDistressCardIsSeenByTheHumanOnCall._overlay_of
    _attempt = orl.TextedEmergencyEndsByANamedHumansOwnAttempt._attempt
    #: THE EIGHT WAIT TOGETHER (above), the longest chain first.
    _TOGETHER = ("test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung",
                 "test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated",
                 "test_W_J6_16_a_RE_CLAIM_restarts_the_rung",
                 "test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE",
                 "test_W_J6_8_an_attempt_AFTER_the_claim_restarts_the_owners_two_minutes",
                 "test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock",
                 "test_W_J6_13_an_owner_acting_on_the_SECOND_attempt_is_not_escalated",
                 "test_W_J6_15_a_SECOND_seats_attempt_resets_the_claimed_owners_clock")
    _turn = None      # the turn lock, on a body's own instance only
    _waits = 0        # the waits a body's own instance has passed
    _outcomes = None  # {test name: failure or None}, once per class run

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        cls._outcomes = None

    def _ran_together(self):
        """On the instance unittest runs: run the eight bodies together once
        per class run, raise this test's own failure if its body failed, and
        return True (its body has run). On a body's own instance: False, so
        the body runs now (THE EIGHT WAIT TOGETHER, above)."""
        if self._turn is not None:
            return False
        cls = type(self)
        if cls._outcomes is None:
            cls._outcomes = _run_together(cls)
        failure = cls._outcomes[self._testMethodName]
        if failure is not None:
            raise failure
        return True

    def _until(self, sql, args, bound, what):
        """`gh.cutc_until` itself, the turn handed to the other bodies while
        this one waits, and this body's campus restored when it acts again."""
        mine = _campus()
        self._turn.release()
        try:
            gh.cutc_until(self, sql, args, bound, what)
        finally:
            self._turn.acquire()
            _enter(mine)
        self._waits += 1

    def _web(self, place):
        """One web danger report through the real intake, never rendered:
        (its report id, its card id)."""
        response = self.client.post("/api/reports", json={
            "content_text": "There is a fire near the fictional " + place + " " + _label()})
        self.assertEqual(response.status_code, 200, response.text)
        data = response.json()
        self.assertIs(data["emergency_redirect"], True, "FIXTURE: no danger word read")
        self.assertEqual(self._overlay_of(data["card_id"]), "engaged",
                         "FIXTURE: the wire did not trip")
        self._web_render_tokens = getattr(self, "_web_render_tokens", {})
        self._web_render_tokens[data["report_id"]] = data["render_token"]
        return data["report_id"], data["card_id"]

    def _render(self, report):
        """Confirm this real web intake using its original receipt."""
        return self.client.post(
            f"/api/reports/{report}/deflection-rendered",
            json={"render_token": self._web_render_tokens[report]})

    def _age(self, card, minutes=3):
        """Backdate a card's birth: the clock this unit reads (FIXTURE)."""
        self.conn.execute(
            "UPDATE spine.cards SET created_at = now() - make_interval(mins => %s) "
            "WHERE tenant_id = %s AND card_id = %s", (minutes, db_util.TENANT, card))

    def _staged(self, card, literal):
        return self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = %s", (db_util.TENANT, card, literal)).fetchone()[0]

    def _clock_tasks(self, card):
        return [r[0] for r in self.conn.execute(
            "SELECT kind FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s ORDER BY opened_at", (db_util.TENANT, card)).fetchall()]

    @staticmethod
    def _longest_sentence(text):
        """Words in the longest sentence of `text` (whitespace tokens; a
        sentence ends at `.`, `!` or `?` followed by a space) — AC-7's bar
        is 20 (J6 round 4, door 5042's round-3 A4)."""
        import re
        return max(len(part.split()) for part in re.split(r"(?<=[.!?])\s+", text.strip()))

    def _claim(self, episode):
        claim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional on-call takes the web report."})
        self.assertEqual(claim.status_code, 200, claim.text)
        self.assertEqual((claim.json()["owner_handle"], claim.json()["owner_status"]),
                         ("dean-rivera", "active"))

    def test_a_WEB_card_whose_page_NEVER_CONFIRMED_the_guidance_is_PAGED_OWNED_and_ENDED_by_a_HUMANS_OWN_ATTEMPT(self):
        """W-J6-1 — end to end (ruling 246; INV-J6 §1's drive, reproduced),
        witnesses (a), (b) and (c) of the unit.

        Failure mode: a person reports danger on the web and her page never
        confirms the guidance; her card sits `engaged` with no episode, no
        page and no human — or, once seen, it can never end lawfully; or it
        is taken, or its act opened, before its page could still render; or
        the record claims a render, a send or a reach.

        Construction: the seed campus (`gh.handoff_fixture`), one on-call
        row, the local test TSA; two web danger reports through
        `POST /api/reports`, neither rendered — `old`, its card backdated
        three minutes, and `young`, not backdated; the worker's own beat,
        signed; every human act a console route as `dean-rivera`.

        Legs: 1 beat 1; 2 the operator's list names exactly `old`, manual /
        `no_compatible_predecessor` / `discovery_only`, paged; `young` has no
        episode; 3 one page, for `old`; 4 a named human claims it; 5 the
        young card's attempt is refused 409, the sentence naming the moment
        it becomes eligible, nothing staged; 6 the holds read opens the act
        on `old` (`attempt_open`) and not on `young`; 7 the seated operator
        enters an attempt of their own on `old` → contact_attempted; 8:
        incumbent confirmation applies; 9 the beat ends the episode
        `human_confirmed`; 10 the stranger verifies the route's export GREEN:
        the human's attempt in their name, and no deflection.

        σ (the builder's, once green): σ1 delete pass 1c's loop → leg 2;
        σ2 drop pass 1c's age clause → leg 2 (`young` listed too); σ3 drop
        the act's web branch → leg 5 (the young card's sentence names no
        moment; leg 7 would 409 after it); σ4 drop the act's age check →
        leg 5 (200).

        First assertion expected to fail before the build: leg 2, the list
        naming `old` (`[] != [old]`). A red before leg 2 is a fixture failure.
        """
        gh.handoff_fixture(self)
        seed = db_util.TENANT
        self.sign, _ca, ca_path = self._authority()
        self.conn.execute("INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
                          "VALUES(%s,%s)", (seed, "fictional-web-oncall"))
        _, old = self._web("hall")
        _, young = self._web("annex")
        self._age(old)
        # 1. BEAT 1
        first = gh.cutc_beat(self, None, "fictional-j6-w1", sign=self.sign)
        self.assertEqual(first["errors"], {}, first["errors"])
        # 2. the operator's list names exactly the card past the clock
        gh.handoff_login(self)
        listed = self.client.get("/api/console/emergency-handoffs")
        self.assertEqual(listed.status_code, 200, listed.text)
        items = listed.json()["items"]
        self.assertEqual([i["card_id"] for i in items], [old],
                         "the web report whose page never confirmed is on no human's list")
        item = items[0]
        self.assertEqual(
            (item["phase"], item["manual_reason"], item["origin_basis"],
             item["first_due_at"], item["predecessor"], item["artifact_id"],
             item["owner_status"], item["attempts"], item["page_status"]),
            ("manual_required", "no_compatible_predecessor", "discovery_only",
             None, None, None, "unassigned", [], "recorded_seam"))
        episode = item["episode_id"]
        self.assertIsNone(gh.cutc_episode(self, young), "a card whose page may still render was taken")
        # 3. one page, for the old card
        pages = gh.cutc_pages(self)
        self.assertEqual([(p["subject_id"], p["card_id"]) for p in pages], [(episode, old)])
        # 4. a named human claims it
        self._claim(episode)
        # 5. the young card: refused, the sentence naming when it opens
        opens = self.conn.execute(
            "SELECT to_char((created_at + interval '2 minutes') AT TIME ZONE 'UTC', "
            "'YYYY-MM-DD HH24:MI:SS') FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (seed, young)).fetchone()[0]
        early = self._attempt(young)
        self.assertEqual(early.status_code, 409, early.text)
        self.assertIn(opens + " UTC", early.json()["detail"])
        # (J6 round 4, door 5042's round-3 A5, doors 5040's and 5041's
        # round-3 A3 and A2: one clock, one phrasing — the row's and the
        # refusal's anchor is "after this case opened", his Ledger word; and
        # no sentence over 20 words.)
        self.assertIn("minutes after this case opened", early.json()["detail"])
        self.assertLessEqual(self._longest_sentence(early.json()["detail"]), 20)
        self.assertEqual(self._staged(young, "redirect.contact_attempted"), 0)
        self.assertEqual(self._overlay_of(young), "engaged")
        # 6. the holds read opens the act on the old card only
        for card, open_ in ((old, True), (young, False)):
            holds = self.client.get(f"/api/console/cards/{card}/holds")
            self.assertEqual(holds.status_code, 200, holds.text)
            self.assertEqual((holds.json().get("attempt_open"), holds.json().get("sms_only")),
                             (open_, False), card)
            # (J6 round 2, doors 4992 A3 and 4993 A7: the read says the card
            # is a web report whose page has not confirmed, so the row may
            # promise the attempt; a card of another channel is told none.)
            self.assertIs(holds.json().get("unrendered_web"), True, card)
            # (J6 round 2, door 4992's A5: the row's minutes come from the
            # read, PS-108's own value, never a literal in the page.)
            from packages.spine.triage.release import UNRENDERED_MINUTES
            self.assertEqual(holds.json().get("unrendered_minutes"), UNRENDERED_MINUTES, card)
        # 7. the seated operator enters an attempt of their own
        attempted = self._attempt(old)
        self.assertEqual(attempted.status_code, 200, attempted.text)
        self.assertEqual(self._overlay_of(old), "contact_attempted")
        # 8. the incumbent confirmation applies
        confirmed = self.client.post(f"/api/console/cards/{old}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual(self._overlay_of(old), "handoff_confirmed")
        # 9. the beat ends the episode by the human's confirmation
        second = gh.cutc_beat(self, None, "fictional-j6-w1", sign=self.sign)
        self.assertEqual(second["errors"], {}, second["errors"])
        self.assertEqual((gh.cutc_episode(self, old) or {}).get("phase"), "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, old),
                         ["discovered", "owner_claimed", "human_confirmed"])
        self.assertEqual(self._clock_tasks(old), [], "the claimed owner's clock fired early")
        # 10. the stranger: the route's export, the published verifier, GREEN
        events = self._skeptic(old, ca_path)
        chain = [e for e in events if e["card_id"] == old]
        self.assertEqual([e["literal"] for e in chain], _WEB_END)
        self.assertEqual(
            [(e["actor_type"], e["actor_ref"], e["payload"]) for e in chain
             if e["literal"] == "redirect.contact_attempted"],
            [("human", "dean-rivera",
              {"variant": "human_recorded", "by": "dean-rivera", "reason": _R1})])

    def test_a_LATE_render_after_the_MANUAL_episode_still_ends_by_the_HUMANS_confirmation(self):
        """W-J6-2 — witness (d) of the unit.

        Failure mode: a web card taken as a manual obligation past the clock
        and then rendered late (the tab came back) is stranded — the episode
        never closes, the render's own advance is refused, or the late
        render re-arms an automatic ladder that the episode can no longer
        enter; or an attempt a human recorded is accepted on a card the
        surface did render, claiming a second, invented contact.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        then the surface's late `POST …/deflection-rendered`; a beat; the
        console as `dean-rivera`.

        Legs: D1 beat 1 → manual / `no_compatible_predecessor`; D2 the late
        render seals and advances the card to `contact_attempted`; D3 a beat
        leaves the episode manual (the card lost the automatic ladder, said
        plainly); D4 the human's attempt is refused 409 — the render is this
        card's contact — with nothing staged; D5 the confirmation applies and
        the episode reads `human_confirmed` (0127's `eh_existing_fact_mirror`).

        σ: drop the act's render check (the `surface` clause in
        `web_unrendered`) → D4 200. First assertion expected to fail before
        the build: D1, no episode.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("library")
        self._age(card)
        # D1
        gh.cutc_beat(self, None, "fictional-j6-w2")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual((found.get("phase"), found.get("manual_reason")),
                         ("manual_required", "no_compatible_predecessor"))
        # D2. the page comes back and confirms the guidance, late
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self.assertEqual(late.json(), {"sealed": True, "already_sealed": False})
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # D3. the episode stays the manual obligation it was
        gh.cutc_beat(self, None, "fictional-j6-w2")
        kept = gh.cutc_episode(self, card) or {}
        self.assertEqual((kept.get("phase"), kept.get("manual_reason")),
                         ("manual_required", "no_compatible_predecessor"))
        # D4. the render is this card's contact: a recorded one is refused
        gh.handoff_login(self)
        # (J6 round 4, door 5041's round-3 A1, σA2: a render with no recorded
        # attempt never reads as coming "after the attempt was recorded".)
        self.assertIs(self._holds(card).get("rendered_after_attempt"), False,
                      "a render with no recorded attempt read as following one")
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertEqual(self.conn.execute(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' AND payload->>'variant' = 'human_recorded'",
            (db_util.TENANT, card)).fetchone()[0], 0)
        # D5. the confirmation closes the episode
        confirmed = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        gh.cutc_beat(self, None, "fictional-j6-w2")
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "human_confirmed")
        self.assertEqual(gh.cutc_operations(self, card), ["discovered", "human_confirmed"])

    def test_a_CLAIMED_owners_silence_ESCALATES_on_the_CADENCE(self):
        """W-J6-3 — witness (f) of the unit: ruling 189 (`exchange/RULINGS_2026-09-30.md:428`)
        sets 2 minutes a contact and 3 attempts, then the next rung; here on a claimed manual episode.

        Failure mode: a named human claims the emergency and then nothing
        happens — no attempt, no confirmation — and no clock notices; or the
        clock fires before the owner had their two minutes; or an owner who
        keeps recording attempts and never confirms holds it forever.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` claims it and records three attempts; then a wait on
        the DATABASE clock until the third attempt is two minutes old
        (bound 150 s); a fourth attempt; the worker's beat.

        Legs: F1 a beat right after the claim and three attempts opens no
        clock task; F2 past the cadence, with a fourth attempt just made, one
        beat opens ONE `handoff_unconfirmed` task on floor 4's own engine —
        its seal `report.stale_escalated` names the episode, and the card's
        `stale_pending` is set; F3 a further beat opens nothing more.

        σ (the builder's, once green): σf1 delete the clock's arm → F2;
        σf2 the cadence's minutes to 0 → F1; σf3 count every attempt, not the
        first three (drop the `LIMIT`) → F2. First assertion expected to
        fail before the build: the episode (no pass 1c), before any wait.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("gym")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w3")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        for reason in (_R1, _R2, _R3):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        # F1. within the owner's two minutes: no clock (the beat's errors
        # first, J6 round 2: an absence is no witness over a failed organ)
        quiet = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(quiet["errors"], {}, quiet["errors"])
        self.assertEqual(self._clock_tasks(card), [])
        # F2. past the third attempt's two minutes, a fourth does not reset it
        self._until("SELECT clock_timestamp() > max(created_at) + interval '2 minutes' "
                      "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                      "AND literal = 'redirect.contact_attempted'",
                      (db_util.TENANT, card), 150, "the third attempt two minutes old")
        self.assertEqual(self._attempt(card, _R4).status_code, 200)
        gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"])
        seals = [r[0] for r in self.conn.execute(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'report.stale_escalated'", (db_util.TENANT, card)).fetchall()]
        self.assertEqual([(s["kind"], s["episode_id"]) for s in seals],
                         [("handoff_unconfirmed", found["episode_id"])])
        # (J6 round 3, door 5042's A1: the seal names what the clock measured
        # — the third attempt's moment, not the fourth's, and never "the
        # owner's last act".)
        third = self.conn.execute(
            "SELECT created_at FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' ORDER BY created_at OFFSET 2 LIMIT 1",
            (db_util.TENANT, card)).fetchone()[0]
        self.assertEqual((seals[0].get("cadence_from"), "owner_last_acted_at" in seals[0]),
                         (third.isoformat(), False))
        self.assertIs(self.conn.execute(
            "SELECT stale_pending FROM spine.cards WHERE tenant_id = %s AND card_id = %s",
            (db_util.TENANT, card)).fetchone()[0], True)
        # F3. told once
        gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"])
        self.assertEqual(self._staged(card, "report.stale_escalated"), 1)
        # F4 (J6 round 2, door 4993's A5). A named human answers the clock;
        # the next beat does not undo the answer while no attempt is new.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the on-call desk took over the call-backs."})
        self.assertEqual(answered.status_code, 200, answered.text)
        after = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(after["errors"], {}, after["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a named human's answer was undone by the next sweep")
        self.assertEqual(self._staged(card, "report.stale_escalated"), 1)
        # F5. a new attempt, the cadence still spent: one new task
        self.assertEqual(self._attempt(card, _R5).status_code, 200)
        rearmed = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(rearmed["errors"], {}, rearmed["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed", "handoff_unconfirmed"])
        self.assertEqual(self._staged(card, "report.stale_escalated"), 2)
        # F6 (J6 round 5, door 5041's round-4 A1, its probe PS2, σS2: the
        # hand's ruling-189 reading holds for the re-arm too). The second task
        # is answered; a second fictional seat (a copy of the fixture's
        # operator row, DIRECT FIXTURE) records an attempt; the next beat
        # opens one new task.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the desk handed the call-backs to a colleague."})
        self.assertEqual(answered.status_code, 200, answered.text)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        rearmed = gh.cutc_beat(self, None, "fictional-j6-w3")
        self.assertEqual(rearmed["errors"], {}, rearmed["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"] * 3,
                         "a second seat's attempt after an answer did not re-arm the clock")

    def test_W_J6_4_a_YOUNG_web_card_with_NO_live_hold_is_refused_for_its_STATE_never_promised_a_TIME(self):
        """W-J6-4 — the act's order of refusals (door 4992's A2).

        Failure mode: a web report that tripped no wire (overlay `none`) is
        told, while young, that "a named human may record their own attempt
        here from" a moment — a promise the act will break, because at that
        moment it refuses the state instead.

        Construction: one fresh isolated campus; one ordinary web report
        through `POST /api/reports` whose overlay is read `none` (FIXTURE),
        not backdated; the console as `dean-rivera`.

        Leg: the attempt is refused 409 naming the state `'none'`, with no
        moment in it, and nothing is staged.

        σ: the live-hold check moved back below the age check (`release.py`)
        → the refusal names a moment. First assertion expected to fail
        before the cure: `"'none'" not found in` the young-card sentence.
        """
        gh.handoff_isolated_store_fixture(self)
        response = self.client.post("/api/reports", json={
            "content_text": "The fictional study lamp needs a new shade " + _label()})
        self.assertEqual(response.status_code, 200, response.text)
        card = response.json()["card_id"]
        self.assertEqual(self._overlay_of(card), "none", "FIXTURE: the text tripped the wire")
        gh.handoff_login(self)
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        self.assertIn("'none'", refused.json()["detail"])
        self.assertNotIn(" UTC", refused.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0)
        from packages.spine.triage import handoff
        from packages.spine.triage.release import UNRENDERED_MINUTES
        self._age(card, UNRENDERED_MINUTES + 1)
        self.assertEqual(handoff._nominate(self.conn, db_util.TENANT, handoff._UNRENDERED_ENGAGED,
                                           (db_util.TENANT, UNRENDERED_MINUTES, 20)), [])

    def _holds(self, card):
        holds = self.client.get(f"/api/console/cards/{card}/holds")
        self.assertEqual(holds.status_code, 200, holds.text)
        return holds.json()

    def test_W_J6_5_a_render_AFTER_the_humans_attempt_closes_the_attempt_and_the_row_SAYS_so(self):
        """W-J6-5 — the attempt, then a late render (door 4992's A1, its P5
        order; the hand's decision that both predicates read the seal).

        Failure mode: the page confirms the guidance after a named human
        recorded an attempt, and the record cannot tell — the act stays open
        on a card the surface did render, inviting a second, invented
        contact, and the operator is never told the guidance landed.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` records an attempt; then the surface's late
        `POST …/deflection-rendered`; the console's holds read.

        Legs: R1 the attempt moves the card; R2 the late render seals only
        its deflection (the card is already `contact_attempted`); R3 the
        holds read closes the act and says the render came after the
        attempt (`attempt_open` false, `rendered_after_attempt` true); R4 a
        second attempt is refused 409 as on a rendered card, nothing staged;
        R5 the confirmation still closes the episode.

        σ: `web_unrendered` stops reading `redirect.deflection_sealed` → R3.
        First assertion expected to fail before the cure: R3,
        `(True, None) != (False, True)`.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("chapel")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w5")
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "manual_required")
        gh.handoff_login(self)
        # R1
        self.assertEqual(self._attempt(card).status_code, 200)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # R2
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self.assertEqual(late.json(), {"sealed": True, "already_sealed": False})
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        # R3
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (False, True))
        # R4
        again = self._attempt(card, _R2)
        self.assertEqual(again.status_code, 409, again.text)
        # (re-pinned 2026-10-12, J6 round 5, door 5042's round-4 A1: the
        # refusal says it in the panel's words; ~~"rendered deflection"~~.)
        # (re-pinned 2026-10-13, J6 round 6, door 5042's round-5 B1:
        # ~~"that showing is the contact attempt"~~ was false on THIS card —
        # the human's attempt is its one recorded contact; the render, coming
        # after, staged only its seal. The refusal now says only what holds
        # on every rendered shape, and the record is read beside it.)
        self.assertIn("no further attempt is recorded here", again.json()["detail"])
        self.assertNotIn("is the contact attempt", again.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 1)
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT literal || coalesce(':' || (payload->>'variant'), '') FROM spine.event_staging "
            "WHERE tenant_id = %s AND card_id = %s AND literal IN "
            "('redirect.contact_attempted', 'redirect.deflection_sealed') ORDER BY staging_seq",
            (db_util.TENANT, card)).fetchall()],
            ["redirect.contact_attempted:human_recorded", "redirect.deflection_sealed"],
            "the record is not: the human's attempt, then the page's seal")
        # R5
        confirmed = self.client.post(f"/api/console/cards/{card}/handoff-confirmed",
                                     json=gh.CUTC_CONFIRM)
        self.assertEqual(confirmed.status_code, 200, confirmed.text)
        self.assertEqual((gh.cutc_episode(self, card) or {}).get("phase"), "human_confirmed")

    def test_W_J6_6_a_card_SEALED_before_M5a_is_NOT_treated_as_never_rendered(self):
        """W-J6-6 — the pre-M5a shape (door 4993's A4; the hand's decision).

        Failure mode: a web card whose deflection was sealed before M5a (the
        seal staged, the overlay still `engaged`: `api/app.py`'s own
        deploy-boundary case, "no backfill") is read as never rendered —
        paged as a manual obligation and opened to a recorded attempt, as
        if the guidance had never reached the person.

        Construction: one fresh isolated campus; one web danger report;
        its `redirect.deflection_sealed` staged directly, in the render
        route's own payload (DIRECT FIXTURE — no product path writes the
        seal without the advance since M5a); the card backdated three
        minutes; one beat; the console as `dean-rivera`.

        Legs: M1 the beat takes no episode; M2 the attempt is refused 409 as
        on a rendered card, nothing staged; M3 the holds read opens no act.

        σ: pass 1c stops reading the seal → M1; `web_unrendered` stops
        reading it → M2. First assertion expected to fail before the cure:
        M1, an episode where none is owed.
        """
        gh.handoff_isolated_store_fixture(self)
        report, card = self._web("boathouse")
        self.conn.execute(
            "INSERT INTO spine.event_staging (tenant_id, card_id, literal, payload) "
            "VALUES (%s, %s, 'redirect.deflection_sealed', %s)",
            (db_util.TENANT, card, json.dumps({
                "surface": "member_web", "report_ref": report,
                "_actor": {"type": "system_job", "ref": "member_web_surface"}})))
        self.assertEqual(self._overlay_of(card), "engaged", "FIXTURE: the seal moved the card")
        self._age(card)
        # M1 (the beat's own errors first: an absence is no witness over a
        # pass that failed)
        beat = gh.cutc_beat(self, None, "fictional-j6-w6")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertIsNone(gh.cutc_episode(self, card), "a sealed card was paged as never rendered")
        # M2
        gh.handoff_login(self)
        refused = self._attempt(card)
        self.assertEqual(refused.status_code, 409, refused.text)
        # (re-pinned 2026-10-12, J6 round 5, door 5042's round-4 A1: the
        # refusal says it in the panel's words; ~~"rendered deflection"~~.)
        # (re-pinned 2026-10-13, J6 round 6, door 5042's round-5 B1;
        # ~~"that showing is the contact attempt"~~.)
        self.assertIn("no further attempt is recorded here", refused.json()["detail"])
        self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0)
        # M3
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (False, False))

    def _taken(self):
        return {r[0] for r in self.conn.execute(
            "SELECT card_id::text FROM spine.emergency_handoffs WHERE tenant_id = %s",
            (db_util.TENANT,)).fetchall()}

    def test_W_J6_7_the_TWENTY_FIRST_never_rendered_web_card_is_TAKEN_on_the_NEXT_beat(self):
        """W-J6-7 — pass 1c does not starve itself (door 4993's A1(b); pass
        1b's W3 for pass 1c).

        Failure mode: in a backlog larger than the batch (a deploy, a worker
        that was down), pass 1c's LIMIT fills with cards it already took,
        ON CONFLICT creates nothing, and the twenty-first person whose page
        never confirmed is never paged.

        Construction: one fresh isolated campus; twenty-one `engaged` cards,
        each with one `member_web` report (direct fixture, the SMS class's
        `_engaged_card`), each backdated three minutes in creation order;
        beat 1, then beat 2, no seam. The batch is twenty
        (`SETTINGS['batch_limit']`, a FIXTURE assertion).

        Legs: S1 beat 1 takes the oldest twenty; S2 beat 2 takes the
        twenty-first, each beat with no organ error.

        σ: drop pass 1c's `NOT EXISTS emergency_handoffs` clause → S2
        (twenty, never twenty-one).
        """
        from packages.spine.triage.handoff import SETTINGS
        self.assertEqual(SETTINGS["batch_limit"], 20, "FIXTURE: the batch moved")
        gh.handoff_isolated_store_fixture(self)
        cards = [orl.SmsDistressCardIsSeenByTheHumanOnCall._engaged_card(self, "member_web")
                 for _ in range(21)]
        for card in cards:
            self._age(card)
        first = gh.cutc_beat(self, None, "fictional-j6-w7")
        self.assertEqual(first["errors"], {}, first["errors"])
        self.assertEqual(self._taken(), set(cards[:20]))
        second = gh.cutc_beat(self, None, "fictional-j6-w7")
        self.assertEqual(second["errors"], {}, second["errors"])
        self.assertEqual(self._taken(), set(cards), "the twenty-first was never taken")

    def test_W_J6_8_an_attempt_AFTER_the_claim_restarts_the_owners_two_minutes(self):
        """W-J6-8 — the attempt resets the claimed owner's clock (door
        4993's A1(c)).

        Failure mode: the owner records an attempt a minute after claiming
        and the clock still fires two minutes after the claim, escalating an
        owner who is acting — the clock reads the claim alone.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; beat 1 takes it;
        `dean-rivera` claims it; a wait on the DATABASE clock until the
        claim is sixty seconds old (bound 90 s); one attempt; a wait until
        the claim is past two minutes (bound 90 s), the attempt still under
        two minutes old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σ: `HANDOFF_ATTEMPTS_PER_RUNG = 0` (no attempt counts) → the leg
        (`['handoff_unconfirmed'] != []`).
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("annex")
        self._age(card)
        gh.cutc_beat(self, None, "fictional-j6-w8")
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        claimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                   "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                   "AND literal = 'redirect.handoff_progress' "
                   "AND payload->>'operation' = 'owner_claimed'")
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.assertEqual(self._attempt(card).status_code, 200)
        self._until(claimed.format("2 minutes"), (db_util.TENANT, card), 90,
                      "the claim two minutes old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w8")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "an acting owner was escalated")

    def test_W_J6_9_a_card_with_NO_web_report_is_neither_TAKEN_nor_ATTEMPTED_at_any_age(self):
        """W-J6-9 — the `member_web` clauses carry weight (door 4993's
        A1(d)).

        Failure mode: an old `engaged` card that holds no web report — no
        report at all, or one from the operator console or the campus email
        intake — is paged as a web report whose page never confirmed, and
        takes a recorded attempt by a path ruling 246 never opened.

        Construction: one fresh isolated campus; three `engaged` cards by
        direct fixture (the SMS class's `_engaged_card`): report-less, one
        `operator_console` report, one `campus_email` report; each backdated
        three minutes; one beat; the console as `dean-rivera`.

        Legs: C1 the beat, with no organ error, takes none of them; C2 each
        attempt is refused 409 with no moment in it, nothing staged, and the
        holds read opens no act.

        σ: drop pass 1c's `member_web` EXISTS → C1; drop `web_unrendered`'s
        → C2 (200).

        (2026-11-04, bare-appeal-end, the hand's decision:
        the report-less card is refused now because no appeal stands behind
        it; the refusal's "holds no report" stays true of it, and no assertion
        here moved. `BareAppealCardEndsByANamedHumansOwnAttempt` witnesses the
        card with an appeal. σ: widening `bare_appeal` to "no report" alone →
        C2 (200).)
        """
        gh.handoff_isolated_store_fixture(self)
        engaged = orl.SmsDistressCardIsSeenByTheHumanOnCall._engaged_card
        cards = {"report-less": engaged(self), "operator_console": engaged(self, "operator_console"),
                 "campus_email": engaged(self, "campus_email")}
        for card in cards.values():
            self._age(card)
        # C1
        beat = gh.cutc_beat(self, None, "fictional-j6-w9")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._taken() & set(cards.values()), set(),
                         "a card with no web report was paged as never rendered")
        # C2
        gh.handoff_login(self)
        for name, card in cards.items():
            refused = self._attempt(card)
            self.assertEqual(refused.status_code, 409, name + ": " + refused.text)
            self.assertNotIn(" UTC", refused.json()["detail"], name)
            # (J6 round 3, door 5042's A4: the refusal is true of each card —
            # no report, or a report from another channel.)
            self.assertIn("holds no report" if name == "report-less" else "another channel",
                          refused.json()["detail"], name)
            # (J6 round 4, door 5042's round-3 A4: no sentence over 20 words.)
            self.assertLessEqual(self._longest_sentence(refused.json()["detail"]), 20, name)
            # (J6 round 5, door 5042's round-4 A1: no sentence false alone —
            # no "only" before the second kind — and the panel's words, not
            # the machine's.)
            self.assertNotIn("only for", refused.json()["detail"], name)
            self.assertNotIn("member surface", refused.json()["detail"], name)
            self.assertEqual(self._staged(card, "redirect.contact_attempted"), 0, name)
            self.assertIs(self._holds(card).get("attempt_open"), False, name)
            self.assertIs(self._holds(card).get("unrendered_web"), False, name)

    def test_W_J6_10_CEILING_an_attempt_before_ANY_beat_is_taken_by_pass_1_as_a_manual_obligation(self):
        """W-J6-10 — a named ceiling, held (door 4992's A7; EM-1's comment
        at pass 1 says the same of texted cards, "held by no witness").

        Failure mode: an old web card whose page never confirmed is attempted
        by a named human before any beat has found it; the beat then loses
        it (no pass takes a `contact_attempted` card with no web render) —
        or takes it as if the surface had rendered, with a predecessor and
        the automatic ladder.

        THE CEILING, stated: pass 1 takes it as `manual_required /
        no_compatible_predecessor / discovery_only`. The human's attempt is
        not a web render, so the guard derives no predecessor; the card has
        lost the automatic ladder for good. The product is not changed here.

        Construction: one fresh isolated campus; one web danger report,
        never rendered, its card backdated three minutes; `dean-rivera`
        records an attempt before any beat; one beat, no seam.

        Leg: the beat, with no organ error, discovers the card once, manual,
        `no_compatible_predecessor`, `discovery_only`, no predecessor.

        σ: delete pass 1's loop (`_UNDISCOVERED`) → no episode.
        """
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("forge")
        self._age(card)
        gh.handoff_login(self)
        self.assertEqual(self._attempt(card).status_code, 200)
        self.assertEqual(self._overlay_of(card), "contact_attempted")
        beat = gh.cutc_beat(self, None, "fictional-j6-w10")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(
            (found.get("phase"), found.get("manual_reason"), found.get("origin_basis"),
             found.get("predecessor")),
            ("manual_required", "no_compatible_predecessor", "discovery_only", None))
        self.assertEqual(gh.cutc_operations(self, card), ["discovered"])

    def _claimed_episode(self, place, beat_name):
        """An old never-rendered web card, taken by one beat and claimed by
        `dean-rivera`: (report id, card id, the claim's staged moment SQL)."""
        report, card = self._web(place)
        self._age(card)
        beat = gh.cutc_beat(self, None, beat_name)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        found = gh.cutc_episode(self, card) or {}
        self.assertEqual(found.get("phase"), "manual_required")
        gh.handoff_login(self)
        self._claim(found["episode_id"])
        claimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                   "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                   "AND literal = 'redirect.handoff_progress' "
                   "AND payload->>'operation' = 'owner_claimed'")
        return report, card, claimed

    def test_W_J6_11_two_attempts_and_NO_render_never_read_as_the_page_confirming(self):
        """W-J6-11 — `rendered_after_attempt` is held false where no render
        followed (door 5041's A1, its probe PA, σA).

        Failure mode: the holds read takes any `redirect.*` seal after a
        recorded attempt — the human's own second attempt included — for the
        member surface's render, and the row tells the operator "The page
        showed a better door after the attempt was recorded." about a page
        that never confirmed: false reassurance.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat; `dean-rivera` records two attempts; the
        holds read.

        Leg: `(attempt_open, rendered_after_attempt)` reads `(True, False)`.

        σA: the read counts any `redirect.%` staged after the attempt →
        `(True, True) != (True, False)`.
        """
        gh.handoff_isolated_store_fixture(self)
        _, card = self._web("quad")
        self._age(card)
        beat = gh.cutc_beat(self, None, "fictional-j6-w11")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        gh.handoff_login(self)
        for reason in (_R1, _R2):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        holds = self._holds(card)
        self.assertEqual((holds.get("attempt_open"), holds.get("rendered_after_attempt")),
                         (True, False), "two attempts and no render read as the page confirming")

    def test_W_J6_12_neither_a_RENDER_nor_another_clocks_TASK_mutes_the_claimed_owners_clock(self):
        """W-J6-12 — only an attempt a seated operator recorded restarts the two
        minutes, and only a `handoff_unconfirmed` task stands (door 5041's
        A1, its probes PC and PF, σC and σF).

        Failure mode: the claimed owner does nothing, and the clock that
        should notice is delayed by a late render (a staged event that is no
        human's act), or silenced by an open task of another clock on the
        same card — the person waits with no one told.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; a
        `card_waiting_owner_assigned` task inserted on the card after the
        claim (DIRECT FIXTURE: whether a product producer opens one on a
        claimed emergency card is not established); at the claim's sixty
        seconds (database clock, bound 90 s) the surface's late render; at
        the claim's two minutes (bound 90 s), the render still under two
        minutes old (FIXTURE), one beat. No human attempt is recorded.

        Leg: the beat, with no organ error, opens the claimed owner's
        `handoff_unconfirmed` task beside the other clock's.

        σC: the clock's attempt read keeps any staged event after the claim
        → the render restarts it, no task. σF: the re-open check counts a
        task of any kind → the other clock's task mutes it, no task.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        report, card, claimed = self._claimed_episode("terrace", "fictional-j6-w12")
        self.conn.execute("INSERT INTO spine.escalation_tasks (tenant_id, card_id, kind) "
                          "VALUES (%s, %s, 'card_waiting_owner_assigned')", (db_util.TENANT, card))
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        self._until(claimed.format("2 minutes"), (db_util.TENANT, card), 90,
                      "the claim two minutes old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.deflection_sealed'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the render is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w12")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), ["card_waiting_owner_assigned", "handoff_unconfirmed"],
                         "the claimed owner's clock was muted by something no human recorded")

    def test_W_J6_13_an_owner_acting_on_the_SECOND_attempt_is_not_escalated(self):
        """W-J6-13 — the three-attempt count held in the middle (door 5041's
        A1, its probe PH, σH).

        Failure mode: the rung counts only the first attempt, so an owner
        who records a second attempt within their two minutes is escalated
        two minutes after the first, while acting.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; attempt 1 at
        once; attempt 2 at the claim's sixty seconds (database clock, bound
        90 s); a wait until attempt 1 is past two minutes (bound 90 s),
        attempt 2 still under two minutes old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σH: `HANDOFF_ATTEMPTS_PER_RUNG = 1` → `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        _, card, claimed = self._claimed_episode("orchard", "fictional-j6-w13")
        self.assertEqual(self._attempt(card, _R1).status_code, 200)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        attempts = ("SELECT clock_timestamp() {} min(created_at) + interval '2 minutes', "
                    "clock_timestamp() < max(created_at) + interval '2 minutes' "
                    "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.contact_attempted'")
        self._until(attempts.format(">"), (db_util.TENANT, card), 90,
                      "the first attempt two minutes old")
        self.assertTrue(self.conn.execute(attempts.format(">"), (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the second attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w13")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "an owner acting on attempt 2 was escalated")

    def test_W_J6_14_a_claimed_owner_SILENT_on_a_still_ENGAGED_card_is_escalated(self):
        """W-J6-14 — the case at the centre of rulings 246 and 189 (door
        5041's round-3 A1, its probe PK, σK).

        Failure mode: a named human claims the never-rendered card and then
        does nothing — no attempt, no render, no confirmation — and the
        clock that should notice keys on `contact_attempted`, so the card
        that is still `engaged` waits with no one told.

        Construction: one fresh isolated campus; one old never-rendered web
        card, taken by one beat and claimed by `dean-rivera`; nothing else
        happens; a wait on the DATABASE clock until the claim is two minutes
        and five seconds old (bound 160 s); one beat.

        Leg: the card is still `engaged` (FIXTURE), and the beat, with no
        organ error, opens one `handoff_unconfirmed` task.

        σK: the clock's overlay clause reads `contact_attempted` alone →
        `[] != ['handoff_unconfirmed']`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        report, card, claimed = self._claimed_episode("cloister", "fictional-j6-w14")
        self._until(claimed.format("125 seconds"), (db_util.TENANT, card), 160,
                      "the claim two minutes and five seconds old")
        self.assertEqual(self._overlay_of(card), "engaged", "FIXTURE: something moved the card")
        beat = gh.cutc_beat(self, None, "fictional-j6-w14")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a silent owner on a still-engaged card was not escalated")
        # (J6 round 6, door 5041's round-5 A1, its probe PV, σV: a render is
        # no human's act, so it does not re-arm a clock a named human
        # answered.) The task is answered; the page renders late; one beat.
        task = self.conn.execute(
            "SELECT task_id::text FROM spine.escalation_tasks WHERE tenant_id = %s "
            "AND card_id = %s AND resolved_at IS NULL", (db_util.TENANT, card)).fetchone()[0]
        answered = self.client.post(f"/api/console/stale/{task}/resolve", json={
            "reason": "Fictional: the desk is still trying the campus line."})
        self.assertEqual(answered.status_code, 200, answered.text)
        late = self._render(report)
        self.assertEqual(late.status_code, 200, late.text)
        after = gh.cutc_beat(self, None, "fictional-j6-w14")
        self.assertEqual(after["errors"], {}, after["errors"])
        self.assertEqual(self._clock_tasks(card), ["handoff_unconfirmed"],
                         "a late render re-armed a clock a named human answered")

    def test_W_J6_15_a_SECOND_seats_attempt_resets_the_claimed_owners_clock(self):
        """W-J6-15 — ruling 189 (`exchange/RULINGS_2026-09-30.md:428`) as the hand reads it, held (door 5041's
        round-3 A1, its probe PS, σS; `exchange/CHECKER_CHANGES.md`'s round-3
        addendum cites the reading as the hand's: "any named human's attempt
        resets the clock and counts").

        Failure mode: only the claimed owner's own attempts count, so a
        second named human reaching for the person does not restart the two
        minutes, and the clock escalates while people are acting.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`, who records an attempt at once;
        at the claim's sixty seconds (database clock, bound 90 s) the second
        seat signs in and records an attempt; a wait until the first attempt
        is past two minutes (bound 90 s), the second still under two minutes
        old (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task, and the two
        attempts are sealed in two names.

        σS: the attempt read keeps the claimed owner's attempts alone →
        `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("refectory", "fictional-j6-w15")
        self.assertEqual(self._attempt(card, _R1).status_code, 200)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        self.assertEqual(self._attempt(card, _R2).status_code, 200)
        attempts = ("SELECT clock_timestamp() > min(created_at) + interval '2 minutes', "
                    "clock_timestamp() < max(created_at) + interval '2 minutes' "
                    "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                    "AND literal = 'redirect.contact_attempted'")
        self._until(attempts, (db_util.TENANT, card), 90, "the first attempt two minutes old")
        self.assertTrue(self.conn.execute(attempts, (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the second attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w15")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "a second seat's attempt did not reset the clock")
        self.assertEqual([r[0] for r in self.conn.execute(
            "SELECT payload->>'by' FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted' ORDER BY staging_seq",
            (db_util.TENANT, card)).fetchall()], ["dean-rivera", "fictional-second-seat"])

    def test_W_J6_16_a_RE_CLAIM_restarts_the_rung(self):
        """W-J6-16 — "a re-claim restarts the rung", held (door 5041's
        round-4 A1, its probe PM, σM).

        Failure mode: the first owner goes inactive and a second named human
        re-claims the episode, and the clock still runs from the first claim
        — the new owner is escalated on the previous owner's minutes.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`; at the claim's sixty seconds
        (database clock, bound 90 s) `dean-rivera` is deactivated (DIRECT
        FIXTURE) and the second seat signs in and re-claims; a wait until
        the first claim is two minutes and five seconds old (bound 90 s),
        the second still under two minutes (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σM: the clock reads the first claim, not the newest
        (`max(s.created_at)` → `min(…)`) → `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("chapterhouse", "fictional-j6-w16")
        episode = gh.cutc_episode(self, card)["episode_id"]
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s "
                          "AND handle = 'dean-rivera'", (db_util.TENANT,))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        reclaim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional second seat takes the web report over."})
        self.assertEqual(reclaim.status_code, 200, reclaim.text)
        self.assertEqual(reclaim.json()["owner_handle"], "fictional-second-seat")
        claims = ("SELECT clock_timestamp() > min(created_at) + interval '125 seconds', "
                  "clock_timestamp() < max(created_at) + interval '2 minutes' "
                  "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                  "AND literal = 'redirect.handoff_progress' "
                  "AND payload->>'operation' = 'owner_claimed'")
        self._until(claims, (db_util.TENANT, card), 90,
                      "the first claim two minutes and five seconds old")
        self.assertTrue(self.conn.execute(claims, (db_util.TENANT, card)).fetchone()[1],
                        "FIXTURE: the re-claim is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w16")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [], "a new owner was escalated on the old owner's clock")

    def test_W_J6_17_a_previous_owners_attempts_do_not_spend_the_new_owners_rung(self):
        """W-J6-17 — after a re-claim the rung counts the new claim's attempts
        only (door 5041's round-5 A1, its probe PR2, σR2).

        Failure mode: the first owner records three attempts and goes
        inactive; a second named human re-claims and acts; the clock still
        counts the old owner's three, so the new owner's attempt does not
        reset it and they are escalated while acting.

        Construction: one fresh isolated campus with a second fictional
        operator, `fictional-second-seat` (a copy of the fixture's operator
        row, DIRECT FIXTURE); one old never-rendered web card, taken by one
        beat and claimed by `dean-rivera`, who records three attempts at
        once; at the claim's sixty seconds (database clock, bound 90 s)
        `dean-rivera` is deactivated (DIRECT FIXTURE) and the second seat
        signs in and re-claims; at the re-claim's sixty seconds (bound 90 s)
        the seat records one attempt; a wait until the re-claim is two
        minutes and five seconds old (bound 90 s), the seat's attempt still
        under two minutes (FIXTURE); one beat.

        Leg: the beat, with no organ error, opens no clock task.

        σR2: the attempt read drops `AND s.created_at >= k.at` →
        `['handoff_unconfirmed'] != []`.
        """
        if self._ran_together():
            return
        gh.handoff_isolated_store_fixture(self)
        self.conn.execute(
            "INSERT INTO spine.operators(tenant_id,handle,display_name,password_hash,active) "
            "SELECT %s,'fictional-second-seat','Fictional Second Seat',password_hash,true "
            "FROM spine.operators WHERE tenant_id=%s AND handle='dean-rivera'",
            (db_util.TENANT, db_util.TENANT))
        _, card, claimed = self._claimed_episode("scriptorium", "fictional-j6-w17")
        episode = gh.cutc_episode(self, card)["episode_id"]
        for reason in (_R1, _R2, _R3):
            self.assertEqual(self._attempt(card, reason).status_code, 200, reason)
        self._until(claimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the claim sixty seconds old")
        self.conn.execute("UPDATE spine.operators SET active = false WHERE tenant_id = %s "
                          "AND handle = 'dean-rivera'", (db_util.TENANT,))
        second = self.client.post("/api/console/session/login", json={
            "handle": "fictional-second-seat", "password": "meridian-sandbox"})
        self.assertEqual(second.status_code, 200, second.text)
        reclaim = self.client.post(f"/api/console/emergency-handoffs/{episode}/claim", json={
            "request_id": str(uuid.uuid4()),
            "reason": "Fictional second seat takes the web report over."})
        self.assertEqual(reclaim.status_code, 200, reclaim.text)
        reclaimed = ("SELECT clock_timestamp() > max(created_at) + interval '{}' "
                     "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
                     "AND literal = 'redirect.handoff_progress' "
                     "AND payload->>'operation' = 'owner_claimed'")
        self._until(reclaimed.format("60 seconds"), (db_util.TENANT, card), 90,
                      "the re-claim sixty seconds old")
        self.assertEqual(self._attempt(card, _R4).status_code, 200)
        self._until(reclaimed.format("125 seconds"), (db_util.TENANT, card), 90,
                      "the re-claim two minutes and five seconds old")
        self.assertTrue(self.conn.execute(
            "SELECT clock_timestamp() < max(created_at) + interval '2 minutes' "
            "FROM spine.event_staging WHERE tenant_id = %s AND card_id = %s "
            "AND literal = 'redirect.contact_attempted'",
            (db_util.TENANT, card)).fetchone()[0], "FIXTURE: the seat's attempt is already two minutes old")
        beat = gh.cutc_beat(self, None, "fictional-j6-w17")
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual(self._clock_tasks(card), [],
                         "the old owner's attempts spent the new owner's rung")



if __name__ == "__main__":
    unittest.main()
