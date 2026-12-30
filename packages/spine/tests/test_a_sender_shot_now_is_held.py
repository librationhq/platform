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
    says; or an accepted false alarm is no longer counted (test 4);
(4) the same cry is let go when a soft hyphen (U+00AD, which nobody sees)
    stands for a space or inside a word (test 6), or its reply loses the
    Spanish (test 7); a harmless text before a cry hides it (test 8); a true
    "no" with a soft hyphen in it is overlooked (test 9), or a word that only
    begins like "no" hides the cry (test 10); each of these at the doors
    (test 5); a list the rule reads is forgotten where soft hyphens are read
    (test 11); or what was held before is let go (test 12).

Each database test on its own fictional campus
(`gh.handoff_isolated_store_fixture`); no wall clock, no sleep. Fictional
sentences only.
"""
import importlib
import itertools
import pathlib
import random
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

#: The new cries, each word of the new lists in at least one.
_NOW_EN = ("i'm shot", "im shot", "i am shot", "i'm stabbed", "im stabbed",
           "i am stabbed")
_NOW_ES = ("estoy baleado", "estoy baleada", "estoy apu\u00f1alado",
           "estoy apu\u00f1alada")
#: For each older list of the rule, a held line that hangs on one of its words;
#: for a list that lets go, such a line and its twin that is let go.
_OLDER_LISTS = {
    "_THREAT_ACTS_ES": ("me golpearon",),
    "_THREAT_IRREGULAR_ES": ("me hirieron",),
    "_THREAT_ENDINGS_AR": ("me mataron",),
    "_THREAT_ENDINGS_AR_E": ("me ataque",),
    "_THREAT_ENDINGS_IR": ("me agredieron",),
    "_THREAT_PHRASES_ES": ("me quitaron la vida",),
    "_THREAT_ACTS_EN": ("he strangled me",),
    "_THREAT_PHRASES_EN": ("he grabbed me by the throat",),
    "_THREAT_RUNS_EN": ("he beat the crap out of me",),
    "_THREAT_WINDOW": ("he hit a a me",),
    "_THREAT_PHRASE_REACH": ("he grabbed me by the neck",),
    "_THREAT_SENDER_EN": ("they stabbed us",),
    "_THREAT_FORWARDED_EN": ("kill you",),
    "_THREAT_SENDER_ES": ("nos mataron",),
    "_THREAT_FORWARDED_ES": ("te mataron",),
    "_THREAT_ENCLITICS_ES": ("matarnos",),
    "_THREAT_ATTACHING_ENDINGS_ES": ("golpeandome",),
    "_THREAT_PASSIVE_SUBJECTS_EN": ("weve been attacked",),
    "_THREAT_PASSIVE_BE_EN": ("i was attacked",),
    "_THREAT_BARE_PARTICIPLES_EN": ("i was hit",),
    "_THREAT_PASSIVE_HEADS_ES": ("hemos sido atacados",),
    "_THREAT_PARTICIPLE_ENDINGS_ES": ("fui golpeada",),
    "_THREAT_BARRIER_PUNCT": ("he hit me", "he hit, me"),
    "_THREAT_BARRIER_WORDS_ES": ("me mataron", "me que mataron"),
    "_THREAT_BARRIER_WORDS_EN": ("he hit me", "he hit so me"),
    "_THREAT_E1_FORMS_EN": ("it is hurting me", "it is killing me"),
    "_THREAT_E1_BE_EN": ("stop killing me", "it is killing me"),
    "_THREAT_E1_PERSONS_EN": ("my dad is killing me",),
}
#: U+00AD, written "|" in the sentences below.
_SHY = "\u00ad"


def _soft(words):
    return words.replace("|", _SHY)


#: One line for each way such a cry was lost: (the text, Spanish or not).
_SOFT_CRIES = {_soft(words): spanish for words, spanish in (
    ("estoy|baleada", True), ("ayuda estoy|baleado", True),
    ("estoy|apu\u00f1alado", True),
    # the English words around it do not cost the reply its Spanish
    ("my dorm estoy|baleada", True), ("we estoy|apu\u00f1alada", True),
    ("I'm|shot|please", False), ("help|I'm|stabbed", False),
    ("I|am|shot|please", False),
    # a harmless piece first
    ("i a|shot. i'm|shot", False), ("i to|stabbed, i am|stabbed", False),
    ("no estoy|baleado. me caigo, yo estoy|baleado", True),
    # a word that only begins like "no"
    ("nowww estoy baleado", True), ("help nowww estoy apu\u00f1alada", True),
    ("nooo estoy baleado", True))}
#: Each with its ordinary lane (the first is read as a text in Spanish).
_SOFT_DENIALS = {_soft(words): lane for words, lane in (
    ("n|i|estoy|baleado, me siento bien", "lep_low_confidence"),
    ("no|estoy|baleado", "normal"), ("n|i estoy baleado", "normal"),
    ("Estoy|bien,|no|estoy|baleado", "normal"))}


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

    def test_5_with_soft_hyphens_or_a_stretched_now_it_is_the_same_at_both_doors(self):  # noqa: E501
        texts = tuple(_SOFT_CRIES) + tuple(_SOFT_DENIALS)
        for door in ("sms", "web"):
            answers, seen = self._sent(door, texts, "soft-" + door)
            self.assertEqual(
                seen, {**{w: (True, "tripwire_lexicon", "engaged", 1)
                          for w in _SOFT_CRIES},
                       **{w: (False, lane, "none", 0)
                          for w, lane in _SOFT_DENIALS.items()}}, door)
            if door == "sms":
                self.assertEqual(
                    {w: a["reply"] for w, a in zip(texts, answers)
                     if w in _SOFT_CRIES},
                    {w: dz._BILINGUAL_ADMITTED if spanish
                     else dz._MAIN_ADMITTED
                     for w, spanish in _SOFT_CRIES.items()})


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

    @staticmethod
    def _judged(words):
        return (tripwire.tripwire_hit(words),
                tripwire.spanish_entry_hit(words))

    def test_6_a_soft_hyphen_anywhere_in_a_cry_changes_neither_answer(self):
        wrong = []
        for cry, spanish in [(w, False) for w in _NOW_EN] + [
                (w, True) for w in _NOW_ES]:
            spaces = [i for i, c in enumerate(cry) if c == " "]
            shapes = {_SHY.join(cry), cry.replace(" ", " " + _SHY)}
            for count in range(1, len(spaces) + 1):
                for some in itertools.combinations(spaces, count):
                    shapes.add("".join(_SHY if i in some else c
                                       for i, c in enumerate(cry)))
            shapes |= {shape[:i] + _SHY + shape[i:] for shape in set(shapes)
                       for i in range(1, len(shape))}
            for shape in shapes:
                for text in (shape, "help" + _SHY + shape,
                             shape + _SHY + "please", "the lamp, " + shape,
                             _SHY + shape + _SHY + _SHY + "in the hall"):
                    if self._judged(text) != (True, spanish):
                        wrong.append(text.replace(_SHY, "|"))
        self.assertEqual(wrong[:20], [], f"{len(wrong)} in all")
        # stretched letters, a glued pronoun, another unseen character
        self.assertEqual(
            {w: tripwire.threat_reasons(_soft(w)) for w in (
                "i|m|m|m|sho|o|o|t", "im|s\u200bho|t", "im s|t|a|b|b|b|ed|d|d",
                "estoy|z|zz baleado", "estoy baleadome duele",
                "estoy|baleado|me duele")},
            {"i|m|m|m|sho|o|o|t": (("passive", "shoot", "en"),),
             "im|s\u200bho|t": (("passive", "shoot", "en"),),
             "im s|t|a|b|b|b|ed|d|d": (("passive", "stab", "en"),),
             **{w: (("passive", "balear", "es"),) for w in (
                 "estoy|z|zz baleado", "estoy baleadome duele",
                 "estoy|baleado|me duele")}})
        # an underscore is a blank here too
        self.assertEqual(
            {w: self._judged(_soft(w)) for w in (
                "im_shot", "i'm_shot", "help_im shot", "im|_|shot",
                "estoy_baleado", "ayuda_estoy_|baleada")},
            {"im_shot": (True, False), "i'm_shot": (True, False),
             "help_im shot": (True, False), "im|_|shot": (True, False),
             "estoy_baleado": (True, True),
             "ayuda_estoy_|baleada": (True, True)})

    def test_7_english_words_around_it_do_not_cost_a_cry_its_spanish(self):
        self.assertEqual(
            {w: self._judged(_soft(w)) for w in (
                "my dorm estoy|baleada", "i estoy|baleada",
                "we estoy|apu\u00f1alada", "my room estoy|baleado please",
                "help me estoy|apu\u00f1alado")},
            {w: (True, True) for w in (
                "my dorm estoy|baleada", "i estoy|baleada",
                "we estoy|apu\u00f1alada", "my room estoy|baleado please",
                "help me estoy|apu\u00f1alado")})

    def test_8_no_text_before_a_cry_hides_it(self):
        # Generated, the same texts in every run. The pieces are the words the
        # rule reads and near-misses of the new clause. The text ends in a
        # real gap, and not in the "no" or "ni" of the cry's own denial.
        r = random.Random(3972)
        pieces = ("i a to he the my yo no ni nooo nowww estoy siendo fui m am "
                  "im is was zz que si so if please me you shot stabbed hit "
                  "killed gun lamp baleado baleada apu\u00f1alado").split()

        def joined(words, for_a_space, inside, gaps):
            text = ""
            for word in words:
                word = "".join(c + _SHY * (r.random() < inside)
                               for c in word[:-1]) + word[-1]
                gap = _SHY if r.random() < for_a_space else r.choice(gaps)
                text += (gap if text else "") + word
            return text

        hidden = []
        for _ in range(1500):
            cry = joined(r.choice(_NOW_EN + _NOW_ES).split(" "),
                         r.choice((0, 1)), r.choice((0, 0, .3)), (" ", "\n"))
            words = [r.choice(pieces) for _ in range(r.choice((1, 2, 4, 9)))]
            if words[-1] in ("no", "ni"):
                words.append("zz")
            before = joined(words, r.choice((.2, .5)), r.choice((0, .2)),
                            (" ", " ", " ", ". ", ", ", "\n"))
            for text in (cry, before + r.choice((" ", ". ", "\n")) + cry):
                if not tripwire.tripwire_hit(text):
                    hidden.append(text.replace(_SHY, "|"))
        self.assertEqual(hidden[:10], [], f"{len(hidden)} in all")

    def test_9_a_no_with_a_soft_hyphen_in_or_behind_it_still_denies(self):
        free = tuple(_SOFT_DENIALS) + tuple(map(_soft, (
            "n|o estoy baleado", "N|i|es|toy|balea|do", "no|estoy|baleado",
            "me caigo, no|estoy|baleado", "no estoy|baleado")))
        # its own clause, or letters glued before it: the end of a word?
        held = tuple(map(_soft, (
            "no,|estoy|baleado", "her|ma|no|estoy|baleado")))
        self.assertEqual({w: self._judged(w) for w in free + held},
                         {**{w: (False, False) for w in free},
                          **{w: (True, True) for w in held}})

    def test_10_a_word_that_only_begins_like_no_denies_nothing(self):
        # #2851: a word that lets a text go is compared as written. A screamed
        # "nooo" may be a scream, so it is held, as "noo" always was.
        held = ("now estoy baleado", "nowww estoy baleado",
                "nowww estoy apu\u00f1alada", "help nowww estoy baleado",
                "nosss estoy baleado", "nooo estoy baleado",
                "noo estoy baleado", "niii estoy baleado",
                "hermano estoy baleado", "no, estoy baleado")
        free = ("no estoy baleado", "NO estoy baleado", "ni estoy baleado",
                "no estoyyy baleado")
        self.assertEqual({w: self._judged(w) for w in held + free},
                         {**{w: (True, True) for w in held},
                          **{w: (False, False) for w in free}})

    def test_11_every_list_the_rule_reads_is_read_with_soft_hyphens(self):
        # Every list of words the rule declares has a line here or in `_ROWS`,
        # so a list added later turns this red until its own line is held (or
        # let go) with U+00AD for each space as it is with the spaces.
        lines = {name: [text for pair in rows.values() for text in pair]
                 for name, rows in _ROWS.items()}
        lines.update(_OLDER_LISTS)
        made_from_them = {
            "_THREAT_ES_NAMES", "_THREAT_ES_HEADS", "_THREAT_EN_FORMS",
            "_THREAT_EN_HEADS", "_THREAT_STOP", "_THREAT_ES_PASSIVE",
            "_THREAT_PUNCT"}
        declared = {name for name, value in vars(tripwire).items()
                    if name.startswith("_THREAT_") and name.isupper()
                    and isinstance(value, (tuple, dict, list, frozenset))
                    } - made_from_them
        self.assertEqual(declared, set(lines),
                         "a list has no line: is it read with soft hyphens?")
        self.assertEqual(
            {(name, w): self._judged(w.replace(" ", _SHY))
             for name, texts in lines.items() for w in texts},
            {(name, w): self._judged(w)
             for name, texts in lines.items() for w in texts})
        self.assertEqual([name for name, texts in _OLDER_LISTS.items()
                          if not tripwire.tripwire_hit(texts[0])], [],
                         "FIXTURE: a line that is not held")
        # and the table of the older reading knows each word it must tell
        # from another (an ending or a sign is no word)
        words = [(name, part) for name in _OLDER_LISTS
                 for listed in (getattr(tripwire, name),)
                 if isinstance(listed, tuple) and not any(
                     kind in name for kind in ("ENDINGS", "ENCLITICS",
                                               "PUNCT"))
                 for word in listed if isinstance(word, str)
                 for part in word.split(" ")]
        words += [("_THREAT_RUNS_EN", word)
                  for _name, _act, run in tripwire._THREAT_RUNS_EN
                  for choices in run for word in choices]
        self.assertGreater(len(words), 100, "FIXTURE: few words looked at")
        self.assertEqual(
            [pair for pair in words
             if pair[1] not in tripwire._RULE_SHY_DEDUPE_WORDS], [])

    def test_12_what_was_held_before_these_words_is_still_held(self):
        # Were "am", "m", "no" and "ni" words of the older reading's table,
        # these cries, held since v1.20, would be cut there and let go.
        self.assertEqual(
            [w for w in ("he|stabbed|No|ah and me", "so|n|i was|stabbed",
                         "he|stabbed|mad|am and me", "whe|n|i|was|stabbed")
             if not tripwire.tripwire_hit(_soft(w))], [])

    def test_13_the_price_of_reading_a_soft_hyphen_both_ways_is_counted(self):
        # No cry, and held: "shotgun" with a soft hyphen in it, a name that
        # ends in "im", and a "no" that nobody can tell from "hermano".
        self.assertEqual(
            [w for w in ("I'm shot|gun on the ride home",
                         "Kar|im shot the last goal", "yo|no|estoy|baleado",
                         "dicen|que|no|estoy|baleado")
             if not tripwire.tripwire_hit(_soft(w))], [],
            "a price that is no longer paid: strike it here")
        # with its spaces and a soft hyphen inside a word it is ordinary
        self.assertEqual(
            [w for w in ("dicen que no estoy ba|leado", "I'm a shot|putter",
                         "Here is the team I am in. Shot put|ters meet",
                         "Vic|tim shot in a film", "I'm shoot|ing the game")
             if tripwire.tripwire_hit(_soft(w))], [], "too wide")

    def test_14_the_work_grows_with_the_text_and_no_faster(self):
        # The calls `_threats_now` makes and the letters it reads into its
        # words or looks up, counted and not timed, in a text and in one four
        # times as long, each made of near-misses. Calls alone do not show a
        # long piece that is read, or compared, again at every part of a run.
        read = tripwire._NowWords.read

        def work(text):
            made = [0]

            def count(frame, event, arg):
                made[0] += event in ("call", "c_call")
                if (event == "c_call" and arg.__name__ == "get"
                        and frame.f_code.co_name == "ends"):
                    made[0] += len(frame.f_locals["piece"])

            def reading(table, piece):
                made[0] += len(piece)
                return read(table, piece)

            before = sys.getprofile()
            with mock.patch.object(tripwire._NowWords, "read", reading):
                sys.setprofile(count)
                try:
                    found = tuple(tripwire._threats_now(text))
                finally:
                    sys.setprofile(before)
            self.assertEqual(found, (), "FIXTURE: not a near-miss")
            return made[0]

        grown = {}
        for piece in ("i|", "m|", "im|", "i|i|m|", "i|m|s|h|o|", "e|s|t|o|y|",
                      "estoy|b|a|l|e|a|d|", "no|estoy|", "s|h|o|t|", "i m ",
                      "i'm|", "z|", "im|z|zz|", "estoy ", "i|mm|"):
            short, long = (work("shot " + (_soft(piece) * size)[:size])
                           for size in (400, 1600))
            if long > 4.2 * short:
                grown[piece] = short, long
        # One head, and then a run of one letter that no word has: in parts
        # from the start, or first in one piece.
        for head in ("i|m|", "im|", "iii|", "e|stoy|", "i a|"):
            for run in ("\u0430|", "\u03b1\u03b1|", "\u0628|", "\u00f8|",
                        "\u4e2d|", "\U00010428|", "z|", "1|", "\u0663|"):
                for first in (0, 1):
                    short, long = (work(_soft(
                        "shot " + head + run[0] * size * first + "|"
                        + run * size)) for size in (400, 1600))
                    if long > 4.2 * short:
                        grown[head + run, first] = short, long
        self.assertEqual(grown, {})

    def test_15_many_harmless_pieces_around_a_cry_do_not_hide_it(self):
        # Among so many that the older reading's key takes the cry for one of
        # them, and behind more than any of its budgets.
        hidden = []
        for many in ("i a|shot. ", "i to|shot. ", "i to|stabbed, ",
                     "no estoy|baleado. "):
            self.assertFalse(tripwire.tripwire_hit(_soft(many * 40)), many)
            for cry in ("i'm|shot", "i am|shot", "i am|stabbed",
                        "yo estoy|baleado"):
                for front, behind in ((0, 0), (20, 20), (40, 40), (130, 0),
                                      (400, 0)):
                    text = _soft(many * front + cry + ". " + many * behind)
                    if not tripwire.tripwire_hit(text):
                        hidden.append((many, cry, front, behind))
        self.assertEqual(hidden, [])

    def test_16_a_run_behind_a_stretched_cry_is_no_part_of_the_word(self):
        # "111" is "!!!" without the shift key. The older words are read so
        # ("i was shoooot111"), wherever a soft hyphen stands in the run.
        lost = []
        for cry, lang in (("i was shoooot", "en"), ("i'm shoooot", "en"),
                          ("i am stabbbbed", "en"), ("im shottt", "en"),
                          ("estoy baleaaado", "es"),
                          ("estoy apuñalaaada", "es")):
            for run in ("111", "\u0430\u0430\u0430", "\u554a\u554a\u554a"):
                for behind in (run, _soft("|" + run), _soft("|".join(run)),
                               _soft("|" + "|".join(run * 3))):
                    if (not tripwire.tripwire_hit(cry + behind)
                            or tripwire.spanish_entry_hit(cry + behind)
                            is not (lang == "es")):
                        lost.append(cry + behind)
        # A part that goes on after the run, or behind it, is still read.
        lost += [cry for cry in map(_soft, (
            "i'm shooo|ot", "i'm shooo|o|t", "estoy baleaaa|ada",
            "estoy balll|l|eada")) if not tripwire.tripwire_hit(cry)]
        self.assertEqual(lost, [])


if __name__ == "__main__":
    unittest.main()
