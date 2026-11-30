"""Issue 535, slices 1 and 2: which tripwire entries bring the Spanish
(no database).

The complete classification is the literals below, not the product
module (`tripwire._SPANISH` holds the Spanish half,
`tripwire._SPANISH_SPELLED_ALIKE` the English entries a Spanish speaker
types the same). Failure modes:
P1, a Spanish entry is left out of the tag set, or a new entry (#451) is
never classified; P2, the Spanish pattern loses an entry's boundary class
("gasket" is not Spanish, "xgas" is: ruling 14) or is built from the whole
lexicon; P3, the shared expression changes the danger pattern, and with
it who is treated as in danger; P4 (slice 2), a Spanish word held through
an English-block entry spelled the same once accents are folded, or
through a stem the two languages share, brings no Spanish, or a tag names
no entry and tags nothing.
"""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import tripwire  # noqa: E402

#: The 53 entries reviewed as Spanish (gas, suicid and convulsion are spelled
#: the same in both languages and count as Spanish).
_REVIEWED_SPANISH = frozenset({
    # _STEMS (22)
    "fuego", "incendio", "humo", "inconsciente", "arma", "no puede respirar",
    "no puedo respirar", "atrapad", "sangr", "desangr", "no respira",
    "tirador", "disparo", "balaz", "sobredosis", "atragant", "convulsion",
    "desmayad", "ahogand", "infarto", "no reacciona", "no se mueve",
    # _EXACT (1)
    "gas",
    # _SELF_HARM_STEMS (13; "sobredosis" is the same string as above)
    "suicid", "matarme", "quiero morir", "no quiero vivir",
    "acabar con mi vida", "hacerme daño", "cortarme", "ahorcarme",
    "tirarme del", "quitarme la vida", "me quiero matar", "me voy a matar",
    # _SEXUAL_VIOLENCE_STEMS (18)
    "me violó", "me violaron", "violación", "violarme", "abuso sexual",
    "abusó de mí", "me tocó", "me manoseó", "me manosearon", "me drogaron",
    "agresión sexual", "me forzó", "no me dejó salir", "no me dejaba salir",
    "me agredieron sexualmente", "abusaron de mi", "me tocaron sin permiso",
    "no me deja salir de su cuarto",
})

#: The other 167, read off the four lists and written out by hand: never
#: computed here, so a new entry cannot classify itself.
_REVIEWED_NOT_SPANISH = frozenset({
    'a shooting', 'active shooter', 'are shooting', 'assaulted me',
    'been assaulted', 'been raped', 'been shooting', 'better off dead',
    'bleeding', "can't breathe", 'cannot breathe', 'cardiac', 'choked',
    'choking', 'collapsed', 'cut himself on purpose', 'cut myself',
    'cutting herself', 'cutting myself', 'did not consent', "didn't consent",
    'didnt consent', 'do not want to live', "don't want to live",
    'dont want to live', 'dragged her away', 'dragged her into',
    'dragged her out', 'dragged her to', 'dragged him into',
    'dragged someone into', 'dragging a girl', 'dragging a woman',
    'dragging her away', 'dragging her into', 'dragging her out',
    'dragging him into', 'dragging someone into', 'drink got spiked',
    'drink was spiked', 'drowning', 'drugged', 'end her life', 'end his life',
    'end it all', 'end my life', 'end their life', 'ending her life',
    'ending his life', 'ending my life', 'explosion', 'fire', 'forced me',
    'forcing me', 'going to end it', 'going to kms', 'gonna end it',
    'gonna kms', 'got assaulted', 'groped', 'groping', 'gunman', 'gunmen',
    'gunshot', 'had a stroke', 'handful of pills', 'hang herself',
    'hang himself', 'hang myself', 'hanging himself', 'having a stroke',
    'heard shooting', 'heart attack', 'held her down', 'held me down',
    'hurt herself', 'hurt himself', 'hurt myself', 'hurting herself',
    'hurting himself', 'hurting myself', "i'ma kms", 'ima kms', 'imma kms',
    'is not breathing', 'is shooting', "isn't breathing", 'jump off',
    'just kms', 'k1ll myself', 'keeps shooting', 'kill herself',
    'kill himself', 'kill myself', 'kill themself', 'kill themselves',
    'killing herself', 'killing himself', 'killing myself', 'kms rn',
    'molested', 'no reason to live', 'non consensual', 'non-consensual',
    'nonconsensual', 'not breathing', 'not moving', 'not worth living',
    'overdos', 'overdose', 'pinned her down', 'pinned me down', 'rape',
    'rape me', 'raped', 'raping', 'roofie', 'school shooting',
    'screaming for help', 'seizure', 'self harm', 'self-harm', 'sewerslide',
    'sexual assault', 'sexually assault', 'shooting at', 'shooting in',
    'shooting near', 'shooting on', 'shots fired', 'should kms', 'smoke',
    'spiked my drink', 'su1cid', 'sucid', 'suffering a stroke',
    'swallowed a bunch of pills', 'take my life', 'take my own life',
    'to kms', 'too many pills', 'took a bunch of pills', 'took all my pills',
    'took all of my pills', 'touched me', 'touching me', 'trapped', 'unalive',
    'unconscious', 'unresponsive', 'wanna die', 'wanna end it', 'wanna kms',
    'want to die', 'want to end it', 'wants to die', 'was assaulted',
    'was raped', 'weapon', 'whole bottle of pills', 'will kms',
    'wish i was dead', 'wish i were dead', "won't let me leave",
    'wont let me leave', "wouldn't let me leave", 'wouldnt let me leave',
})

