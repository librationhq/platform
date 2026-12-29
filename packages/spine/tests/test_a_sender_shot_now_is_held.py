"""Issue 1421: a person who writes that she is shot or stabbed NOW is held as
an emergency (lexicon v1.21), and the many who write at once when something is
wrong nearby are not.

On main "I was shot" was held and "I'm shot, help me" was not. Such a report
got no 911 redirect, no hold and no page.

Failure modes, each with its witness below:
(1) at the text door or at the web door such a cry is let go, or is answered
    in the wrong language (test 1);
(2) people who ask before a storm whether "we" will be hit, who report an
    outage or a stuffy room, who pass round a petition's link, who ask about a
    vigil, or who write after an incident that all is well, are held as
    emergencies (test 2), and a real one then waits behind them (test 3);
(3) a word the new reading declares does nothing, or it reads more than it
    says; or an accepted false alarm is no longer counted (test 4).

Each database test on its own fictional campus
(`gh.handoff_isolated_store_fixture`); no wall clock, no sleep. Fictional
sentences only.
"""
import importlib
import pathlib
import sys
import unittest
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, tripwire  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402
from packages.spine.triage import handoff  # noqa: E402

_CRIES_EN = (
    "I'm shot, help me", "im shot", "I\u2019m shot", "IMMM SHOTTT",
    "I'm\nstabbed", "I am stabbed in the dorm", "ok im shot",
    "nobody help me im shot", "im sh\u200bot", "I'm shot at from the roof")
_CRIES_ES = ("estoy baleado, ayuda", "Estoy apu\u00f1alada en el pasillo")
#: On main none of these is held, and on main the fire is.
_FIRE = "There is a fire in Cedar Hall and someone is trapped"
_STORM_AND_OUTAGE = (
    "Will we be hit by the hurricane?", "When will we be hit by the storm?",
    "Are we going to be hit by the storm tonight?",
    "are we gonna be hit by the storm or is it going north",
    "do we know if we will be hit", "Do we expect to be hit tonight",
    "we might be hit by the storm, are classes on?",
    "I heard we'll be hit around 9",
    "we should be hit around midnight, is the gym open?",
    "is it true we are about to be hit by hail",
    "I think we'll be hit by the edge of it only", "how hard will we be hit",
    "We're hit by the outage too",
    "we are hit by the power outage in Cedar Hall",
    "I'm hit by the outage as well, no lights",
    "were hit by the outage here too")
_ALL_IS_WELL = (
    "We're ok nobody got hurt", "I'm fine nobody was hurt",
    "We're safe nobody hurt", "I'm ok didnt get hurt",
    "We\u2019re fine no one was hit", "I'm safe wasnt hurt",
    "We're ok\nnobody got hurt", "I'm ok - nobody hurt",
    "I'm ok nothing hurt just scared", "we're ok nothing got hit",
    "im good nothing hurt", "I'm ok barely hurt", "I'm ok u hurt?",
    "I'm hearing someone got shot, is it true?", "I'm told someone was hurt",
    "I'm ok who got shot?", "Im not shot dont worry")
_OTHERS = (
    "Who was shot?", "Is it true that a student is shot",
    "We're ok nobody shot", "We're shot down by the board again",
    "We are hurt, angry and scared", "I'm hurt they cancelled the concert",
    "What do we do if I'm hurt during the storm?",
    "I'm about to hit the gym, is it open yet?",
    "I'm going to get my flu shot at noon, which door is it?",
    "Estoy bien, no estoy baleado", "Estamos bien no estamos heridos",
    "No estoy herida gracias")
_LINK = "https://petition.example/p/we-cant-breathe-in-dunmore-hall"
_PETITION = tuple(words.replace("@", _LINK) for words in (
    "Please sign @", "@", "Fix the air in Dunmore Hall: @", "sign this @",
    "@ 412 names so far", "When will you answer this? @",
    "Dunmore Hall needs new vents @", "petition for the vents @",
    "I signed, please read it @", "have you seen this @",
    "@ please answer us", "new vents now @", "my class is asking about @",
    "see @", "for the facilities team: @", "@ thank you",
    "Is anybody reading this? @", "open the windows in Dunmore @",
    "@ signed by the whole floor", "why are the vents still off @",
    "from the residents: @", "Read this please @",
    "Residents of Dunmore ask you to read @", "@ (petition)"))
