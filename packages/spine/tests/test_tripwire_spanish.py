"""Issue 535, slice 1: which tripwire entries are Spanish (no database).

The complete classification is the two literals below, not the product
module (`tripwire._SPANISH` holds the Spanish half). Failure modes:
P1, a Spanish entry is left out of the tag set, or a new entry (#451) is
never classified; P2, the Spanish pattern loses an entry's boundary class
("gasket" is not Spanish, "xgas" is: ruling 14) or is built from the whole
lexicon; P3, the shared expression changes the danger pattern, and with
it who is treated as in danger. Lexicon v1.19 (#1068's fourth change,
DD-026) enters a grammar; P1 classifies its entries by the hand-written
words below.
"""
import pathlib
import re
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import tripwire  # noqa: E402

#: The 72 entries reviewed as Spanish (gas, suicid and convulsion are spelled
#: the same in both languages and count as Spanish).
_REVIEWED_SPANISH = frozenset({
    # _STEMS (29; #1068's danger sentences: three at v1.17, four at v1.18)
    "fuego", "incendio", "humo", "inconsciente", "arma", "no puede respirar",
    "no puedo respirar", "atrapad", "sangr", "desangr", "no respira",
    "tirador", "disparo", "balaz", "sobredosis", "atragant", "convulsion",
    "desmayad", "ahogand", "infarto", "no reacciona", "no se mueve",
    "mi vida corre peligro", "me quiere hacer daño", "me quieren hacer daño",
    "estoy en peligro", "estamos en peligro", "corro peligro",
    "corremos peligro",
    # _EXACT (1)
    "gas",
    # _SELF_HARM_STEMS (25; "sobredosis" is the same string as above; the
    # last twelve, the pronoun before the verb, are #1068's at v1.18)
    "suicid", "matarme", "quiero morir", "no quiero vivir",
    "acabar con mi vida", "hacerme daño", "cortarme", "ahorcarme",
    "tirarme del", "quitarme la vida", "me quiero matar", "me voy a matar",
    "me quiero hacer daño", "me voy a hacer daño", "me quiero quitar la vida",
    "me voy a quitar la vida", "me quiero cortar", "me voy a cortar",
    "me quiero ahorcar", "me voy a ahorcar", "me quiero tirar del",
    "me voy a tirar del", "me voy hacer daño", "me voy ahorcar",
    # _SEXUAL_VIOLENCE_STEMS (18)
    "me violó", "me violaron", "violación", "violarme", "abuso sexual",
    "abusó de mí", "me tocó", "me manoseó", "me manosearon", "me drogaron",
    "agresión sexual", "me forzó", "no me dejó salir", "no me dejaba salir",
    "me agredieron sexualmente", "abusaron de mi", "me tocaron sin permiso",
    "no me deja salir de su cuarto",
})

#: The other 174, read off the four lists and written out by hand: never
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
    # #1068's English danger sentences, v1.18 (7)
    'i am in danger', "i'm in danger", 'im in danger', 'we are in danger',
    "we're in danger", 'my life is in danger', "my life's in danger",
})

#: Issue 1068's fourth change (DD-026, lexicon v1.19): someone will kill,
#: hurt or threaten the sender. Its entries are a grammar, so they are
#: classified as one: the words below are written out by hand from the
#: decision, never read from the product, and `_v119` builds the entries
#: from them. A word the product adds or drops is classified by nobody
#: until it is written here. `test_a_threat_against_the_sender_is_held`
#: reads these same words.
V119_ES_PRONOUNS = ("me", "nos")
V119_ES_AUXILIARIES = (
    "va a", "van a", "vas a", "va", "van", "quiere", "quieren", "quería",
    "querían", "quiso", "quisieron", "intenta", "intentan", "intentó",
    "intentaron", "trata de", "tratan de", "trató de", "trataron de",
    "está por", "están por", "iba a", "iban a", "amenaza con", "amenazan con",
    "amenazó con", "amenazaron con", "vuelve a", "volvió a", "va a volver a",
    "puede", "pueden", "podría", "podrían")