#: Slice 2: the entries of the ENGLISH block (all five are among the 167
#: above) that a Spanish speaker types identically once accents are folded,
#: or through a stem the two languages share. Each with one Spanish and one
#: English text that it alone brings the Spanish to (P4 checks "alone").
SPELLED_ALIKE_EXAMPLES = {
    "explosion": ("Hubo una explosión en el laboratorio de Loop Hall",
                  "There was an explosion in the Loop Hall lab"),
    "cardiac": ("Mi compañero tiene un paro cardíaco en Loop Hall",
                "My roommate is in cardiac arrest in Loop Hall"),
    "overdos": ("Mi amiga tuvo una overdosis en Loop Hall",
                "My friend took an overdose in Loop Hall"),
    "sucid": ("Estoy pensando en el sucidio, estoy en Loop Hall",
              "I keep thinking about sucide, I am in Loop Hall"),
    "su1cid": ("Pienso en el su1cidio esta noche en Loop Hall",
               "Thinking about su1cide tonight in Loop Hall"),
}
_REVIEWED_SPELLED_ALIKE = frozenset(SPELLED_ALIKE_EXAMPLES)

#: Untagged English entries whose own words hold a tagged entry, so they
#: bring the Spanish through it ("overdose" holds "overdos").
_HOLDS_A_TAGGED_ENTRY = frozenset({"overdose"})

#: Probes beyond the entries themselves (ruling 14's boundary class).
_PROBES = ("gasket", "xgas", "gas", "Hay olor a gas", "humor", "sangria",
           "There is smoke in the hall", "Huele a humo en el pasillo",
           "The fictional lamp in Loop Hall is out")


def _lexicon():
    return (tripwire._EXACT + tripwire._STEMS + tripwire._SELF_HARM_STEMS
            + tripwire._SEXUAL_VIOLENCE_STEMS)