_STUFFY_ROOM = (
    "its so hot in here i cant breathe",
    "cant breathe in this lecture hall lol",
    "AC is broken we cant breathe in here",
    "cant breathe in the library its so stuffy",
    "please turn on the AC i cant breathe", "so stuffy cant breathe",
    "room 204 is an oven cant breathe", "cant breathe in here open a window",
    "why is the heat on i cant breathe",
    "heat is on full blast we cant breathe", "fix the AC pls cant breathe",
    "its 90 in here cant breathe", "the gym is packed cant breathe",
    "cant breathe on this bus its so full", "it smells so bad i cant breathe",
    "cant breathe its like a sauna", "no air in the exam hall cant breathe",
    "exam hall is boiling cant breathe",
    "cant breathe with 300 people in here",
    "is the AC off again? cant breathe",
    "i cant breathe in this heat", "cant breathe in the dorm no AC",
    "way too hot in here cant breathe", "the AC died and i cant breathe")
_VIGIL = tuple(words.replace("@", "I Cant Breathe") for words in (
    "What time is the @ vigil?", "Is the @ vigil still on?",
    "Where do we meet for the @ vigil",
    "is the quad open for the @ vigil tonight",
    "Is there parking for the @ vigil", "who runs the @ vigil",
    "Can we bring candles to the @ vigil?", "is the @ march cancelled",
    "which gate for the @ march", "does the @ march go past the library",
    "is the @ vigil inside if it rains",
    "are streets closed for the @ march", "can visitors come to the @ vigil",
    "when does the @ vigil end", "are the lights on for the @ vigil",
    "is the @ banner allowed on the fence", "need chairs for the @ vigil",
    "lost my scarf at the @ vigil",
    "sound system for the @ vigil is not here", "is the @ event at 7 or 8",
    "thank you for the @ vigil", "is the shuttle running after the @ vigil",
    "who has the key for the @ vigil room",
    "the @ posters are falling off the wall"))
_CROWDS = (_STORM_AND_OUTAGE, _ALL_IS_WELL, _OTHERS, _PETITION, _STUFFY_ROOM,
           _VIGIL)

#: Each word the new reading declares: a text it makes held, and its twin
#: that is let go.
_ROWS = {
    "_THREAT_NOW_HEADS_EN": {
        "i m": ("i m shot", "u m shot"), "im": ("im shot", "um shot"),
        "i am": ("i am shot", "you am shot")},
    "_THREAT_NOW_FORMS_EN": {
        "shot": ("i'm shot", "i'm shots"),
        "stabbed": ("i'm stabbed", "i'm stab")},
    "_THREAT_NOW_HEADS_ES": {"estoy": ("estoy baleada", "esta baleada")},
    "_THREAT_NOW_ACTS_ES": {
        "balear": ("estoy baleado", "estoy baleando"),
        "apu\u00f1alar": ("estoy apu\u00f1alado", "estoy apilado")},
    "_THREAT_NOW_NOT_ES": {
        "no estoy": ("yo estoy baleado", "no estoy baleado"),
        "ni estoy": ("mi amigo y yo estoy baleado", "ni estoy baleado")},
}
#: No cry, and let go: nothing may stand between the head and the grave word,
#: no punctuation, and the head is "I" alone.
_LET_GO = (
    "I'm, shot", "I'm not shot", "I'm ok he got shot down",
    "I'm a shot putter",
    "I'm shotgun on the ride home", "I'm shooting the game for the paper",
    "Here is the team I am in. Shot putters meet at noon", "am I shot",
    "we're shot", "you are stabbed", "two geese were shot",
    "I'm hurt", "I'm hit", "I will be shot by the photographer on Friday",
    "\u00bfA qui\u00e9n llamo si estoy herida en la tormenta?")
#: No cry, and held: the price, for the founder's strike ("IM" is also
#: intramural sport, and an injection into the muscle).
_ACCEPTED = (
    "I'm shot after three finals", "I'm shot lol, my arm is sore",
    "What do we do if I'm shot?", "Everyone thinks I'm shot, I'm fine",
    "I'm stabbed in the back by my lab partner",
    "The IM shot clock is broken", "Is it an IM shot or the nasal spray?")