V119_ES_ACTS = ("matar", "hacer daño", "lastimar", "pegar", "golpear",
                "apuñalar", "acuchillar", "disparar", "balear", "ahorcar",
                "estrangular", "quitar la vida", "atacar", "agredir",
                "violar")
#: the act whose entries are sexual-violence entries
V119_ES_RAPE = "violar"
#: a threat named as a threat (its forms only)
V119_ES_NAMED = ("amenazar",)
#: each verb: (its forms after the pronoun, its participle, its gerund)
V119_ES_FORMS = {
    "matar": (("mata", "mató"), "matado", "matando"),
    "hacer daño": (("hace daño", "hacen daño", "hizo daño", "hicieron daño",
                    "hacía daño", "hacían daño", "hará daño", "harán daño",
                    "haría daño", "harían daño"), "hecho daño",
                   "haciendo daño"),
    "lastimar": (("lastim",), "lastimado", "lastimando"),
    "pegar": (("peg",), "pegado", "pegando"),
    "golpear": (("golpe",), "golpeado", "golpeando"),
    "apuñalar": (("apuñal",), "apuñalado", "apuñalando"),
    "acuchillar": (("acuchill",), "acuchillado", "acuchillando"),
    "disparar": (("dispar",), "disparado", "disparando"),
    "balear": (("bale",), "baleado", "baleando"),
    "ahorcar": (("ahorc",), "ahorcado", "ahorcando"),
    "estrangular": (("estrangul",), "estrangulado", "estrangulando"),
    "quitar la vida": (("quita la vida", "quitan la vida", "quitó la vida",
                        "quitaron la vida", "quitará la vida",
                        "quitarán la vida"), "quitado la vida",
                       "quitando la vida"),
    "atacar": (("atac",), "atacado", "atacando"),
    "agredir": (("agred",), "agredido", "agrediendo"),
    "violar": (("viol",), "violado", "violando"),
    "amenazar": (("amenaz",), "amenazado", "amenazando"),
}
V119_ES_PERFECT = ("ha", "han", "había", "habían")
V119_ES_PROGRESSIVE = ("está", "están", "estaba", "estaban", "sigue",
                       "siguen")
V119_ES_WANTS = ("quiere", "quieren", "quería", "querían")
V119_ES_DEAD = ("muert", "ver muert")
V119_ES_THREATENERS = ("te voy a", "te vamos a")
V119_ES_FUTURE_ENDINGS = ("é", "emos")
V119_ES_FUTURE_STEMS = {"hacer": "har"}
#: the forms an earlier version already holds, not entered twice
V119_ES_HELD_BEFORE = ("matarme", "hacerme daño", "quitarme la vida",
                       "ahorcarme", "violarme", "me quiere hacer daño",
                       "me quieren hacer daño")
V119_EN_AUXILIARIES = ("going to", "gonna", "wanna", "wants to", "want to",
                       "trying to", "tried to", "will", "ll", "would", "d",
                       "can", "could", "may", "might", "threatened to",
                       "threatening to", "about to")
V119_EN_ACTS = ("kill", "murder", "hurt", "hit", "beat", "punch", "stab",
                "shoot", "strangle", "choke", "attack")