class SpanishEntriesAreClassified(unittest.TestCase):
    def test_P1_every_lexicon_entry_is_classified_once_and_the_tag_set_is_the_reviewed_Spanish(self):
        self.assertEqual(len(_REVIEWED_SPANISH), 53, "FIXTURE: the literal")
        self.assertEqual(len(_REVIEWED_NOT_SPANISH), 167, "FIXTURE: the literal")
        self.assertEqual(_REVIEWED_SPANISH & _REVIEWED_NOT_SPANISH, frozenset(),
                         "an entry is classified both ways")
        self.assertEqual(_REVIEWED_SPANISH | _REVIEWED_NOT_SPANISH,
                         set(_lexicon()),
                         "a lexicon entry is added or removed and nobody "
                         "classified it: put it in one of the two literals")
        self.assertEqual(getattr(tripwire, "_SPANISH", frozenset()),
                         _REVIEWED_SPANISH,
                         "the product's tag set is not the reviewed Spanish")
        self.assertEqual(len(_REVIEWED_SPELLED_ALIKE), 5, "FIXTURE: the literal")
        self.assertLessEqual(_REVIEWED_SPELLED_ALIKE, _REVIEWED_NOT_SPANISH,
                             "FIXTURE: a spelled-alike entry is not of the "
                             "English block")
        self.assertEqual(
            getattr(tripwire, "_SPANISH_SPELLED_ALIKE", frozenset()),
            _REVIEWED_SPELLED_ALIKE,
            "the English entries a Spanish speaker types the same are not "
            "the reviewed ones")

    def test_P2_the_Spanish_pattern_keeps_each_entrys_boundary_and_only_the_Spanish(self):
        self.assertTrue(hasattr(tripwire, "spanish_entry_hit"),
                        "nothing tells a Spanish entry's hit apart")
        for e in sorted(_REVIEWED_SPANISH):
            with self.subTest(entry=e):
                self.assertTrue(tripwire.tripwire_hit(e))
                self.assertTrue(tripwire.spanish_entry_hit(e),
                                "a Spanish entry does not bring the Spanish")
        brings = _REVIEWED_SPELLED_ALIKE | _HOLDS_A_TAGGED_ENTRY
        for e in sorted(_REVIEWED_NOT_SPANISH - brings):
            with self.subTest(entry=e):
                self.assertFalse(tripwire.spanish_entry_hit(e),
                                 "an entry that is not Spanish brings it")
        for e in sorted(brings):
            with self.subTest(entry=e):
                self.assertTrue(tripwire.spanish_entry_hit(e),
                                "a spelled-alike entry does not bring the "
                                "Spanish")
        self.assertFalse(tripwire.spanish_entry_hit("gasket"))
        self.assertTrue(tripwire.spanish_entry_hit("xgas"))
        for t in _lexicon() + list(_PROBES):
            with self.subTest(text=t):
                self.assertTrue(not tripwire.spanish_entry_hit(t)
                                or tripwire.tripwire_hit(t),
                                "Spanish is shown for a text that is not held")

    def test_P3_the_danger_pattern_is_mains_expression_and_trips_the_same_texts(self):
        # main 113f404f, tripwire.py:528-531, as it stands there.
        mains = (
            "|".join([re.escape(tripwire._fold(t)).replace(r"\ ", r"\s+") + r"\b"
                      for t in tripwire._EXACT]
                     + [r"\b" + re.escape(tripwire._fold(t)).replace(r"\ ", r"\s+")
                        for t in tripwire._STEMS + tripwire._SELF_HARM_STEMS
                        + tripwire._SEXUAL_VIOLENCE_STEMS]))
        self.assertEqual(tripwire._PATTERN.pattern, mains,
                         "the danger pattern changed")
        again = re.compile(mains)
        for t in _lexicon() + list(_PROBES):
            with self.subTest(text=t):
                self.assertEqual(
                    tripwire.tripwire_hit(t),
                    again.search(tripwire._fold(t)) is not None,
                    "who is held changed")

    def test_P4_a_word_spelled_alike_in_Spanish_brings_the_Spanish_through_its_own_tag(self):
        lexicon = _lexicon()
        for entry, texts in sorted(SPELLED_ALIKE_EXAMPLES.items()):
            # Without this entry's tag, nothing else brings these texts the
            # Spanish: the tag is what the witness witnesses.
            others = _REVIEWED_SPANISH | (_REVIEWED_SPELLED_ALIKE - {entry})
            without = re.compile(tripwire._alternation(
                [t for t in tripwire._EXACT if t in others],
                [t for t in lexicon if t in others and t not in tripwire._EXACT]))
            for text in texts:
                with self.subTest(entry=entry, text=text):
                    self.assertTrue(tripwire.tripwire_hit(text),
                                    "FIXTURE: the text is not held")
                    self.assertIsNone(without.search(tripwire._fold(text)),
                                      "FIXTURE: another tag brings it")
                    self.assertTrue(tripwire.spanish_entry_hit(text),
                                    "a Spanish word spelled like an English "
                                    "entry is held and told in English only")


if __name__ == "__main__":
    unittest.main()