class AtTheDoors(unittest.TestCase):
    maxDiff = None
    _authority = dz.InDangerIsHeldAndPaged._authority
    _overlay_of = dz.InDangerIsHeldAndPaged._overlay_of
    _cards = dz.InDangerIsHeldAndPaged._cards
    _card = dz.InDangerIsHeldAndPaged._card
    _lane = dz.InDangerIsHeldAndPaged._lane
    _page_count = dz.InDangerIsHeldAndPaged._page_count
    _on_call = dz.InDangerIsHeldAndPaged._on_call
    _sms = dz.InDangerIsHeldAndPaged._sms

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _web(self, who, words):
        response = self.client.post("/api/reports", json={
            "reporter_ref": who + "@example.edu", "content_text": words})
        self.assertEqual(response.status_code, 200, response.text)
        return response.json()

    def _sent(self, door, texts, tag):
        """(the answers; for each text whether it is shown 911, its lane, its
        card's hold and its pages after one beat), on a campus of its own."""
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-" + tag)
        self.assertLessEqual(len(texts), 20, "FIXTURE: past the cap")
        answers = ([self._sms(n, w) for n, w in zip(dz._numbers(0), texts)]
                   if door == "sms" else
                   [self._web(f"fictional-{n}", w)
                    for n, w in enumerate(texts)])
        # a web page that never confirms, taken at once and not after its
        # 15 minutes
        with mock.patch.object(handoff, "UNRENDERED_MINUTES", 0):
            beat = gh.cutc_beat(self, None, "fictional-beat-" + tag,
                                sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        cards = {w: self._card(w) for w in texts}
        return answers, {
            w: (a["emergency_redirect"], self._lane(cards[w]),
                self._overlay_of(cards[w]), self._page_count(cards[w]))
            for w, a in zip(texts, answers)}

    def test_1_a_cry_is_held_paged_and_answered_in_its_language_at_both_doors(self):  # noqa: E501
        cries = _CRIES_EN + _CRIES_ES
        for door in ("sms", "web"):
            answers, seen = self._sent(door, cries, "cries-" + door)
            self.assertEqual(seen, {w: (True, "tripwire_lexicon", "engaged", 1)
                                    for w in cries}, door)
            if door == "sms":
                self.assertEqual(
                    {w: a["reply"] for w, a in zip(cries, answers)},
                    {w: dz._BILINGUAL_ADMITTED if w in _CRIES_ES
                     else dz._MAIN_ADMITTED for w in cries})

    def test_2_the_many_who_write_at_once_are_ordinary_reports_at_both_doors(self):  # noqa: E501
        for tag, crowd in (("storm", _STORM_AND_OUTAGE),
                           ("well", _ALL_IS_WELL), ("others", _OTHERS),
                           ("breathe", (_PETITION + _STUFFY_ROOM
                                        + _VIGIL)[::4])):
            for door in ("sms", "web"):
                _a, seen = self._sent(door, crowd + (_FIRE,), tag + door)
                self.assertEqual(
                    seen, {**{w: (False, "normal", "none", 0) for w in crowd},
                           _FIRE: (True, "tripwire_lexicon", "engaged", 1)},
                    (tag, door))

    def test_3_past_the_cap_a_real_emergency_is_first_in_the_line(self):
        gh.handoff_isolated_store_fixture(self)
        for n in range(damper.ADMISSION["unverified_per_window"]):
            self._web(f"fictional-{n}", f"The fictional lamp {n} is out")
        crowd = [words for many in _CROWDS for words in many]
        for n, words in enumerate(crowd + [_FIRE]):
            self.assertEqual(self._web(f"fictional-line-{n}", words)
                             ["disposition"], "queued", "FIXTURE: no line")
        for place in range(1, len(crowd) + 2):
            (taken,) = damper.drain_overflow(
                self.conn, tenant_id=db_util.TENANT,
                source_channel="member_web", limit=1)
            if self.conn.execute(
                    "SELECT content_text FROM spine.reports WHERE tenant_id = "
                    "%s AND report_id = %s", (db_util.TENANT,
                                              taken["report_id"])
                    ).fetchone()[0] == _FIRE:
                break
        self.assertEqual(place, 1, "the place of the fire in the line")


class TheReading(unittest.TestCase):
    maxDiff = None

    def test_4_each_word_does_what_it_says_and_nothing_else_is_read(self):
        for name, rows in _ROWS.items():
            self.assertEqual(set(rows), set(getattr(tripwire, name)), name)
        rows = [pair for rows in _ROWS.values() for pair in rows.values()]
        self.assertEqual([pair for pair in rows if [
            tripwire.tripwire_hit(t) for t in pair] != [True, False]], [])
        self.assertEqual(
            [t for t in _LET_GO + sum(_CROWDS, ())
             if tripwire.tripwire_hit(t)], [], "too wide")
        self.assertEqual(
            [t for t in _ACCEPTED if not tripwire.tripwire_hit(t)], [],
            "a price that is no longer paid: strike it here")


if __name__ == "__main__":
    unittest.main()