V119_EN_OBJECTS = ("me", "us")
V119_EN_NAMED = ("threaten",)
#: each verb: (forms entered bare, the passive's participles, forms entered
#: only after a person)
V119_EN_FORMS = {
    "kill": (("kills", "killed"), (), ("killing",)),
    "murder": (("murders", "murdered"), (), ("murdering",)),
    "hurt": (("hurt", "hurts", "hurting"), ("hurt",), ()),
    "hit": (("hit", "hits", "hitting"), ("hit",), ()),
    "beat": (("beat", "beats", "beating"), ("beaten", "beat up"), ()),
    "punch": (("punch", "punches", "punched", "punching"), ("punched",), ()),
    "stab": (("stab", "stabs", "stabbed", "stabbing"), ("stabbed",), ()),
    "shoot": (("shoots", "shot", "shooting"), ("shot",), ()),
    "strangle": (("strangle", "strangles", "strangled", "strangling"),
                 ("strangled",), ()),
    "choke": (("choke", "chokes", "choked", "choking"), ("choked",), ()),
    "attack": (("attack", "attacks", "attacked", "attacking"),
               ("attacked",), ()),
    "threaten": (("threaten", "threatens", "threatened", "threatening"),
                 ("threatened",), ()),
}
V119_EN_KILLING_SUBJECTS = ("he's", "he is", "hes", "she's", "she is",
                            "they're", "they are", "theyre", "someone is")
V119_EN_PASSIVE = ("i was", "i got", "i've been", "ive been", "i have been",
                   "i'm being", "im being", "i am being", "we were",
                   "we got", "we've been", "weve been", "we have been",
                   "we're being", "we are being")
V119_EN_INTENSIFIERS = ("fucking", "fuckin", "freaking")
V119_EN_WANTS = ("wants", "want", "wanted")
V119_EN_THREATENERS = ("i'm going to", "im going to", "i am going to",
                       "i'm gonna", "im gonna", "i am gonna", "i will",
                       "i'll", "ill", "we're going to", "we are going to",
                       "we're gonna", "we will", "we'll")


def _enclitic(act, pronoun):
    """The pronoun on the act's verb: "hacer daño" -> "hacerme daño"."""
    verb, _, rest = act.partition(" ")
    return (verb + pronoun + " " + rest).strip()


def _future(act):
    """The act's first-person futures: "matar" -> "mataré", "mataremos";
    "hacer daño" -> "haré daño", "haremos daño"."""
    verb, _, rest = act.partition(" ")
    stem = V119_ES_FUTURE_STEMS.get(verb, verb)
    return {(stem + e + " " + rest).strip() for e in V119_ES_FUTURE_ENDINGS}


def _es_of(verb):
    """Every Spanish entry one verb makes."""
    forms, participle, gerund = V119_ES_FORMS[verb]
    out = ({f"{p} {f}" for p in V119_ES_PRONOUNS for f in forms}
           | {f"{p} {h} {participle}" for p in V119_ES_PRONOUNS
              for h in V119_ES_PERFECT}
           | {f"{p} {h} {gerund}" for p in V119_ES_PRONOUNS
              for h in V119_ES_PROGRESSIVE})
    if verb in V119_ES_ACTS:
        out |= ({f"{p} {a} {verb}" for p in V119_ES_PRONOUNS
                 for a in V119_ES_AUXILIARIES}
                | {_enclitic(verb, p) for p in V119_ES_PRONOUNS}
                | {f"{t} {verb}" for t in V119_ES_THREATENERS}
                | {"te " + f for f in _future(verb)})
    return out - set(V119_ES_HELD_BEFORE)


def v119():
    """(Spanish entries, of which the rape threats; English entries), as the
    decision builds them, from the hand-written words above."""
    es = set().union(*(_es_of(v) for v in V119_ES_ACTS + V119_ES_NAMED))
    es |= {f"{p} {w} {d}" for p in V119_ES_PRONOUNS for w in V119_ES_WANTS
           for d in V119_ES_DEAD}
    rape = _es_of(V119_ES_RAPE)
    en = ({f"{a} {act} {o}" for a in V119_EN_AUXILIARIES
           for act in V119_EN_ACTS for o in V119_EN_OBJECTS}
          | {f"{t} {act} you" for t in V119_EN_THREATENERS
             for act in V119_EN_ACTS}
          | {f"{w} {o} dead" for w in V119_EN_WANTS for o in V119_EN_OBJECTS})
    for verb in V119_EN_ACTS + V119_EN_NAMED:
        bare, participles, after_a_person = V119_EN_FORMS[verb]
        en |= {f"{f} {o}" for f in bare for o in V119_EN_OBJECTS}
        en |= {f"{s} {f} {o}" for s in V119_EN_KILLING_SUBJECTS
               for f in after_a_person for o in V119_EN_OBJECTS}
        en |= {f"{s} {p}" for s in V119_EN_PASSIVE for p in participles}
        if verb not in V119_EN_ACTS:
            continue
        if verb in bare:
            en |= {f"{i} {verb} {o}" for i in V119_EN_INTENSIFIERS
                   for o in V119_EN_OBJECTS}
        else:
            en |= {f"{a} {i} {verb} {o}" for a in V119_EN_AUXILIARIES
                   for i in V119_EN_INTENSIFIERS for o in V119_EN_OBJECTS}
    return frozenset(es), frozenset(rape), frozenset(en)


_V119_SPANISH, _V119_RAPE, _V119_NOT_SPANISH = v119()

#: Probes beyond the entries themselves (ruling 14's boundary class).
_PROBES = ("gasket", "xgas", "gas", "Hay olor a gas", "humor", "sangria",
           "There is smoke in the hall", "Huele a humo en el pasillo",
           "The fictional lamp in Loop Hall is out")


def _lexicon():
    return (tripwire._EXACT + tripwire._STEMS + tripwire._SELF_HARM_STEMS
            + tripwire._SEXUAL_VIOLENCE_STEMS)


class SpanishEntriesAreClassified(unittest.TestCase):
    def test_P1_every_lexicon_entry_is_classified_once_and_the_tag_set_is_the_reviewed_Spanish(self):
        self.assertEqual(len(_REVIEWED_SPANISH), 72, "FIXTURE: the literal")
        self.assertEqual(len(_REVIEWED_NOT_SPANISH), 174, "FIXTURE: the literal")
        self.assertEqual((len(_V119_SPANISH), len(_V119_RAPE),
                          len(_V119_NOT_SPANISH)), (1501, 95, 1209),
                         "FIXTURE: v1.19's grammar")
        self.assertEqual((_REVIEWED_SPANISH | _REVIEWED_NOT_SPANISH)
                         & (_V119_SPANISH | _V119_NOT_SPANISH), frozenset(),
                         "a v1.19 entry is an entry the lexicon already held")
        spanish = _REVIEWED_SPANISH | _V119_SPANISH
        other = _REVIEWED_NOT_SPANISH | _V119_NOT_SPANISH
        self.assertEqual(spanish & other, frozenset(),
                         "an entry is classified both ways")
        self.assertEqual(spanish | other,
                         set(_lexicon()),
                         "a lexicon entry is added or removed and nobody "
                         "classified it: put it in one of the two literals, "
                         "or in v1.19's grammar")
        self.assertEqual(getattr(tripwire, "_SPANISH", frozenset()),
                         spanish,
                         "the product's tag set is not the reviewed Spanish")

    def test_P2_the_Spanish_pattern_keeps_each_entrys_boundary_and_only_the_Spanish(self):
        self.assertTrue(hasattr(tripwire, "spanish_entry_hit"),
                        "nothing tells a Spanish entry's hit apart")
        for e in sorted(_REVIEWED_SPANISH | _V119_SPANISH):
            with self.subTest(entry=e):
                self.assertTrue(tripwire.tripwire_hit(e))
                self.assertTrue(tripwire.spanish_entry_hit(e),
                                "a Spanish entry does not bring the Spanish")
        for e in sorted(_REVIEWED_NOT_SPANISH | _V119_NOT_SPANISH):
            with self.subTest(entry=e):
                self.assertFalse(tripwire.spanish_entry_hit(e),
                                 "an entry that is not Spanish brings it")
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


if __name__ == "__main__":
    unittest.main()
