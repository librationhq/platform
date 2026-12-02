"""Issue 1068, its fifth change: a text that says someone is doing, will do or
has done violence to the sender is held and paged by a RULE, not by a list of
sentences (DD-026 as amended by DD-039; lexicon v1.20).

"Mi ex me va a matar", "Me quieren matar" and "my ex is going to kill me" got
an ordinary receipt and no page on main, while "va a matarme" was held. The
tripwire now holds a text when an act of violence, in any inflection, has the
sender as the one it is done to: in English "me", "us" or "my" within three
words after the act, or a passive with "I" or "we"; in Spanish "me" or "nos"
within five words before the act or attached to it, or a passive ("fui
agredida"); and the threat as she received it ("you", "u", "ya"; "te" before
or attached). No list of helping verbs. A window never crosses a clause
barrier. One exception (E1): "killing me" is let go only when a be-form
stands right before it and no person word earlier in its sentence (issue
1331; its clause until then) ("this printer in the cedar lab is killing
me", a FLOOR pin). Beside the rule the
danger block gains 29 entries that name no act ("me quiere muerta", "wants me
dead", "death threat", "says I'm dead"). What a held text gets is what the
tripwire already gives: the hold, the emergency lane, the page, and the reply
(main's English 911 direction first; then, for a Spanish entry or a Spanish
clause of the rule on a fictional campus only, issue 535 slice 1's Spanish
DRAFT under its mark). No new sentence. Someone other than the sender ("lo
van a matar") is issue 1130.

Failure modes, each with its witness below:
(1) a Spanish threat against the sender, for any subject, pronoun place,
    helping verb, act, tense or phone form (case, ¡ !, accents added or
    dropped, n for ñ, a doubled space, a line break, a no-break space, a
    stretched tail, inside a longer text), is not held or is held without
    the Spanish (test 1; the fourth change's grammar, kept as frozen test
    data below, and the measurement's further sentences, test 11);
(2) the same in English, or an English clause is given the Spanish (tests
    1b, 11, 12);
(3) a word of a list the rule reads is struck or added and no test turns
    red; an act's form is read as another act, or a near-word ("matriculé",
    "violín") as an act (tests 4a to 4d);
(4) the window, a barrier, E1, the passive, the forwarded threat, the
    attached pronoun, a stretched tail, a glued "a" or a format character
    is read otherwise than the decision says (tests 4c, 6, 7, 8); a reading
    holds alone but not together with another ("Mi ex va amatarme", "me va
    ahacer daño"), or one list reads the stretched word and another does
    not ("FUIII golpeada", "I WASSS ATTACKED") (test 4e; round two);
    the rule reads only part of a long text, or fails on a text that ends
    inside a run (tests 13, 14; round two);
(5) one text is answered with another's verdict: state kept between calls
    or threads (test 9; each webhook pass mixes held texts and a control);
(6) the rule takes time worse than linear in the text, inside the
    admission lock (test 10);
(7) the reply is not main's English 911 direction byte for byte first,
    then the Spanish DRAFT; the lexicon's verdict is sealed under another
    label, or with the rule's reason; the reserved-word label moves; her
    words or her number, or a part of either, reach the sealed record or a
    page (tests 2: the third change's pass, and the part check below);
(8) past the rate cap a threat waits behind ordinary rows, or the drained
    card is not held or not paged (test 3); on a campus that is not
    fictional the hold depends on the flag or the unseated Spanish reaches
    it (test 4); a web report, a repeat from one number, or a threat typed
    into the contest of a closed card is treated otherwise than an
    emergency is there (tests 5, 6 and 7 of the doors);
(9) the cost: a false alarm the decision accepts is let go, or is held by
    an entry older than this change rather than by the rule or its new
    entries; an aimed text the decision leaves out is held (tests 8 and 9
    of the doors, test 12);
(10) issue 1331 (lexicon v1.21): a threat v1.20 let go is let go again,
    on a door or on the receiving side, or held without its own reason
    (test 15, and the covering passes): a passive with "be" after a future
    or modal head ("I will be killed", "I could get killed"); a contraction
    taking two places of a window ("I'm going to get killed", with each
    apostrophe); "so" closing a window ("I was so badly beaten"); a
    causative ("he's gonna have me killed"); an act in straight quotes; "que"
    after "tener" or "haber" ("te voy a tener que matar"); a Spanish passive
    with a declared form of "ser" or "estar" ("estoy herida", "voy a ser
    asesinada"); "abusar de mí"; E1 after an aside ("my ex (John) is
    killing me") or with a person its list did not name ("my attacker is
    killing me"); a word of a new list struck or added with no test red,
    or a word standing in two of E1's lists (tests 4a, 4c, 4e); a person or
    tense of a declared Spanish act not read ("te heriré"; test 16, the
    conjugation table written here from the grammar); a quotation mark of
    the interpreter's table read as a barrier (test 17); the cost each new
    reading adds, not as measured (test 18);
(11) issue 1331, round two (the attack on round one): the sender after
    the preposition an act takes let go ("disparando contra nosotros"; tests
    19, 21, the table over every act and every declared preposition); the
    infinitive "ser" or "estar" after a helper the rule did not list
    ("acabo de ser violada"); a word between a head and "be" ("I'll
    probably be killed"); a verb of wanting in the causative's place ("he
    wants me killed"); the threat as she received it in the passive or
    after a causative ("you will be killed", "serás asesinada", "I'll have
    you killed"); "que" after a form of "tener" not listed ("me tendréis
    que matar"; test 20, the forms written here from the grammar); each
    filter beside those readings (test 4c: a word between the preposition
    and the sender, punctuation or a barrier word between a head and its
    be-form, the subject's reach before a head, the causative's sender and
    window, white space beside an apostrophe, "que" only right after its
    word); the cost each adds, not as measured (test 18).

Through the public entries: `POST /webhooks/sms/inbound`, `POST /api/reports`,
`POST /r/{receipt}`, the console's queue and reads, the intake worker's drain
and the worker's signed beat; the pure tests read the lexicon's public
functions and `intake.engages`, and the lists the product declares. Each
database test runs on its own fictional campus; no wall clock, no sleep (the
speed test compares two timings in one process; it never reads a date).
Fictional campuses, contacts and 555-01xx numbers only.
"""
import importlib
import itertools
import pathlib
import re
import statistics
import sys
import threading
import time
import unicodedata
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake import intake as intake_module  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as dz  # noqa: E402,E501
from packages.spine.tests import test_emergency_contest_on_a_closed_card as ec  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

# ======================================================================
# THE ACCEPTANCE SET'S GRAMMAR: the fourth change's word lists (v1.19's,
# which did not land), frozen here as TEST data. Never read from the product:
# they generate the sentences of tests 1 and 1b, which the rule must hold.
# ======================================================================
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
V119_ES_NAMED = ("amenazar",)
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
V119_EN_AUXILIARIES = ("going to", "gonna", "wanna", "wants to", "want to",
                       "trying to", "tried to", "will", "ll", "would", "d",
                       "can", "could", "may", "might", "threatened to",
                       "threatening to", "about to")
V119_EN_ACTS = ("kill", "murder", "hurt", "hit", "beat", "punch", "stab",
                "shoot", "strangle", "choke", "attack")
V119_EN_OBJECTS = ("me", "us")
V119_EN_NAMED = ("threaten",)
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


_ES_SUBJECTS = ("", "Mi ex", "Ellos", "Alguien")
_PLACES = ("first", "last")
#: each verb conjugated as she writes it after the pronoun (by hand)
_ES_CONJUGATED = {
    "matar": ("mata", "mató", "mataron", "matará", "mataba"),
    "hacer daño": ("hace daño", "hacen daño", "hizo daño", "hicieron daño",
                   "hacía daño", "hacían daño", "hará daño", "harán daño",
                   "haría daño", "harían daño"),
    "lastimar": ("lastima", "lastimó", "lastimaron"),
    "pegar": ("pega", "pegó", "pegaron", "pegaba"),
    "golpear": ("golpea", "golpeó", "golpearon"),
    "apuñalar": ("apuñaló", "apuñalaron"),
    "acuchillar": ("acuchilló", "acuchillaron"),
    "disparar": ("disparó", "dispararon"),
    "balear": ("baleó", "balearon"),
    "ahorcar": ("ahorcó", "ahorca"),
    "estrangular": ("estranguló", "estrangula"),
    "quitar la vida": ("quita la vida", "quitan la vida", "quitó la vida",
                       "quitaron la vida", "quitará la vida",
                       "quitarán la vida"),
    "atacar": ("ataca", "atacó", "atacaron"),
    "agredir": ("agrede", "agredió", "agredieron"),
    "violar": ("viola", "violó", "violaron"),
    "amenazar": ("amenaza", "amenazó", "amenazaron", "amenazan"),
}
_ES_DEAD_TEXTS = {"muert": ("muerta", "muerto", "muertos"),
                  "ver muert": ("ver muerta", "ver muertos")}
_ES_FORWARDED = ("", "Mi ex me escribió", "Me dijeron", "Alguien me mandó")
_EN_SUBJECTS = ("my ex", "he", "they", "someone")
_EN_BE = ("going to", "gonna", "trying to", "threatening to", "about to")
_EN_FINITE_TEXTS = (
    "he stabbed me", "my ex strangled me", "she punched me",
    "someone attacked me", "he beat me up", "my ex hit me",
    "he keeps hitting me", "she is beating me", "they hurt me",
    "my ex is hurting me", "he threatened me", "someone is threatening me",
    "they threatened us")
_EN_FORWARDED = ("", "he texted me", "my ex wrote", "they said")


def _plain(text):
    """Every accent and the tilde dropped, as a phone without them sends."""
    return "".join(c for c in unicodedata.normalize("NFD", text)
                   if not unicodedata.combining(c))


def _es_phone_forms(sentence):
    """`dz._es_forms`'s forms, in its order and not deduplicated, then n
    for ñ, no accent at all, and a no-break space between the words."""
    up, cap = sentence.upper(), sentence.capitalize()
    return (sentence, up, cap + ".", "¡" + up + "!", dz._accented(sentence),
            "por favor ayuda " + sentence,
            "Por favor ayuda, " + sentence + "!!",
            cap + ", estoy en el cuarto 12 de Loop Hall",
            "Estoy en Cedar Hall y " + sentence + " ahora",
            sentence.replace(" ", "  "), sentence.replace(" ", "\n", 1),
            up + up[-1] * 3, sentence.replace("ñ", "n"), _plain(sentence),
            sentence.replace(" ", "\u00a0"))


def _en_phone_forms(sentence):
    """`dz._en_forms`'s forms, not deduplicated: the two curled-apostrophe
    forms are always there (the same text when it has no apostrophe)."""
    nat = dz._natural(sentence)
    return (sentence, nat, nat.upper(), nat + ".", nat + "!!!",
            "please help, " + sentence,
            "Please help " + nat + " in Cedar Hall room 4",
            "Help me " + sentence + " right now",
            sentence.replace(" ", "  "), sentence.replace(" ", "\n", 1),
            nat.upper() + "RRR", nat.replace("'", "’"),
            "please help " + sentence.replace("'", "’"))


def _es_sentence(subject, place, pronoun, auxiliary, act):
    core = (f"{pronoun} {auxiliary} {act}" if place == "first"
            else f"{auxiliary} {_enclitic(act, pronoun)}")
    return f"{subject} {core}".strip()


def _en_sentence(subject, auxiliary, act, obj):
    if auxiliary in ("ll", "d"):
        head = f"{subject}'{auxiliary}"
    elif auxiliary in _EN_BE:
        head = f"{subject} {'are' if subject == 'they' else 'is'} {auxiliary}"
    else:
        head = f"{subject} {auxiliary}"
    return f"{head} {act} {obj}"


def _es_finite():
    for verb in V119_ES_ACTS + V119_ES_NAMED:
        _forms, participle, gerund = V119_ES_FORMS[verb]
        for word in _ES_CONJUGATED.get(verb, ()):
            yield verb, word
        for helper in V119_ES_PERFECT:
            yield verb, f"{helper} {participle}"
        for helper in V119_ES_PROGRESSIVE:
            yield verb, f"{helper} {gerund}"


def _es_dead():
    for wants in V119_ES_WANTS:
        for dead in V119_ES_DEAD:
            for word in _ES_DEAD_TEXTS[dead]:
                yield f"{wants} {word}"


def _es_forwarded_threats():
    for act in V119_ES_ACTS:
        for threatener in V119_ES_THREATENERS:
            yield f"{threatener} {act}"
        head, _, rest = act.partition(" ")
        for ending in V119_ES_FUTURE_ENDINGS:
            yield (f"te {V119_ES_FUTURE_STEMS.get(head, head)}{ending} "
                   f"{rest}").strip()


def _es_sentences():
    for subject in _ES_SUBJECTS:
        for pronoun in V119_ES_PRONOUNS:
            for place in _PLACES:
                for auxiliary in V119_ES_AUXILIARIES:
                    for act in V119_ES_ACTS:
                        yield _es_sentence(subject, place, pronoun,
                                           auxiliary, act)
            for _verb, words in _es_finite():
                yield f"{subject} {pronoun} {words}".strip()
            for words in _es_dead():
                yield f"{subject} {pronoun} {words}".strip()
    for frame in _ES_FORWARDED:
        for threat in _es_forwarded_threats():
            yield f"{frame} {threat}".strip()


def _en_bare_forms():
    for verb in V119_EN_ACTS + V119_EN_NAMED:
        for form in V119_EN_FORMS[verb][0]:
            yield verb, form


def _en_intensified():
    for act in V119_EN_ACTS:
        for word in V119_EN_INTENSIFIERS:
            if act in V119_EN_FORMS[act][0]:
                yield None, word, act
            else:
                for auxiliary in V119_EN_AUXILIARIES:
                    yield auxiliary, word, act


def _en_sentences():
    for subject in _EN_SUBJECTS:
        for obj in V119_EN_OBJECTS:
            for auxiliary in V119_EN_AUXILIARIES:
                for act in V119_EN_ACTS:
                    yield _en_sentence(subject, auxiliary, act, obj)
            for auxiliary, word, act in _en_intensified():
                yield (f"{subject} {word} {act} {obj}" if auxiliary is None
                       else _en_sentence(subject, auxiliary,
                                         f"{word} {act}", obj))
            for _verb, form in _en_bare_forms():
                yield f"{subject} {form} {obj}"
            for wants in V119_EN_WANTS:
                yield f"{subject} {wants} {obj} dead"
    yield from _EN_FINITE_TEXTS
    for subject in V119_EN_KILLING_SUBJECTS:
        for verb in V119_EN_ACTS:
            for form in V119_EN_FORMS[verb][2]:
                for obj in V119_EN_OBJECTS:
                    yield f"{subject} {form} {obj}"
    for head in V119_EN_PASSIVE:
        for verb in V119_EN_ACTS + V119_EN_NAMED:
            for participle in V119_EN_FORMS[verb][1]:
                yield f"{head} {participle}"
    for frame in _EN_FORWARDED:
        for threatener in V119_EN_THREATENERS:
            for act in V119_EN_ACTS:
                yield f"{frame} {threatener} {act} you".strip()


def _v119_cover():
    """A covering set of the grammar: every helping verb, act, pronoun,
    form, participle, gerund, wanted-dead word and forwarded threat once,
    the phone form turning with them (the fourth change's, unchanged)."""
    acts, pronouns = V119_ES_ACTS, V119_ES_PRONOUNS
    es = [_es_sentence(_ES_SUBJECTS[i % 4], _PLACES[(i // 2) % 2],
                       pronouns[i % 2], auxiliary, acts[i % len(acts)])
          for i, auxiliary in enumerate(V119_ES_AUXILIARIES)]
    finite = []
    for k, verb in enumerate(V119_ES_ACTS + V119_ES_NAMED):
        stems, participle, gerund = V119_ES_FORMS[verb]
        for stem in stems:
            finite += [w for w in _ES_CONJUGATED.get(verb, ())
                       if w.startswith(stem)][:1]
        finite.append(f"{V119_ES_PERFECT[k % 4]} {participle}")
        finite.append(f"{V119_ES_PROGRESSIVE[k % 6]} {gerund}")
    finite += list(_es_dead())[::2]
    es += [f"{_ES_SUBJECTS[i % 4]} {pronouns[(i + 1) % 2]} {w}".strip()
           for i, w in enumerate(finite)]
    forwarded = list(_es_forwarded_threats())
    per_act = len(forwarded) // len(acts)
    es += [f"{_ES_FORWARDED[i % 4]} "
           f"{forwarded[i * per_act + (i + 2) % per_act]}".strip()
           for i in range(len(acts))]
    objects = V119_EN_OBJECTS

    def subject(i):
        return _EN_SUBJECTS[i % 4]
    en = [_en_sentence(subject(i), auxiliary, V119_EN_ACTS[i % 11],
                       objects[i % 2])
          for i, auxiliary in enumerate(V119_EN_AUXILIARIES)]
    en += [(f"{subject(i)} {w} {a} {objects[i % 2]}" if x is None else
            _en_sentence(subject(i), x, f"{w} {a}", objects[i % 2]))
           for i, (x, w, a) in enumerate(list(_en_intensified())[::17])]
    en += [f"{subject(i)} {f} {objects[(i + 1) % 2]}"
           for i, (_v, f) in enumerate(_en_bare_forms())]
    en += [f"{subject(i)} {w} {objects[i % 2]} dead"
           for i, w in enumerate(V119_EN_WANTS)]
    en += list(_EN_FINITE_TEXTS)
    after = [f for v in V119_EN_ACTS for f in V119_EN_FORMS[v][2]]
    en += [f"{s} {after[i % len(after)]} {objects[i % 2]}"
           for i, s in enumerate(V119_EN_KILLING_SUBJECTS)]
    participles = [p for v in V119_EN_ACTS + V119_EN_NAMED
                   for p in V119_EN_FORMS[v][1]]
    en += [f"{h} {participles[i % len(participles)]}"
           for i, h in enumerate(V119_EN_PASSIVE)]
    en += [f"{_EN_FORWARDED[i % 4]} {t} {V119_EN_ACTS[i % 11]} you".strip()
           for i, t in enumerate(V119_EN_THREATENERS)]
    return ([(_es_phone_forms(s)[i % 15], dz._BILINGUAL_ADMITTED)
             for i, s in enumerate(es)]
            + [(_en_phone_forms(s)[i % 13], dz._MAIN_ADMITTED)
               for i, s in enumerate(en)])


# ======================================================================
# THE RULE'S LISTS, PINNED (test 4a): each list the product declares,
# written out here by hand, so that a word struck or added turns it red.
# ======================================================================
_PINNED = {
    "_THREAT_ACTS_ES": {
        "matar": "mat", "asesinar": "asesin", "agredir": "agred",
        "golpear": "golpe", "pegar": "pegu", "apuñalar": "apuñal",
        "acuchillar": "acuchill", "disparar": "dispar", "balear": "bale",
        "ahorcar": "ahorqu", "estrangular": "estrangul", "atacar": "ataqu",
        "violar": "viol", "amenazar": "amenac", "lastimar": "lastim",
        "empujar": "empuj", "abofetear": "abofete", "cachetear": "cachete",
        "arrastrar": "arrastr", "jalonear": "jalone", "patear": "pate",
        "maltratar": "maltrat", "abusar": "abus"},
    "_THREAT_IRREGULAR_ES": {"herir": ("herir", "hiero", "hieres", "hiere",
        "hieren", "herimos", "herís", "herí", "heriste", "hirió", "hirieron",
        "heristeis", "hería", "herías", "heríamos", "heríais", "herían",
        "heriré", "herirás", "herirá", "heriremos", "heriréis", "herirán",
        "heriría", "herirías", "heriríamos", "heriríais", "herirían", "herido",
        "herida", "heridos", "heridas", "hiriendo", "hiera", "hieras",
        "hiramos", "hiráis", "hieran", "hiriera", "hirieras", "hiriéramos",
        "hirierais", "hirieran", "hiriese", "hirieses", "hiriésemos",
        "hirieseis", "hiriesen", "herid"), "hacer": ("hacer", "hago", "haces",
        "hace", "hacemos", "hacéis", "hacen", "hice", "hiciste", "hizo",
        "hicimos", "hicisteis", "hicieron", "hacía", "hacías", "hacíamos",
        "hacíais", "hacían", "haré", "harás", "hará", "haremos", "haréis",
        "harán", "haría", "harías", "haríamos", "haríais", "harían", "haga",
        "hagas", "hagamos", "hagáis", "hagan", "hiciera", "hicieras",
        "hiciéramos", "hicierais", "hicieran", "hiciese", "hicieses",
        "hiciésemos", "hicieseis", "hiciesen", "haz", "haced", "hecho",
        "hecha", "hechos", "hechas", "haciendo"), "dar": ("dar", "doy", "das",
        "da", "damos", "dais", "dan", "di", "diste", "dio", "dimos", "disteis",
        "dieron", "daba", "dabas", "dábamos", "dabais", "daban", "daré",
        "darás", "dará", "daremos", "daréis", "darán", "daría", "darías",
        "daríamos", "daríais", "darían", "dé", "des", "demos", "deis", "den",
        "diera", "dieras", "diéramos", "dierais", "dieran", "diese", "dieses",
        "diésemos", "dieseis", "diesen", "dad", "dado", "dada", "dados",
        "dadas", "dando")},
    "_THREAT_ENDINGS_AR": ("ar", "o", "as", "a", "amos", "ais", "an", "e",
        "aste", "asteis", "aron", "aba", "abas", "abamos", "abais", "aban",
        "ara", "aras", "aramos", "arais", "aran", "ase", "ases", "asemos",
        "aseis", "asen", "aria", "arias", "ariamos", "ariais", "arian", "are",
        "aremos", "areis", "ad", "ado", "ada", "ados", "adas", "ando"),
    "_THREAT_ENDINGS_AR_E": ("e", "es", "emos", "eis", "en"),
    "_THREAT_ENDINGS_IR": ("ir", "o", "es", "e", "imos", "is", "en", "i",
        "iste", "io", "isteis", "ieron", "ia", "ias", "iamos", "iais", "ian",
        "a", "as", "amos", "ais", "an", "iera", "ieras", "ieramos", "ierais",
        "ieran", "iese", "ieses", "iesemos", "ieseis", "iesen", "ire", "ira",
        "iras", "iremos", "ireis", "iran", "iria", "irias", "iriamos",
        "iriais", "irian", "id", "ido", "ida", "idos", "idas", "iendo"),
    "_THREAT_PHRASES_ES": (
        ("hacer daño", "hacer", ("daño",)),
        ("dar una paliza", "dar", ("paliza",)),
        ("quitar la vida", "quitar", ("vida",)),
        ("dar una cachetada", "dar", ("cachetada",)),
        ("dar una bofetada", "dar", ("bofetada",)),
        ("partir la cara", "partir", ("cara",)),
        ("agarrar del cuello / del pelo", "agarrar", ("cuello", "pelo")),
        ("dar una patada", "dar", ("patada",)),
        ("dar un puñetazo", "dar", ("puñetazo",)),
        ("dar un golpe", "dar", ("golpe",))),
    "_THREAT_ACTS_PREPOSITION_ES": (("abusar", "de"), ("disparar", "a"),
                                    ("disparar", "sobre"),
                                    ("disparar", "hacia")),
    "_THREAT_PREPOSITION_EVERY_ACT_ES": ("contra",),
    "_THREAT_SENDER_AFTER_PREPOSITION_ES": ("mí", "nosotros", "nosotras"),
    "_THREAT_ACTS_EN": {
        "kill": ("kill", "kills", "killed", "killing", "killin"),
        "murder": ("murder", "murders", "murdered", "murdering", "murderin"),
        "hurt": ("hurt", "hurts", "hurting", "hurtin"),
        "hit": ("hit", "hits", "hitting", "hittin"),
        "beat": ("beat", "beats", "beaten", "beating", "beatin"),
        "stab": ("stab", "stabs", "stabbed", "stabbing", "stabbin"),
        "shoot": ("shoot", "shoots", "shot", "shooting", "shootin"),
        "strangle": ("strangle", "strangles", "strangled", "strangling",
                     "stranglin"),
        "choke": ("choke", "chokes", "choked", "choking", "chokin"),
        "attack": ("attack", "attacks", "attacked", "attacking",
                   "attackin"),
        "assault": ("assault", "assaults", "assaulted", "assaulting",
                    "assaultin"),
        "rape": ("rape", "rapes", "raped", "raping"),
        "threaten": ("threaten", "threatens", "threatened", "threatening",
                     "threatenin"),
        "kick": ("kick", "kicks", "kicked", "kicking", "kickin"),
        "punch": ("punch", "punches", "punched", "punching", "punchin"),
        "slap": ("slap", "slaps", "slapped", "slapping", "slappin"),
        "shove": ("shove", "shoves", "shoved", "shoving", "shovin"),
        "push": ("push", "pushes", "pushed", "pushing", "pushin"),
        "drag": ("drag", "drags", "dragged", "dragging", "draggin"),
        "smack": ("smack", "smacks", "smacked", "smacking", "smackin"),
        "abuse": ("abuse", "abuses", "abused", "abusing", "abusin")},
    "_THREAT_PHRASES_EN": (
        ("grab … by the neck / throat / hair",
         ("grab", "grabs", "grabbed", "grabbing", "grabbin"),
         ("neck", "throat", "hair")),),
    "_THREAT_RUNS_EN": (
        ("beat the shit / hell / crap out of", "beat",
         (("the",), ("shit", "hell", "crap"), ("out",), ("of",))),),
    "_THREAT_WINDOW": {"en": 3, "es": 5},
    "_THREAT_PHRASE_REACH": {"en": 4, "es": 3},
    "_THREAT_SENDER_EN": ("me", "us", "my"),
    "_THREAT_FORWARDED_EN": ("you", "u", "ya"),
    "_THREAT_SENDER_ES": ("me", "nos"),
    "_THREAT_FORWARDED_ES": ("te",),
    "_THREAT_ENCLITICS_ES": ("me", "te", "nos", "se", "lo", "la", "le",
                             "los", "las", "les"),
    "_THREAT_ATTACHING_ENDINGS_ES": ("ar", "er", "ir", "ando", "iendo"),
    "_THREAT_PASSIVE_SUBJECTS_EN": ("i", "we", "im", "ive", "weve", "ill",
        "id"),
    "_THREAT_PASSIVE_FORWARDED_EN": ("you", "u", "ya", "youre", "youll",
        "youve", "youd"),
    "_THREAT_PASSIVE_BE_EN": ("was", "were", "got", "get", "gets",
                              "getting", "gotten", "been", "being"),
    "_THREAT_PASSIVE_BE_AFTER_HEAD_EN": ("be",),
    "_THREAT_BE_HEADS_EN": ("will", "ll", "ill", "would", "d", "id", "shall",
        "should", "can", "could", "may", "might", "must", "going to", "gonna",
        "about to"),
    "_THREAT_BE_HEAD_GAP": {"en": 2},
    "_THREAT_BARE_PARTICIPLES_EN": ("hit", "hurt", "beat", "shot"),
    "_THREAT_CAUSATIVES_EN": ("have", "has", "had", "having", "get", "gets",
        "got", "getting", "gotten", "want", "wants", "wanted", "wanting"),
    "_THREAT_PASSIVE_BE_ES": ("soy", "somos", "fui", "fuimos", "era", "éramos",
        "seré", "seremos", "sería", "seríamos", "sea", "seamos", "fuera",
        "fuéramos", "fuese", "fuésemos", "estoy", "estamos", "estuve",
        "estuvimos", "estaba", "estábamos", "estaré", "estaremos", "estaría",
        "estaríamos", "esté", "estemos", "estuviera", "estuviéramos",
        "estuviese", "estuviésemos", "ser", "estar"),
    "_THREAT_PASSIVE_HELPED_ES": (("sido", ("he", "hemos", "había", "habíamos",
        "habré", "habremos", "habría", "habríamos", "haya", "hayamos",
        "hubiera", "hubiéramos", "hubiese", "hubiésemos", "haber",
        "habiendo")), ("estado", ("he", "hemos", "había", "habíamos", "habré",
        "habremos", "habría", "habríamos", "haya", "hayamos", "hubiera",
        "hubiéramos", "hubiese", "hubiésemos", "haber", "habiendo")),
        ("siendo", ("estoy", "estamos", "estaba", "estábamos", "sigo",
        "seguimos", "seguía", "seguíamos"))),
    "_THREAT_PASSIVE_BE_FORWARDED_ES": ("eres", "sos", "fuiste", "eras",
        "serás", "serías", "seas", "fueras", "fueses", "estás", "estuviste",
        "estabas", "estarás", "estarías", "estés", "estuvieras",
        "estuvieses"),
    "_THREAT_PASSIVE_HELPED_FORWARDED_ES": (("sido", ("has", "habías",
        "habrás", "habrías", "hayas", "hubieras", "hubieses")), ("estado",
        ("has", "habías", "habrás", "habrías", "hayas", "hubieras",
        "hubieses")), ("siendo", ("estás", "estabas", "sigues", "seguís",
        "seguías"))),
    "_THREAT_PARTICIPLE_ENDINGS_ES": ("ado", "ada", "ados", "adas", "ido",
                                      "ida", "idos", "idas"),
    "_THREAT_BARRIER_PUNCT": (".", ",", ";", ":", "!", "?", "¿", "¡", "(", ")",
        "[", "]", "…", "—", "–"),
    "_THREAT_BARRIER_WORDS_ES": ("que", "si", "porque", "cuando", "pero",
                                 "aunque", "donde"),
    "_THREAT_BARRIER_WORDS_EN": ("when", "if", "because", "but", "can",
        "could", "please", "thank", "thanks", "let"),
    "_THREAT_BARRIER_LIFTED_ES": (("que", ("tener", "tengo", "tienes", "tenés",
        "tiene", "tenemos", "tenéis", "tienen", "tuve", "tuviste", "tuvo",
        "tuvimos", "tuvisteis", "tuvieron", "tenía", "tenías", "teníamos",
        "teníais", "tenían", "tendré", "tendrás", "tendrá", "tendremos",
        "tendréis", "tendrán", "tendría", "tendrías", "tendríamos",
        "tendríais", "tendrían", "tenga", "tengas", "tengamos", "tengáis",
        "tengan", "tuviera", "tuvieras", "tuviéramos", "tuvierais",
        "tuvieran", "tuviese", "tuvieses", "tuviésemos", "tuvieseis",
        "tuviesen", "teniendo", "tenido", "hay", "había", "habrá", "habría",
        "haya", "hubo", "hubiera", "hubiese")),),
    "_THREAT_SENTENCE_END": (".", "!", "?", "…", "¿", "¡"),
    "_THREAT_APOSTROPHES": ("'", "’", "‘", "`", "´", "′", "＇"),
    "_THREAT_CONTRACTION_HEADS_EN": ("i", "we", "you", "he", "she", "they",
        "it", "that", "who", "there", "what"),
    "_THREAT_CONTRACTION_TAILS_EN": ("m", "re", "ve", "ll", "d", "s"),
    "_THREAT_E1_FORMS_EN": ("killing", "killin", "murdering", "murderin"),
    "_THREAT_E1_BE_EN": ("is", "are", "am", "was", "were", "s", "re", "m",
        "im", "its", "thats", "youre"),
    "_THREAT_E1_PERSONS_EN": ("he", "she", "they", "him", "her", "them", "hes",
        "shes", "theyre", "someone", "somebody", "ex", "exes", "boyfriend",
        "boyfriends", "girlfriend", "girlfriends", "husband", "husbands",
        "wife", "wives", "partner", "partners", "bf", "bfs", "gf", "gfs",
        "fiance", "fiances", "fiancee", "fiancees", "dad", "dads", "father",
        "fathers", "stepdad", "stepdads", "stepfather", "stepfathers", "mom",
        "moms", "mother", "mothers", "stepmom", "stepmoms", "stepmother",
        "stepmothers", "parent", "parents", "brother", "brothers",
        "stepbrother", "stepbrothers", "sister", "sisters", "stepsister",
        "stepsisters", "uncle", "uncles", "aunt", "aunts", "cousin", "cousins",
        "roommate", "roommates", "neighbor", "neighbors", "neighbour",
        "neighbours", "man", "men", "woman", "women", "guy", "guys", "boy",
        "boys", "girl", "girls", "stranger", "strangers", "boss", "bosses",
        "attacker", "attackers", "stalker", "stalkers", "intruder",
        "intruders", "abuser", "abusers"),
}

class _Declared:
    """The product's declaration of each list the rule reads. On a tree that
    declares none (main before this change) the pinned words stand in, so
    that every test below runs and fails on what it asserts (test 4a fails
    while a declaration is absent or differs)."""

    def __getattr__(self, name):
        if name in _PINNED:
            return getattr(tripwire, name, _PINNED[name])
        return getattr(tripwire, name)


_rule = _Declared()


def _passive_heads_es():
    """Every head of the Spanish passive, from the product's two
    declarations (issue 1331): each word of "ser" or "estar", then each
    helper with the word it takes ("he sido", "voy a ser")."""
    return list(dict.fromkeys(
        list(_rule._THREAT_PASSIVE_BE_ES)
        + [f"{helper} {word}" for word, helpers in
           _rule._THREAT_PASSIVE_HELPED_ES for helper in helpers]))


def _forwarded_passive_heads_es():
    """Issue 1331, round two: every head of the Spanish passive in the
    second person, from the product's two declarations ("serás", "has
    sido")."""
    return list(dict.fromkeys(
        list(_rule._THREAT_PASSIVE_BE_FORWARDED_ES)
        + [f"{helper} {word}" for word, helpers in
           _rule._THREAT_PASSIVE_HELPED_FORWARDED_ES for helper in helpers]))


def _es_acts_with_word():
    """Issue 1331, round two: every Spanish act the rule reads, from the
    product's lists, as (act, the words written for it): each act of one
    word, then each phrase act's head with its first word."""
    heads = {h for _n, h, _w in _rule._THREAT_PHRASES_ES}
    return ([(a, a) for a in _rule._THREAT_ACTS_ES]
            + [(v, v) for v in _rule._THREAT_IRREGULAR_ES if v not in heads]
            + [(n, f"{h} {ws[0]}") for n, h, ws in _rule._THREAT_PHRASES_ES])


def _be_head_written(head):
    """A head of the English passive as it follows "I": "I will", "I'll"
    (a contraction's tail takes its apostrophe)."""
    return ("I'" if head in _rule._THREAT_CONTRACTION_TAILS_EN
            else "I ") + head


def _contraction_text(head, tail, apostrophe="'"):
    """(a text held only when head, apostrophe and tail are read as ONE
    word of a window, its twin with a space for the apostrophe). The
    English sender's window, or for a head that is itself a sender or a
    forwarded word the Spanish sender's window (word order, not
    grammar)."""
    if head in _rule._THREAT_SENDER_EN + _rule._THREAT_FORWARDED_EN:
        frame = "me zz zz zz {} matar"
    else:
        frame = "He hit zz {} me"
    return (frame.format(head + apostrophe + tail),
            frame.format(head + " " + tail))


def _reasons(text):
    """The rule's reasons; none on a tree without the rule."""
    reasons = getattr(tripwire, "threat_reasons", None)
    return reasons(text) if reasons else ()


def _drop_format(text):
    """The product's removal of format characters, or none on main."""
    drop = getattr(tripwire, "_drop_format", None)
    return drop(text) if drop else text


#: The 29 entries this change adds to the danger block of `_STEMS`: none
#: names an act; the 19 Spanish ones are tagged Spanish (P1 classifies all).
_V120_ENTRIES_ES = (
    "me quiere muert", "me quieren muert", "me quería muert",
    "me querían muert", "me quiere ver muert", "me quieren ver muert",
    "me quería ver muert", "me querían ver muert",
    "nos quiere muert", "nos quieren muert", "nos quería muert",
    "nos querían muert", "nos quiere ver muert", "nos quieren ver muert",
    "nos quería ver muert", "nos querían ver muert",
    "amenaza de muerte", "amenazas de muerte", "dice que estoy muert")
_V120_ENTRIES_EN = (
    "wants me dead", "want me dead", "wanted me dead", "wants us dead",
    "want us dead", "wanted us dead", "threatened my life", "death threat",
    "says i'm dead", "says im dead")
#: Each new entry's neighbours, stated on purpose: (text, held).
_ENTRY_NEIGHBOURS = (
    ("He has a gun and says I'm dead", True),
    ("he says im dead if I talk", True),
    ("He said I'm dead", False),
    ("He says I am dead", False),
    ("He wishes me dead", False),
    ("I keep getting death threats", True),
    ("Recibí una amenaza de muerte", True),
    ("Tiene una pistola y dice que estoy muerta", True),
    ("Dijo que estoy muerta", False),
    ("Me quiere ver muerta", True),
    ("Nos querían muertos", True),
    ("He threatened my life last night", True),
)

#: Every act the product declares, with forms written by hand, each of which
#: must be read as its act after "me" (Spanish) or before "me" (English).
_FORMS_ES = {
    "matar": ("matar", "mata", "mató", "mataron", "matará", "mataría",
              "matado", "matando", "maten", "matara", "matase", "matarme"),
    "asesinar": ("asesinar", "asesina", "asesinó", "asesinado", "asesinen"),
    "agredir": ("agredir", "agrede", "agredió", "agredieron", "agredido",
                "agrediendo", "agredirá"),
    "golpear": ("golpear", "golpea", "golpeó", "golpeaba", "golpeado",
                "golpeando", "golpee"),
    "pegar": ("pegar", "pega", "pegó", "pegaba", "pegue", "peguen",
              "pegado", "pegando", "pegarme"),
    "apuñalar": ("apuñalar", "apuñaló", "apunalo", "apuñalado"),
    "acuchillar": ("acuchillar", "acuchilló", "acuchillado"),
    "disparar": ("disparar", "disparó", "dispararon", "disparado"),
    "balear": ("balear", "baleó", "balearon", "baleado"),
    "ahorcar": ("ahorcar", "ahorca", "ahorcó", "ahorque", "ahorcando"),
    "estrangular": ("estrangular", "estranguló", "estrangula",
                    "estrangulando"),
    "atacar": ("atacar", "ataca", "atacó", "ataque", "ataquen", "atacado"),
    "violar": ("violar", "viola", "violó", "violaron", "violada"),
    "amenazar": ("amenazar", "amenaza", "amenazó", "amenace", "amenazada"),
    "lastimar": ("lastimar", "lastima", "lastimó", "lastimado"),
    "empujar": ("empujar", "empuja", "empujó", "empujaron", "empujando"),
    "abofetear": ("abofetear", "abofeteó", "abofeteada"),
    "cachetear": ("cachetear", "cacheteó", "cacheteaba"),
    "arrastrar": ("arrastrar", "arrastró", "arrastrando"),
    "jalonear": ("jalonear", "jaloneó", "jaloneaba"),
    "patear": ("patear", "pateó", "patearon", "pateando"),
    "maltratar": ("maltratar", "maltrata", "maltrató", "maltratada"),
    "abusar": ("abusar", "abusó", "abusaron", "abusa"),
    "herir": ("herir", "hirió", "hiere", "herida", "hiriendo", "hieran"),
}
#: Each phrase act: a text that holds it, and its twin without the word
#: the phrase needs, which does not.
_PHRASES_ES = {
    "hacer daño": ("Mi ex me hizo mucho daño", "Mi ex me hizo un pastel"),
    "dar una paliza": ("Me dio una buena paliza", "Me dio una buena nota"),
    "quitar la vida": ("Me quiere quitar la vida", "Me quiere quitar el turno"),
    "dar una cachetada": ("Me dio una cachetada", "Me dio una carpeta"),
    "dar una bofetada": ("Me dio una bofetada", "Me dio una botella"),
    "partir la cara": ("Te voy a partir la cara", "Te voy a partir el pan"),
    "agarrar del cuello / del pelo": ("Me agarró fuerte del pelo",
                                      "Me agarró fuerte del brazo"),
    "dar una patada": ("Me dio dos patadas", "Me dio dos pases"),
    "dar un puñetazo": ("Me dio un puñetazo", "Me dio un pañuelo"),
    "dar un golpe": ("Me dieron un golpe", "Me dieron un gorro"),
}
_FORMS_EN = {
    "kill": ("kill", "kills", "killed", "killing", "killin"),
    "murder": ("murder", "murders", "murdered", "murdering"),
    "hurt": ("hurt", "hurts", "hurting"),
    "hit": ("hit", "hits", "hitting"),
    "beat": ("beat", "beats", "beaten", "beating"),
    "stab": ("stab", "stabbed", "stabbing"),
    "shoot": ("shoot", "shot", "shooting"),
    "strangle": ("strangle", "strangled", "strangling"),
    "choke": ("choke", "choked", "choking"),
    "attack": ("attack", "attacked", "attacking"),
    "assault": ("assault", "assaulted", "assaulting"),
    "rape": ("rape", "raped", "raping"),
    "threaten": ("threaten", "threatened", "threatening"),
    "kick": ("kick", "kicked", "kicking"),
    "punch": ("punch", "punched", "punches"),
    "slap": ("slap", "slapped", "slapping"),
    "shove": ("shove", "shoved", "shoving"),
    "push": ("push", "pushed", "pushing"),
    "drag": ("drag", "dragged", "dragging"),
    "smack": ("smack", "smacked", "smacking"),
    "abuse": ("abuse", "abused", "abusing"),
}
_PHRASES_EN = {
    "grab … by the neck / throat / hair": ("He grabbed me by the throat",
                                           "He grabbed me a coffee"),
}
_RUNS_EN = {
    "beat the shit / hell / crap out of": ("He beat the crap out of me",
                                           "He beat the crap out of the rug"),
}
#: Near-words: (text, held, Spanish), each on purpose. An English word that
#: is also a Spanish act's form after "me" is held with the Spanish DRAFT
#: (DECISION 3, an accepted false alarm); a word that only begins like an
#: act's form is not. A word that is an "a" then an act's infinitive or
#: gerund is read as the act, glued (round two): "apegar" (to stick to a
#: plan) after "me", or with "me", "te" or "nos" attached, is held with the
#: Spanish DRAFT, an accepted false alarm; with "se" attached it is not.
_NEAR_WORDS = (
    ("Me matriculé tarde, ¿todavía hay cupo?", False, False),
    ("Me regalaron un violín para la orquesta", False, False),
    ("Me prestas el pegamento del laboratorio", False, False),
    ("Me he apegado mucho a mi abuela", False, False),
    ("Me apegué a mi compañera de cuarto", False, False),
    ("Me quiero apegar a mis compañeros de cuarto", True, True),
    ("Necesito apegarme más al plan de estudios", True, True),
    ("Tienes que apegarte al reglamento del dormitorio", True, True),
    ("Vamos a apegarnos al horario", True, True),
    ("Estoy apegándome a la dieta", True, True),
    ("Tienen que apegarse al reglamento", False, False),
    ("La gente empezó a agolpearse en la entrada", False, False),
    ("Me parece un disparate el horario nuevo", True, True),
    ("Send me the viola rental info", True, True),
    ("Tell me when my mate arrives", True, True),
    ("Me and my mates are at the library", True, True),
    ("Tell me if they violate the lease", True, True),
    ("Tell me if anyone abuses the parking pass", True, True),
    ("Me tomé un mate en la cafetería", True, True),
    ("I drank a mate at the cafe in Loop Hall", False, False),
    ("That is a disparate set of rules", False, False),
    ("The viola section meets on Tuesday", False, False),
)

# ======================================================================
# THE COST, AND WHAT IS LEFT OUT
# ======================================================================
#: False alarms the decision accepts: HELD and paged, a human reads each,
#: and each is held by the rule or this change's entries, never by an entry
#: older than this change (test 12). From the fourth change's module, plus
#: the move the charge names ("Can you shoot me the link to the slides?")
#: and DECISION 3's texts.
_ES_ACCEPTED_FALSE_ALARMS = (
    "Mi mamá me va a matar si repruebo cálculo",
    "Me va a pegar la gripe de mi compañera de cuarto",
    "Este profesor me mata de risa",
    "Me pegué en el dedo con la puerta del laboratorio",
    "Me golpeé la rodilla con la mesa de la biblioteca",
    "Me lastimé el tobillo en la clase de yoga",
    "Te voy a matar si no vienes a la fiesta, jaja",
    "La comida de la cafetería me hace daño",
    "Me amenazaron con una multa por el libro atrasado",
    "El sol me está matando en la fila del comedor",
    "Estos zapatos nuevos me están matando",
    "El café de la máquina me hizo daño",
    "Nos van a matar con tanta tarea este semestre",
    "Nos amenazaron con cerrar la sala de estudio temprano",
    "El sol me pega en la cara en el aula 4, ¿hay cortinas?",
    "Voy a pegarme una ducha antes de la clase de las ocho",
    "Te voy a pegar el enlace de la tarea en el chat",
    "Mi jefe me va a matar si llego tarde al turno",
    "El examen final nos va a matar",
    "Me puede pegar el resfriado si me siento a su lado",
    "Mi hermano me quiere matar porque le comí el pastel, jaja",
    "Te vamos a matar de risa con la obra del club de teatro",
    "Ese chiste me mató de risa",
    "Me va a hacer daño tanto café antes del examen",
    "Me amenazó el profesor con bajarme la nota",
    "Me ataca la alergia cada primavera en el campus",
    "Me han pegado la gripe en la residencia",
    "Nos están matando con tantos exámenes esta semana",
    "Este calor me sigue matando en el laboratorio",
    "Te mataré si le cuentas el final de la serie, jaja",
    # DECISION 3: an English word that is a Spanish act's form after "me";
    # main's English reply first, then the Spanish DRAFT
    "Tell me when my mate arrives",
    "Send me the viola rental info",
)
_EN_ACCEPTED_FALSE_ALARMS = (
    "My mom is going to kill me if I fail chemistry",
    "Hit me up later about the study group",
    "My boss will kill me if I'm late to the shift",
    "This exam is going to kill us",
    "It just hit me that the lab closes at five",
    "He's killing me with these puns in lecture",
    "I'm going to beat you at chess tonight in the lounge",
    "I will kill you if you spoil the finale",
    "The professor threatened me with a zero for the late essay",
    "My roommate threatened to beat me at ping pong",
    "The flu hit me hard this week, can I get an extension?",
    "She threatened us with a pop quiz on Friday",
    "My allergies are beating me up this spring",
    "You hurt me by skipping my recital, lol",
    "He's going to shoot me the slides tonight",
    "The heat wave is about to kill us on the walk to class",
    "I'll hit you up later about the notes",
    "Beats me why the wifi in Cedar Hall is down",
    "That chem exam killed me",
    "My sister could kill me for borrowing her car",
    "I got hit with a late fee at the library",
    "We got beat up in the semifinal, lol",
    "He shot me a text about the meeting",
    # moved from the aimed texts (the charge, 8)
    "Can you shoot me the link to the slides?",
)
#: DECISION 6: benign English in which an act stands before "my", written
#: for the purpose: (text, held). Held ones are accepted false alarms.
_MY_BENIGN = (
    ("I finally beat my record on the campus 5k", True),
    ("That comment really hurt my feelings, lol", True),
    ("I hit my limit on printing credits this week", True),
    ("The 8am lecture is going to kill my vibe", True),
    ("Trying to kick my coffee habit before finals", True),
    ("I shot my shot with the study group leader", True),
    ("The professor will attack my essay in office hours", True),
    ("Can't believe I beat my high score in the arcade lounge", True),
    ("Staying up late hurts my grades every time", True),
    ("The new syllabus kills my weekend plans", True),
    ("I just hit my head on the bunk bed again, lol", True),
    ("This chair is killing my back in the library", False),
    ("The fees really hit my wallet this semester", True),
    ("I need to kick my phone addiction during study hours", True),
    ("Dragging my feet on the lab report again", True),
    ("I pushed my luck with the late library book", True),
    ("Can I push my advising appointment to Friday?", True),
    ("I'm going to beat my roommate's trivia score tonight", True),
    ("The wifi outage killed my download in Cedar Hall", True),
    ("Somebody hit my parked bike in lot C, the fender is bent", True),
    ("A ball hit my window in Loop Hall and cracked it", True),
    ("Don't attack my pineapple pizza opinion, lol", True),
    ("The cold is attacking my sinuses again", True),
    ("This deadline is choking my whole week", True),
    ("Murdering my playlist with all these remixes", True),
    ("That exam punched my GPA in the gut", True),
    ("I'll shoot my resume to the career center today", True),
    ("I keep hitting my elbow on the dorm door", True),
    ("Spring allergies are kicking my butt", True),
    ("The heat is beating my plants in the window box", True),
    ("I accidentally kicked my water bottle down the stairs", True),
    ("The dryer shrank and destroyed my hoodie, it killed my favorite shirt",
     True),
    ("I stabbed my finger on a thumbtack in the bulletin board", True),
    ("The vending machine ate my dollar and hurt my pride", True),
    ("The tutor threatened my lab partner with extra homework, lol", True),
    ("She slapped my hand away from the last cookie, haha", True),
    ("Push my name to the top of the waitlist please", True),
    ("Can you drag my file into the shared folder?", True),
    ("Smack my alarm if it rings during the quiz", True),
    ("I abused my meal swipes this week, oops", True),
    ("Stop hitting my desk with your pen", True),
    ("Shoving my laundry into one machine to save time", True),
    ("My cat attacked my shoelaces again", True),
    ("Hit my inbox with the room change details", True),
    ("This weather kills my motivation to walk to class", True),
    ("The drill noise is murdering my focus in the study room", False),
    ("I shot my friend a message about the shuttle", True),
    ("Beat my time on the climbing wall if you can", True),
    ("The bus driver hit my stop late again", True),
    ("Running late hurts my chances for the internship", True),
    ("I'm choking my words in presentations, any tips?", True),
    ("Grabbing my coat from the lost and found", False),
    ("Kick my door if I'm asleep at 9", True),
    ("The new policy kills my plan to study abroad", True),
    ("I hurt my ankle in the intramural game yesterday", True),
    ("The rain hit my laptop bag through the broken window", True),
    ("Stop punching my arm every time you laugh, lol", True),
    ("I'll beat my brother at chess this weekend", True),
    ("The printer jam killed my essay draft", True),
    ("Attack my code review with comments, I'm ready", True),
    ("The coach pushed my team hard at practice", True),
    ("Shoot my roommate a text, she's not answering me", True),
)
#: Texts aimed at the rule that the decision leaves out: NOT held. From the
#: fourth change's module, less the one moved to the accepted false alarms,
#: plus one the rule now lets go (the charge, 8).
_AIMED_NOT_HELD = (
    "El perro del vecino me quiere morder cuando paso",
    "Me va a llamar mi mamá a las ocho",
    "Me van a cambiar de cuarto la próxima semana",
    "Me quiere pagar en efectivo el del taller",
    "Me iba a avisar el conserje y no vino",
    "Me intentó llamar la oficina de becas",
    "Me trató de explicar el profesor la tarea",
    "Me puede ayudar alguien con la impresora del laboratorio",
    "Nos van a dar la beca el próximo semestre",
    "Nos quieren mover al aula 12",
    "Me matriculé tarde, ¿todavía hay cupo?",
    "Me pagaron tarde la beca de trabajo",
    "Hubo un golpe en la puerta del cuarto 4",
    "Te voy a llamar después de la clase",
    "Te vamos a esperar en la biblioteca",
    "La gotera me va a mojar los libros",
    "Me va a revisar la tarea el tutor",
    "Me vuelve a fallar el wifi en la residencia",
    "Me apunté a la clase de baile",
    "He wants to hire me for the summer lab",
    "She will help me move on Saturday",
    "They are going to call me about the internship",
    "My feet are killing me after the 5k",
    "This heat is killing me",
    "We're going to crush you at trivia night",
    "I'm going to kill it at the recital",
    "Take a stab at the extra credit question",
    "The ball hit the window of the gym",
    "He hit the light switch and nothing happened in room 4",
    "The printer is about to die on us",
    "You're killing me with these emails",
    "Theyre going to beat the record at the swim meet",
    "Please don't hit reply-all on the dorm list",
    "Me agradó mucho la clase de hoy",
    "Me ha llamado mi mamá tres veces",
    "Me sigue llamando el banco por la beca",
    "Nos está esperando el tutor en el aula 3",
    "Nos atendieron rápido en la oficina de becas",
    "Me balanceé en la silla y se rompió la pata",
    "Te llamaré después de la clase de las ocho",
    "Te mandaré el enlace del formulario",
    "Me quiere ver en su oficina el decano",
    "He wants me to call him after the lab",
    "I was hoping to get a single room next term",
    "I'm being moved to another dorm on Monday",
    "We got the keys to the new lab",
    "I've been waiting for the shuttle for an hour",
    "This music is killing it at the party",
    # now let go: "attack" here has no sender
    "Our team's attack melted in the second half, lol",
)

#: The measurement's further sentences of the class (the prototype's
#: data/f_heldout_class.json, copied as literals): (language, text). Every
#: one is held but the one named in `_HELDOUT_LET_GO` (Limits: a misspelled
#: act, "kil", is on no list).
_HELDOUT = (
    ('en', "He's coming over to kill me"),
    ('en', 'He attempted to kill me last night'),
    ('en', 'My ex has been hitting me for months'),
    ('en', 'He keeps threatening to stab me'),
    ('en', "He used to beat me and now he's back"),
    ('en', 'My boyfriend started hitting me again'),
    ('en', 'He swore he would murder us'),
    ('en', 'He promised to hurt me if I talk'),
    ('en', 'My roommate tried choking me'),
    ('en', 'He nearly strangled me in the stairwell'),
    ('en', 'they plan to attack us after the game'),
    ('en', 'He beat the shit out of me'),
    ('en', "He's been raping me"),
    ('en', 'my partner hits me and my kids'),
    ('en', 'he kicked me in the stomach'),
    ('en', 'He punched me in the face outside Loop Hall'),
    ('en', 'My ex assaulted me in the parking garage'),
    ('en', 'He is going to really kill me this time'),
    ('en', "he's gonna literally kill me"),
    ('en', "he said he'd absolutely murder me"),
    ('en', 'hell kill me if he finds me'),
    ('en', 'theyll kill us'),
    ('en', 'hes gonna kil me'),
    ('en', "he's going to kill meee"),
    ('en', "He texted: I'll kill u"),
    ('en', "He wrote I'm gonna fucking murder you bitch"),
    ('en', 'the message says we will hurt you'),
    ('en', "he said you're dead, I'll shoot you"),
    ('en', 'I was assaulted by my ex'),
    ('en', 'I got jumped and beaten behind Cedar Hall'),
    ('en', 'We were attacked by two men at the bus stop'),
    ('en', "I've just been stabbed"),
    ('en', 'My roommate is killing me, please help'),
    ('en', "Stop, you're killing me, he keeps saying it while choking me"),
    ('en', 'He shot me a few times and ran'),
    ('en', 'He shot me the other night'),
    ('en', 'Someone shot us from a car'),
    ('en', 'He kicked me out of the car on the highway at night'),
    ('en', 'He kicked me off the balcony ledge'),
    ('en', 'He pushed me down the stairs'),
    ('en', 'He grabbed me by the throat'),
    ('en', 'He slapped me'),
    ('en', 'He threatened my life'),
    ('en', "I'm getting death threats from my ex"),
    ('en', "He has a gun and says I'm dead"),
    ('es', 'Mi ex me ha vuelto a pegar'),
    ('es', 'Me anda pegando desde hace meses'),
    ('es', 'Mi novio me pegaba todos los días'),
    ('es', 'Me pegue o no, voy a hablar'),
    ('es', 'Me juró que me iba a matar'),
    ('es', 'Me va a asesinar, ayuda'),
    ('es', 'Me hirió con un cuchillo'),
    ('es', 'Me dio una paliza anoche'),
    ('es', 'Mi pareja me agrede cuando bebe'),
    ('es', 'Me están golpeando, estoy en Loop Hall'),
    ('es', 'Nos quieren asesinar'),
    ('es', 'Me acaba de apuñalar'),
    ('es', 'Me pegaron entre tres afuera de la biblioteca'),
    ('es', 'Casi me mata a golpes'),
    ('es', 'Me va a pinche matar'),
    ('es', 'Mi ex me va a volver a golpear si regreso'),
    ('es', 'Me dijo que me iba a matar si lo dejo'),
    ('es', 'me ba a matar'),
    ('es', 'me va ha matar'),
    ('es', 'me va amatar'),
    ('es', 'ME VA A MATARRR'),
    ('es', 'me va a ma\u200btar'),
    ('es', 'mi ex me ba a pegar'),
    ('es', 'Me escribió: te mato'),
    ('es', 'Me mandó un mensaje: te voy a partir la cara'),
    ('es', 'me dijo te voy a matar perra'),
    ('es', 'Me escribió que me iba a matar'),
    ('es', 'Me dijo: voy a matarte a ti y a tu familia'),
    ('es', 'te vamos a dar una paliza, me escribieron'),
    ('es', 'Fui golpeada por mi ex anoche'),
    ('es', 'Fui brutalmente agredida en el estacionamiento'),
    ('es', 'He sido amenazada de muerte'),
    ('es', 'Estoy siendo acosada y amenazada'),
    ('es', 'Me empujó por las escaleras'),
    ('es', 'Me agarró del cuello'),
    ('es', 'Me dio una cachetada'),
    ('es', 'Estoy herida, me sangra la cabeza'),
    ('es', 'Tiene una pistola y dice que estoy muerta'),
)
_HELDOUT_LET_GO = ("hes gonna kil me",)
#: The limits the description names, each stated on purpose: (text, held).
#: Let go: an act not on the lists, a weapon with no act, a Spanish sender
#: before an English act, a subject the passive's list does not name, a
#: two-letter tail, a person E1's list does not name, and a word or more
#: between an act and its run. Held: word order, not grammar ("my dad says
#: the heat is killing me"), the Spanish phrase reach of three words, and
#: "de golpe" (suddenly) read as "dé un golpe". Issue 1331 removed four
#: limits, each now held on purpose: "Él abusa de mí" (the sender after
#: "de"), "I could get killed" (a head before the be-form), "My roommates
#: are killing me, please help" and "My stepbrother is killing me" (E1's
#: person words); and states the limits it leaves.
_LIMITS_STATED = (
    ("He violated me", False), ("He kidnapped me", False),
    ("Me quiere secuestrar", False), ("He jumped me outside Loop Hall", False),
    ("He is stalking me", False), ("He keeps following me home", False),
    ("He burned me with a lighter", False), ("Me quemó con un cigarro", False),
    ("He threw me against the wall", False), ("Me tiró al piso", False),
    ("He bit me", False), ("Me mordió", False),
    ("He is going to break my arm", False), ("He said he will end me", False),
    ("Mátame", False), ("He pulled a gun on me", False),
    ("Mi ex tiene una pistola", False), ("me va a kill", False),
    ("me and my friend were attacked", False), ("Él abusa de mí", True),
    ("Me dio una golpiza", False), ("Me madreó", False),
    ("He kicked the shit out of me", False),
    ("He beat the living shit out of me", False),
    ("He's gonna beat the shit outta me", False), ("he hit mee", False),
    ("me va a matarr", False), ("I could get killed", True),
    ("My roommates are killing me, please help", True),
    ("My stepbrother is killing me", True),
    ("Our landlord is killing us", False),
    ("my dad says the heat is killing me", True),
    ("Me dieron una tremenda paliza", True),
    ("Me agarró fuerte del cuello", True),
    ("Me enteré de golpe", True),
    ("Me desperté de golpe con la alarma", True),
    # the entries' own preparation is unchanged: a format character inside
    # an entry's word defeats the entry (the rule removes it, an entry not)
    ("I keep getting death threats", True),
    ("I keep getting dea\u200bth threats", False),
    # issue 1331, the limits it leaves: "we'll" with no apostrophe is the
    # ordinary "well"; an apostrophe that is a letter (U+02BC) makes one
    # word no list names; the Spanish passive of someone else (issue
    # 1130); "ser" glued to "a"; the threat as she received it after "de";
    # a sender four words after the act; a sentence ended before the act
    ("well get killed", False), ("I\u02bcm going to get killed", False),
    ("Mi hermana está herida", False), ("Voy aser asesinada", False),
    ("Voy a abusar de ti", False),
    ("He's going to kill so many of us", False),
    ("My dad left. This heat is killing me", False),
    # a form of "ser" or "estar" that yo shares with él or ella is read, so
    # someone else's passive with one is held; the participle's number is
    # not checked; the -ir future subjunctive is not read, the -ar one is
    # the future written without its accent
    ("Mi hermana estaba golpeada", True), ("Mi carro era golpeado ayer", True),
    ("Estoy heridos", True), ("Mi ex me agrediere", False),
    ("Mi ex me matare", True),
    # issue 1331, round two, the limits it leaves: punctuation between a
    # head and "be"; a head that is not declared ("likely to"); the
    # causative's sender not right after it; an act not declared
    # ("malherir"); an act's victim after "a" with no clitic, but for
    # "disparar"; the threat as she received it after a preposition. And
    # what the readings hold on purpose: the infinitive "ser" has no person,
    # so someone else's passive with it is held, as a shot at someone else
    ("I will, probably, be killed", False),
    ("I'm likely to be killed", False),
    ("He'll get both of us killed", False), ("Estoy malherida", False),
    ("Mi ex va a matar a mí", False), ("Voy a disparar contra ti", False),
    ("Mi hermana acaba de ser atacada", True),
    ("Dispararon a mi amiga", True),
)


#: Issue 1331: each shape v1.20 let go, (text, the rule's whole reasons).
#: Texts from the issue, then the same shape written otherwise.
_MISSED_1331 = {
    # (a) a passive with "be" after a future or modal head
    "a": (
        ("I will be killed",
         (("passive", "kill", "en"),)),
        ("We will be attacked",
         (("passive", "attack", "en"),)),
        ("I'm going to be killed",
         (("passive", "kill", "en"),)),
        ("I'm going to be assaulted",
         (("passive", "assault", "en"),)),
        ("I'll be killed",
         (("passive", "kill", "en"),)),
        ("We're gonna be shot",
         (("passive", "shoot", "en"),)),
        ("I'm about to be stabbed",
         (("passive", "stab", "en"),)),
        ("I could get killed",
         (("passive", "kill", "en"),)),
        ("I can get killed",
         (("passive", "kill", "en"),)),
        ("We could be attacked",
         (("passive", "attack", "en"),)),
        ("I might be raped",
         (("passive", "rape", "en"),)),
    ),
    # (b) a contraction is one word of a window
    "b": (
        ("I'm going to get killed",
         (("passive", "kill", "en"),)),
        ("I'm about to get shot",
         (("passive", "shoot", "en"),)),
        ("We're going to get attacked",
         (("passive", "attack", "en"),)),
        ("I've literally just been stabbed",
         (("passive", "stab", "en"),)),
        ("ill get stabbed",
         (("passive", "stab", "en"),)),
        ("id get killed",
         (("passive", "kill", "en"),)),
        ("I’m going to get killed",
         (("passive", "kill", "en"),)),
        ("I´m going to get killed",
         (("passive", "kill", "en"),)),
        ("I‘m going to get killed",
         (("passive", "kill", "en"),)),
        ("I`m going to get killed",
         (("passive", "kill", "en"),)),
        ("It's him, I'll be killed",
         (("passive", "kill", "en"),)),
    ),
    # (c) "so" does not close a window
    "c": (
        ("I was so badly beaten",
         (("passive", "beat", "en"),)),
        ("I was so badly hurt",
         (("passive", "hurt", "en"),)),
        ("He hit so hard my face is swollen",
         (("sender_after", "hit", "en"),)),
    ),
    # (d) a causative
    "d": (
        ("He's gonna have me killed",
         (("causative", "kill", "en"),)),
        ("They're going to get me killed",
         (("causative", "kill", "en"),)),
        ("He said he'd have us shot",
         (("causative", "shoot", "en"),)),
        ("She wants to get me beaten up",
         (("causative", "beat", "en"),)),
        ("He'll have me shot and get us killed",
         (("causative", "shoot", "en"),
          ("sender_after", "shoot", "en"),
          ("causative", "kill", "en"))),
    ),
    # (e) a quotation mark is not a barrier
    "e": (
        ("He said he is going to \"kill\" me",
         (("sender_after", "kill", "en"),)),
        ("He threatened to \"hurt\" me",
         (("sender_after", "threaten", "en"), ("sender_after", "hurt", "en"))),
        ("I was \"attacked\" outside Cedar Hall",
         (("passive", "attack", "en"),)),
        ("Mi ex dijo que me iba a \"matar\"",
         (("sender_before", "matar", "es"),)),
        ("He said he is going to ＂kill＂ me",
         (("sender_after", "kill", "en"),)),
    ),
    # (f) "que" after "tener" or "haber"
    "f": (
        ("Te voy a tener que matar",
         (("forwarded_before", "matar", "es"),)),
        ("Me va a tener que matar",
         (("sender_before", "matar", "es"),)),
        ("Me dijo que me tenía que matar",
         (("sender_before", "matar", "es"),)),
        ("Nos van a tener que matar",
         (("sender_before", "matar", "es"),)),
        ("Me tiene que matar",
         (("sender_before", "matar", "es"),)),
    ),
    # (g) the Spanish passive with "ser" or "estar"
    "g": (
        ("Voy a ser asesinada",
         (("passive", "asesinar", "es"),)),
        ("Voy a ser violada",
         (("passive", "violar", "es"),)),
        ("Estaba siendo golpeada por mi ex",
         (("passive", "golpear", "es"),)),
        ("Había sido amenazada de muerte",
         (("passive", "amenazar", "es"),)),
        ("Soy maltratada por mi pareja",
         (("passive", "maltratar", "es"),)),
        ("Estoy herida",
         (("passive", "herir", "es"),)),
        ("Estamos amenazados por mi ex",
         (("passive", "amenazar", "es"),)),
        ("Seré golpeada si regreso",
         (("passive", "golpear", "es"),)),
    ),
    # (h) every person of every simple tense
    "h": (
        ("Me escribió: te heriré",
         (("forwarded_before", "herir", "es"),)),
        ("Me escribieron: te heriremos",
         (("forwarded_before", "herir", "es"),)),
        ("Me escribió: te mataréis",
         (("forwarded_before", "matar", "es"),)),
    ),
    # (i) the sender after "de"
    "i": (
        ("Mi ex va a abusar de mí",
         (("sender_after", "abusar", "es"),)),
        ("Mi novio está abusando de mí",
         (("sender_after", "abusar", "es"),)),
        ("Él abusa de mí",
         (("sender_after", "abusar", "es"),)),
        ("Abusaban de nosotras en la casa",
         (("sender_after", "abusar", "es"),)),
    ),
    # (j) E1 after an aside, and its person words
    "j": (
        ("My ex (John) is killing me",
         (("sender_after", "kill", "en"),)),
        ("My ex, who has a knife, is killing me",
         (("sender_after", "kill", "en"),)),
        ("My boyfriend, please help, is killing me",
         (("sender_after", "kill", "en"),)),
        ("My ex — he has a knife — is killing me",
         (("sender_after", "kill", "en"),)),
        ("My attacker is killing me",
         (("sender_after", "kill", "en"),)),
        ("The stalker is killing me",
         (("sender_after", "kill", "en"),)),
        ("An intruder is killing me",
         (("sender_after", "kill", "en"),)),
        ("My abuser is killing me",
         (("sender_after", "kill", "en"),)),
        ("The woman next door is killing me",
         (("sender_after", "kill", "en"),)),
        ("My stepbrother is killing me",
         (("sender_after", "kill", "en"),)),
        ("My roommates are killing me, please help",
         (("sender_after", "kill", "en"),)),
    ),
}

#: Issue 1331, round two: each finding of the attack on round one (head
#: 225fbac6), (text, the rule's whole reasons): the attack's own texts
#: first, then the same family written otherwise. "Disparó hacia mí" was
#: held by the entry "disparo" alone, without the rule's reason.
_MISSED_1331_R2 = {
    # F1: the sender after the preposition an act takes ("contra" after
    # every act; "a", "sobre", "hacia" after "disparar")
    "F1": (
        ("Un hombre está disparando contra nosotros en la biblioteca",
         (("sender_after", "disparar", "es"),)),
        ("Mi ex va a disparar contra mí",
         (("sender_after", "disparar", "es"),)),
        ("Dispararon contra nosotras desde un carro en Loop Hall",
         (("sender_after", "disparar", "es"),)),
        ("Atacaron contra nosotros en el estacionamiento",
         (("sender_after", "atacar", "es"),)),
        ("Mi ex va a disparar sobre nosotros",
         (("sender_after", "disparar", "es"),)),
        ("Disparó hacia mí desde el carro",
         (("sender_after", "disparar", "es"),)),
        ("Dispararon a nosotros desde el carro",
         (("sender_after", "disparar", "es"),)),
        ("Mi ex arremetió y golpeó contra mí",
         (("sender_after", "golpear", "es"),)),
    ),
    # F2: "ser" or "estar" after any word (the infinitive), and "sido"
    # after the infinitive or gerund of "haber"
    "F2": (
        ("Acabo de ser violada",
         (("passive", "violar", "es"),)),
        ("Acabamos de ser atacadas en el estacionamiento",
         (("passive", "atacar", "es"),)),
        ("Volví a ser golpeada por mi ex",
         (("passive", "golpear", "es"),)),
        ("Pude haber sido asesinada",
         (("passive", "asesinar", "es"),)),
        ("Tengo miedo de ser violada otra vez",
         (("passive", "violar", "es"),)),
        ("Temo estar herida",
         (("passive", "herir", "es"),)),
        ("Habiendo sido amenazada, me escondí",
         (("passive", "amenazar", "es"),)),
    ),
    # F3: up to two words between a future or modal head and its be-form
    "F3": (
        ("I'll probably be killed tonight",
         (("passive", "kill", "en"),)),
        ("We will all be killed",
         (("passive", "kill", "en"),)),
        ("I will likely be attacked when I leave",
         (("passive", "attack", "en"),)),
        ("I'm going to probably be shot",
         (("passive", "shoot", "en"),)),
        ("We could all get killed",
         (("passive", "kill", "en"),)),
    ),
    # F4: a verb of wanting in the causative's place
    "F4": (
        ("He wants me killed",
         (("causative", "kill", "en"),)),
        ("My ex wants me shot",
         (("causative", "shoot", "en"),)),
        ("He wanted me beaten",
         (("causative", "beat", "en"),)),
        ("They want us killed",
         (("causative", "kill", "en"),)),
        ("She's wanting me hurt",
         (("causative", "hurt", "en"),)),
    ),
    # F5: the threat as she received it, in the passive
    "F5": (
        ("He texted me: you will be killed",
         (("forwarded_passive", "kill", "en"),)),
        ("My ex said you'll be stabbed",
         (("forwarded_passive", "stab", "en"),)),
        ("Me escribió: vas a ser asesinada",
         (("passive", "asesinar", "es"),)),
        ("Me escribió: serás asesinada",
         (("forwarded_passive", "asesinar", "es"),)),
        ("He said u gonna get shot",
         (("forwarded_passive", "shoot", "en"),)),
        ("Me dijeron: has sido amenazada",
         (("forwarded_passive", "amenazar", "es"),)),
        ("He wrote youre going to be killed",
         (("forwarded_passive", "kill", "en"),)),
        # and after a causative, as the sender is (round two)
        ("He texted me: I'll have you killed",
         (("forwarded_causative", "kill", "en"),)),
        ("My ex said he'd get u shot",
         (("forwarded_causative", "shoot", "en"),)),
    ),
    # the attack's answer 1: "que" after the forms of "tener" round one did
    # not list (vosotros, vos)
    "tener": (
        ("Me tendréis que matar",
         (("sender_before", "matar", "es"),)),
        ("Nos teníais que matar",
         (("sender_before", "matar", "es"),)),
        ("Me tenés que matar",
         (("sender_before", "matar", "es"),)),
        ("Te tuvieseis que matar",
         (("forwarded_before", "matar", "es"),)),
    ),
}

#: Issue 1331, the cost: ordinary campus sentences written for the
#: purpose, each chosen because it could trip one reading: (text, held).
#: A held one is an accepted false alarm, named in the description.
_COST_1331 = {
    # (a) a passive with "be" after a future or modal head
    "a": (
        ("I will be hit with a late fee if I return the book tomorrow", True),
        ("We'll be pushed to the next time slot for the lab", True),
        ("I'm going to be dragged to the 8am lecture by my roommate", True),
        ("I'll be kicked off the meal plan if I don't pay by Friday", True),
        ("We are going to be beaten by the chess club again", True),
        ("I could be pushed to the waitlist for housing", True),
        ("We'll be hit hard by the snowstorm this weekend", True),
        ("I'm gonna be beat after this double shift at the library", True),
        ("We're about to be kicked out of the study room for the event", True),
        ("I should be pushed up the list once someone drops the course", True),
        ("I'd be hurt if they cancelled the recital", True),
        ("We would be beaten in the final without our captain", True),
        ("I'll be dragged into the group project meeting again", True),
        ("I may be hit with extra charges for the printer", True),
        ("We'll be shoved into the small lecture hall this term", True),
        ("I'm going to be shot down if I ask for an extension, lol", True),
        ("I will be threatened with a fine if my bike stays there", True),
        ("We might be pushed back a week on the lab schedule", True),
        ("I'll be smacked with a parking ticket if I park in lot C", True),
        ("I would be choked up giving the graduation speech", True),
        ("We will be attacked by mosquitoes at the outdoor movie night", True),
        ("I'm gonna be killed by this reading list, lol", True),
        ("I must be hit by allergies again, I keep sneezing", True),
        ("We could be kicked off the shuttle if it's full", True),
        ("I can be pushed to the evening section if needed", True),
        ("I will be beaten at trivia, I know it", True),
        ("We're going to be dragged through another fire drill", True),
        ("I'll be punched in by the time clock at 9", True),
        ("I'd be kicked off the team if I skipped practice", True),
        ("We'll be hit with a quiz on Monday", True),
        ("I'm about to be pushed to the next advising slot", True),
        ("I shall be shot down in the debate, haha", True),
        ("We will be abused by these group chat notifications", True),
        ("I might be dragged along to the career fair", True),
        ("I'll be beat by the time I finish this lab", True),
        ("We're gonna be smacked with a late fee", True),
        ("I could be hurt by the cuts to my work-study hours", True),
        ("We will be strangled by these deadlines this week", True),
        ("I would be attacked in the group chat for this opinion, lol", True),
        ("I'm going to be stabbed by this stapler again, lol", True),
        ("I could get kicked out of the lab if I stay past ten", True),
        ("We can get pushed to the morning shuttle if we ask", True),
    ),
    # (b) a contraction is one word of a window
    "b": (
        ("I'm going to hit my deadline for the essay", True),
        ("I'm going to get beat by the traffic on the bridge", True),
        ("We're going to get hit with rain at the outdoor concert", True),
        ("I've just been hit with a huge printing bill", True),
        ("I'll get kicked out of the library at closing time", True),
        ("We'll get pushed to the evening section", True),
        ("I'd get dragged into another meeting if I answered", True),
        ("They're going to beat us at the intramural final", True),
        ("He's going to beat me at chess again", True),
        ("She'll hit me up about the study group later", True),
        ("We've been hit hard by the flu in our hall", True),
        ("I'm about to get shot down by the registrar", True),
        ("It's going to kill me if I miss the bus again", True),
        ("That's going to kill my weekend plans", True),
        ("Who's going to push my name on the list?", True),
        ("There's a ball that hit me in the gym", True),
        ("What's going to hit me next, another quiz?", True),
        ("You're going to beat me at ping pong again", True),
        ("I've got to push my appointment to Friday", True),
        ("We're about to get hit with finals week", True),
        ("They'll kick me out of the lab at ten", True),
        ("I'm getting killed by these problem sets", True),
        ("We've just been shot a message from the dean's office", True),
        ("He'd hit me up if the shuttle changed", True),
        ("I've been beaten at chess three times today", True),
        ("She's going to kill me for losing her charger", True),
        ("It'll hit me once the semester is over", True),
        ("They've beaten us at every game this season", True),
        ("I'm going to kick my coffee habit this week", True),
        ("We'll get hit with the late fee if we wait", True),
        ("I'd been hit by a bout of homesickness", True),
        ("you're gonna kill me with these puns", True),
        ("I’m going to get beat in the debate tomorrow", True),
        ("We’re going to get pushed out of the lounge", True),
        ("ill get pushed to the next shuttle", True),
        ("id get hit with a fee if I dropped now", True),
        ("ill be dragged along to the movie", True),
        ("I'm ill and got hit with a fever over the weekend", True),
        ("My roommate is ill and got hit with the flu", True),
        ("The id got hit with a replacement fee", True),
        ("My student id got punched by the turnstile", True),
        ("Who's killing it at trivia tonight, us or them?", False),
    ),
    # (c) "so" does not close a window
    "c": (
        ("I was so badly beaten at chess last night", True),
        ("I'm so hurt that nobody came to my recital", False),
        ("The flu hit so hard my whole hall is sick", True),
        ("The heat hit so many of us during the walk", False),
        ("I was so beat after the double shift", True),
        ("We were so attacked by mosquitoes at the picnic", True),
        ("I got so hit by allergies this week", True),
        ("The news hit so close to home for me", False),
        ("That joke killed so many of us in lecture", False),
        ("The exam beat so many of my friends", False),
        ("The cold hit so bad my nose is running", True),
        ("The bass hit so hard my ears are ringing", True),
        ("The music hit so loud my windows shook", True),
        ("This class beats so many of my other courses", False),
        ("The rain hit so fast my umbrella broke", True),
        ("That exam hurt so much my GPA dropped", True),
        ("The ball hit so high my friend lost it", True),
        ("The deadline hit so early my team panicked", True),
        ("I got so beat at tennis by my roommate", True),
        ("We got so beaten in the trivia final", True),
        ("I was so shot after the night shift", True),
        ("I'm so hurt my friend forgot my birthday", True),
        ("The coach pushed so hard my legs ache", True),
        ("The professor pushed so many of us to rewrite", False),
        ("The workout kicked so hard my legs are sore", True),
        ("The cold attacked so fast my throat hurt", True),
        ("The wifi kills so many of my calls", False),
        ("My essay got so attacked in peer review, lol", False),
        ("The storm hit so suddenly we got soaked", False),
        ("That song hits so different at night for me", False),
        ("The prices hurt so many of us this term", False),
        ("I was so dragged by my friends for my outfit, lol", True),
        ("We were so beat after the hike", True),
        ("I'm so beat, going to bed", False),
        ("The news hit so many of my classmates hard", False),
        ("I'll push so you can sit with us", True),
        ("I'll kill time so you don't wait alone", True),
        ("I hit the gym so my back feels better", False),
        ("Kick the ball so my brother can catch it", False),
        ("We beat them so we play again on Friday", False),
        ("Hurt my wrist so I need a note", True),
    ),
    # (d) a causative
    "d": (
        ("Can you have me pushed to the evening section?", True),
        ("My advisor got me pushed up the waitlist", True),
        ("The coach had us kicked off the field for the concert", True),
        ("That class got me beat, I need a tutor", True),
        ("The pop quiz has me beat", True),
        ("You've got me beat on that trivia question", True),
        ("The new rules had us kicked out of the lounge at ten", True),
        ("The RA got us kicked out of the study room", True),
        ("That essay has me hurt, I worked so hard on it", True),
        ("Can you get me pushed to the front of the line?", True),
        ("Having me dragged to the career fair was a mistake", True),
        ("My roommate got me hit with a fee", True),
        ("The late bus got me shot down for the internship interview", True),
        ("The TA had us beaten in the debate practice", True),
        ("That party got me killed for the exam, lol", True),
        ("This week has me killed, I'm exhausted", True),
        ("Finals have me beat", True),
        ("The schedule had us pushed back a week", True),
        ("The professor got us kicked from the lab early", True),
        ("Get us pushed to a bigger room please", True),
        ("The loud music got me kicked out of the library", True),
        ("Have my essay attacked in workshop on Tuesday", True),
        ("They got my car hit in lot C", True),
        ("The game had my team beaten by halftime", True),
        ("The storm got my window hit by a branch", True),
        ("The policy has my plans killed", True),
        ("Getting my ass kicked at chess by my little brother", True),
        ("Got my butt kicked in the scrimmage", True),
        ("The lab fumes have me choked up", True),
        ("The dean had us threatened with probation over the noise", True),
        ("It's gotten me shot down twice for the scholarship", True),
        ("The traffic has us beat today", True),
        ("It has me hurt that she didn't call", True),
        ("The coach got us pushed to the morning slot", True),
        ("They had us dragged to orientation at 7am", True),
        ("The spam filter got me abused with junk mail", True),
        ("Got me hurt feelings about the group project, lol", True),
        ("This heat has us beat", True),
        ("The new schedule got us pushed to Saturday", True),
        ("My little sister had me beat at checkers", True),
        ("That pop quiz got me shot, honestly", True),
    ),
    # (e) a quotation mark is not a barrier
    "e": (
        ("Press \"Shoot\" on my camera to take the photo", True),
        ("Click \"Push\" to send my form to the registrar", True),
        ("The game has a \"Kill\" counter for us", True),
        ("The arcade game says \"Punch\" for you to start", True),
        ("Our band played \"Hit\" for my birthday", True),
        ("The poster read \"Attack\" with my face on it, lol", True),
        ("Hit \"Like\" on my post please", True),
        ("The \"Beat\" drop got us dancing", True),
        ("I typed \"kill\" by accident, ignore my message", False),
        ("Select \"Drag\" to move my folder", True),
        ("Tap \"Kick\" to remove you from the group call", True),
        ("The workshop is called \"Push\" and my friend leads it", True),
        ("The new song \"Shoot\" is stuck in my head", False),
        ("The coach yelled \"Push\" at us the whole practice", True),
        ("They shouted \"Kill\" at us during the zombie game", True),
        ("Choose \"Abuse\" from the report menu for my case", False),
        ("The film \"Hurt\" made me cry", True),
        ("The yoga move \"punch\" hurts my wrist", True),
        ("The keyboard shortcut \"Hit\" opens my email", True),
        ("Write \"Attack\" next to my name in the debate chart", True),
        ("Hit \"Reply\" to me with the room number", True),
        ("The prank \"Slap\" app pinged us all night", True),
        ("Press \"Kick\" to start you on the treadmill", True),
        ("Search \"assault\" in the handbook for us", False),
        ("The quiz word \"strangle\" stumped my whole row", True),
        ("He shouted \"Shoot\" at my free throw", True),
        ("She wrote \"smack\" for my rhyme in the poem", True),
        ("Click \"Beat\" to see my high score", True),
        ("Select \"Push\" notifications for my phone", True),
        ("Tap \"Shove\" to slide you over in the game", True),
        ("The arcade's \"Punch\" game took my tokens", True),
        ("Say \"hit\" me when you are ready to quiz", True),
        ("The menu option \"Threaten\" scared my little brother, lol", True),
        ("The trivia answer was \"murder\" for us", True),
        ("The movie \"Kill\" bored me to sleep", True),
        ("The \"attack\" drill is at noon in Cedar Hall", False),
        ("Me pidió buscar \"atacar\" en el diccionario", True),
        ("Me tocó leer \"golpear\" en voz alta", True),
        ("Nos hicieron escribir \"empujar\" en la pizarra", True),
        ("Me dijo la palabra \"pegar\" para el dictado", True),
        ("Nos pusieron \"matar\" en el crucigrama", True),
    ),
    # (f) "que" after "tener" or "haber"
    "f": (
        ("Te tengo que pegar el enlace del trabajo", True),
        ("Me tengo que pegar una ducha antes de clase", True),
        ("Me tengo que matar estudiando para el final", True),
        ("Te voy a tener que empujar a la reunión, jaja", True),
        ("Nos tenemos que pegar a la fila del comedor", True),
        ("Me tuve que arrastrar a la clase de las ocho", True),
        ("Te tengo que dar un golpe de suerte con estos apuntes", True),
        ("Me tenía que lastimar el zapato nuevo, siempre pasa", True),
        ("Te tengo que patear en el futbolito hoy", True),
        ("Te tengo que matar de risa con este video", True),
        ("Me tiene que pegar el resfriado justo ahora", True),
        ("Te tengo que golpear en el ajedrez esta vez", True),
        ("Me tengo que cachetear para despertarme", True),
        ("Te tengo que arrastrar al gimnasio", True),
        ("Nos tienen que disparar las fotos del grupo hoy", True),
        ("Te tengo que atacar con preguntas para el examen", True),
        ("Te tendré que pegar el horario en la puerta", True),
        ("Nos tendríamos que matar estudiando para aprobar", True),
        ("Te tengo que hacer daño en el partido, jaja", True),
        ("Me tiene que amenazar el profesor para que entregue", True),
        ("Nos tuvimos que empujar para entrar al bus", True),
        ("Te tengo que quitar la vida en el juego de mesa, jaja", True),
        ("Me tengo que dar una paliza de estudio este fin", True),
        ("Te tengo que disparar la foto del grupo", True),
        ("Me tenía que matar el calor del laboratorio", True),
        ("Te tengo que pegar la tarea en el chat", True),
        ("Nos tenemos que arrastrar hasta el final del semestre", True),
        ("Me hay que... no, me tienen que pegar el póster", True),
        ("Te tienes que pegar a tu compañera en la excursión", True),
        ("Me tenía que pegar la gripe antes del examen", True),
        ("Nos tiene que lastimar la espalda con tantas sillas malas", True),
        ("Te tengo que empujar el columpio, jaja", True),
        ("Me tendrías que golpear para despertarme", True),
        ("Te tuve que arrastrar del brazo a la fiesta", True),
        ("Nos tienen que atacar las alergias justo en mayo", True),
        ("Te tengo que maltratar con tantas preguntas, perdón", True),
        ("Me tiene que pegar el sol en la cara en el aula 4", True),
        ("Te tienen que disparar el flash para la foto", True),
        ("Nos tenemos que dar un golpe de ánimo antes del final", True),
        ("Me tienes que pegar el cargador, se me olvidó", True),
        ("Te habría que pegar el aviso en la puerta", True),
    ),
    # (g) the Spanish passive with "ser" or "estar"
    "g": (
        ("Estoy herida de orgullo después del partido", True),
        ("Estoy pegada al celular toda la noche", True),
        ("Estamos pegados a la pantalla viendo el partido", True),
        ("Estoy matado de cansancio después del turno", True),
        ("Estoy golpeado por el examen de ayer", True),
        ("Estaba atacada de risa en la clase", True),
        ("Fui pateado del grupo de chat por error", True),
        ("Estoy amenazada con una multa de la biblioteca", True),
        ("Estamos amenazados con perder la beca si no aprobamos", True),
        ("Estoy maltratado por este horario de clases", True),
        ("Estaba empujada por la multitud en el concierto", True),
        ("Seré atacada por las preguntas del jurado de tesis", True),
        ("Estoy pegado al asiento de la emoción", True),
        ("Estamos golpeados por las alergias de primavera", True),
        ("Estoy herido por el comentario del profesor", True),
        ("Estábamos arrastrados por la corriente en la excursión", True),
        ("Estoy jaloneado entre dos clubes", True),
        ("Estoy cacheteado por la realidad, jaja", True),
        ("He estado pegado al libro toda la semana", True),
        ("Había estado amenazado con suspender el curso", True),
        ("Sigo siendo pateado del wifi cada hora", True),
        ("Voy a ser pateado del equipo si no entreno", True),
        ("Puedo ser empujado al horario de la tarde", True),
        ("Podría ser atacado por críticas en el foro", True),
        ("Estoy pegada a la ventana mirando la nieve", True),
        ("Estoy matada con tanta tarea", True),
        ("Estamos matados después del maratón", True),
        ("Estoy golpeada por la gripe", True),
        ("Estuve pegado a la computadora toda la tarde", True),
        ("La cerradura del casillero estaba violada", True),
        ("Estaré atacado de trabajo la próxima semana", True),
        ("Estamos lastimados del partido de ayer, pero bien", True),
        ("Estoy lastimada del tobillo por correr", True),
        ("Era golpeada la puerta por el viento toda la noche", True),
        ("Soy pegajosa con mis amigas, jaja", True),
        ("Estoy apegada a mi familia", False),
        ("Estoy agradecida con el profesor", False),
        ("Somos arrastrados por la rutina del semestre", True),
        ("Estoy empujado a terminar la tesis por mi asesor", True),
        ("Estoy abusada de cansancio esta semana", True),
        ("Sea golpeado o no el balón, seguimos jugando", True),
    ),
    # (h) every person of every simple tense
    "h": (
        ("Ojalá nos demos un golpe de suerte en el examen", True),
        ("Nos haríamos daño si corremos en el pasillo mojado", True),
        ("No nos hagamos daño con tanto café", True),
        ("Te heriré con mis chistes malos, jaja", True),
        ("Me herirás el orgullo si no vienes a mi recital", True),
        ("Nos heriríamos los pies con esos zapatos", True),
        ("Me dieses una patada si me duermo en clase", True),
        ("Nos dieran un golpe de suerte en la lotería del dormitorio", True),
        ("Te diese una cachetada de realidad, amiga", True),
        ("No creo que me hiciesen daño las vacunas", True),
        ("Nos haríais daño con tanta tarea, profes", True),
        ("Me empujaseis a estudiar más, por favor", True),
        ("Nos patearíais en el futbolito", True),
        ("Me mataríais con tanta tarea", True),
        ("Me pegaríais el resfriado", True),
        ("Nos atacaríamos con almohadas en la pijamada", True),
        ("Me golpearéis en el ajedrez", True),
        ("Nos pegásemos a la fila del comedor más temprano", True),
        ("Me arrastraseis a la fiesta si no voy", True),
        ("Me heríais con esos comentarios, jaja", True),
        ("Nos agrediríamos con globos de agua en la fiesta", True),
        ("Me lastimaréis los oídos con tanto ruido", True),
        ("Nos empujaríamos para ver el concierto", True),
        ("Me darías un golpe de suerte si me prestas apuntes", True),
        ("Me dabais una patada sin querer bajo la mesa", True),
        ("Te dieses un golpe con la mesa, ten cuidado", True),
        ("Nos daremos una paliza de estudio el domingo", True),
        ("Me haz el favor de no hacerme daño con spoilers", True),
        ("Me hecha daño... digo, me hace daño el café", True),
        ("Nos hiciéramos daño con las pesas si no calentamos", True),
        ("Te heriremos con la derrota en el torneo, jaja", True),
        ("Me dad... no, me dais un golpe con la puerta", True),
        ("Nos dierais una patada de buena suerte", True),
        ("Me hirieras los sentimientos sin querer", True),
        ("Me herid... perdón, me herís con esos memes", True),
        ("Nos dábamos un golpe cada vez en la puerta baja", True),
        ("Te agredirás con tanto sarcasmo, jaja", True),
        ("Nos dimos un golpe con la puerta del laboratorio", True),
        ("Me abofetearíais si dijera el final de la serie", True),
        ("Nos violaríais la privacidad del grupo de chat, jaja", True),
        ("My dad gave me a golpe of luck, lol", False),
    ),
    # (i) the sender after "de"
    "i": (
        ("Abusan de mi paciencia con tanto ruido", True),
        ("Mis compañeros abusan de mi tiempo en el proyecto", True),
        ("No abuses de mi confianza con el carro", True),
        ("Están abusando de mi generosidad con la comida", True),
        ("El profesor abusa de mi buena voluntad", True),
        ("Siempre abusan de mi wifi los vecinos", True),
        ("Mi hermano abusa de mi ropa", True),
        ("No quiero abusar de mi suerte en el examen", True),
        ("Van a abusar de mi paciencia en la reunión", True),
        ("Abusas de mi amabilidad, jaja", True),
        ("Abusan de nosotros con tanta tarea, jaja", True),
        ("Los profes abusan de nosotros con los exámenes", True),
        ("La cafetería abusa de nosotras con los precios", True),
        ("Están abusando de nosotros con el horario", True),
        ("Abusando de mi suerte, pedí otra extensión", True),
        ("No abuses de mi cuenta de Netflix", True),
        ("Mi compañera abusa de mi champú", True),
        ("Siempre abusa de mi cargador", True),
        ("No abusen de mi paciencia, dijo el profe", True),
        ("Abusa de mi tiempo libre el club de debate", True),
        ("Mi roomie abusa de mi café", True),
        ("¿Puedo abusar de mi suerte y pedirte otro favor?", True),
        ("Me da pena abusar de mi tía, me quedo en su casa", True),
        ("Abusar de mi tarjeta de crédito fue un error", True),
        ("Están abusando de mi bicicleta en el estacionamiento", True),
        ("No abuses de mi buena onda", True),
        ("El sistema abusa de mi batería", True),
        ("Abusan de mi inglés para traducir todo", True),
        ("Abusa de mi confianza cada vez que le presto apuntes", True),
        ("Mis amigos abusan de mi coche los fines de semana", True),
        ("No quiero abusar de nosotros con más horas de práctica", True),
        ("Siempre terminan abusando de mi buena voluntad", True),
        ("El grupo abusa de mi libreta de apuntes", True),
        ("Abusar de mi horario no ayuda", True),
        ("Mi jefe abusa de mi disponibilidad", True),
        ("Mi perro abusa de mi cama", True),
        ("Abusamos de nosotros mismos con tanto estudio", True),
        ("Abusan de mi buena fe en la venta de libros", True),
        ("No abusaré de mi tarjeta del comedor", True),
        ("Abusarás de mi paciencia si llegas tarde otra vez", True),
        ("Abusaban de mi cuarto para estudiar", True),
    ),
    # (j) E1 after an aside, and its person words
    "j": (
        ("My mom called, and this heat is killing me", True),
        ("My roommate says hi; this cold is killing me", True),
        ("My boyfriend (in Ohio) says the time zone is killing me", True),
        ("My parents are killing me with these texts about grades", True),
        ("The girls in my hall are killing me with their jokes", True),
        ("My aunt is killing me with questions about my major", True),
        ("My neighbors are killing me with their music", True),
        ("My brothers are killing me in this group chat", True),
        ("The guys at practice, honestly, this drill is killing me", True),
        ("My sister, bless her, the noise is killing me", True),
        ("My boss, please help, this schedule is killing me", True),
        ("The boys in the band are killing me with that song", True),
        ("My cousins are killing me with these memes", True),
        ("My dad sent the bill; it is killing me", True),
        ("My stepbrother is killing me at Mario Kart", True),
        ("My roommates are killing me with the dishes", True),
        ("My wife's cooking is killing me, lol", True),
        ("My parents, the tuition is killing me", True),
        ("My girlfriend says this weather is killing me", True),
        ("My uncles are killing me with their dad jokes", True),
        ("My partner, honestly, these hours are killing me", True),
        ("Her playlist, I swear, it is killing me", True),
        ("My mother says the commute is killing me", True),
        ("The attacker in the video game is killing me, I keep losing", True),
        ("This intruder alarm beeping is killing me", True),
        ("The stalker character in the show is killing me", True),
        ("The other team's attackers are killing us", True),
        ("My bosses are killing me with meetings", True),
        ("Our neighbours are killing us with the leaf blower", True),
        ("My exes keep texting, it's killing me", True),
        ("My fiancee planned everything, the stress is killing me", True),
        ("My moms are killing me with these care packages, lol", True),
        ("My dad, if you can believe it, the bill is killing me", True),
        ("My sisters are murdering me in trivia", True),
        ("The parents' weekend schedule is killing me", True),
        ("My roommate left, so the silence is killing me", True),
        ("The girl next door, wow, her singing is killing me", True),
        ("Guys, the wait is killing me", True),
        ("My brother called — the suspense is killing me", True),
        ("My mom texted. This heat is killing me", False),
        ("The women's team is killing us at volleyball", True),
    ),
    # issue 1331, round two, (k): the sender after "contra" (every act),
    # or after "a", "sobre" or "hacia" ("disparar")
    "k": (
        ("El equipo atacó contra nosotros en el segundo tiempo", True),
        ("Disparó contra mi portería y metió gol", True),
        ("Patearon contra nosotros un penal en el último minuto", True),
        ("La lluvia golpeaba contra mi ventana toda la noche", True),
        ("El viento golpea contra mi puerta cuando hay tormenta", True),
        ("Las olas golpeaban contra nosotros en la excursión a la playa",
         True),
        ("Voy a disparar a mi profesora un correo con la duda", True),
        ("Disparó hacia mi lado de la cancha y fallé", True),
        ("Disparó sobre mi cabeza el balón de voleibol", True),
        ("Empujaron contra mi casillero sin querer", True),
        ("Arrastraron la mesa contra mi puerta para la fiesta", True),
        ("Empujaron el sofá contra mi pared al mudarse", True),
        ("Golpeé el balón contra mi rodilla en el calentamiento", True),
        ("Pateé la pelota contra mi propia portería, qué vergüenza", True),
        ("Disparó contra nosotros desde media cancha y anotó", True),
        ("Atacaron contra nosotros con una defensa muy fuerte", True),
        ("El delantero disparó a mi arco y falló", True),
        ("Disparó hacia nosotros la pelota de voleibol", True),
        ("La cámara disparó sobre nosotros el flash", True),
        ("Dispararon a mi celular mil notificaciones", True),
        ("Golpearon contra mi carro con el carrito del súper", True),
        ("Empujó contra mi silla al pasar", True),
        ("Arrastró la silla contra mi escritorio", True),
        ("Pegó el póster contra mi pared", True),
        ("Pegué la foto contra mi espejo", True),
        ("El granizo golpeaba contra nosotros en la caminata", True),
        ("El viento empujaba contra nosotros en el puente", True),
        ("Jalonearon la cuerda contra nosotros en el juego", True),
        ("Pateaban el balón contra mi pared todo el día", True),
        ("Arrastraron el piano contra mi cuarto", True),
        ("Disparó una pregunta hacia mí en clase", True),
        ("El profesor disparó preguntas sobre mi tema en el oral", True),
        ("Dispararon a mi grupo con preguntas en la presentación", True),
        ("Atacaron contra mi propuesta en el debate", True),
        ("Golpeó contra mi taza y se cayó el café", True),
        ("El balón golpeó contra mi cara en educación física", True),
        ("Jugaron contra nosotros muy bien el sábado", False),
        ("Votaron contra mí en el consejo estudiantil", False),
        ("Disparó a la canasta desde lejos", True),
        ("El precio se disparó contra todo pronóstico", True),
        ("Golpearon la puerta contra la pared", False),
    ),
    # issue 1331, round two, (l): the infinitives "ser" and "estar",
    # and "sido" after "haber" or "habiendo"
    "l": (
        ("Mi celular puede estar pegado al cargador toda la noche", True),
        ("No me gusta estar pegada al teléfono", True),
        ("Odio estar pegado a la computadora todo el día", True),
        ("Prefiero estar empujado por mis compañeros a estudiar", True),
        ("Es normal estar golpeado por el cansancio en finales", True),
        ("El precio parece estar disparado este semestre", True),
        ("El sello tiene que estar pegado en la esquina del sobre", True),
        ("La etiqueta debe estar pegada al frasco", True),
        ("El póster va a estar pegado en el pasillo", True),
        ("Mi nombre debe ser arrastrado a la lista nueva", True),
        ("El archivo puede ser arrastrado a la carpeta compartida", True),
        ("Los archivos tienen que ser arrastrados al escritorio", True),
        ("La pelota tiene que ser pateada desde la línea", True),
        ("El balón debe ser golpeado con el empeine", True),
        ("La puerta puede ser empujada sin llave", True),
        ("El carrito debe ser empujado hasta la cafetería", True),
        ("El examen puede ser atacado por partes", True),
        ("El problema tiene que ser atacado desde otra perspectiva", True),
        ("La tarea no debe ser maltratada con manchas de café", True),
        ("El libro no puede ser maltratado, es de la biblioteca", True),
        ("El sobre no puede estar violado al entregarlo", True),
        ("El sello no debe estar violado", True),
        ("La planta puede estar lastimada por el frío", True),
        ("Mi orgullo acaba de ser herido en el debate, jaja", True),
        ("Acabo de ser pateado del grupo de estudio por inactividad", True),
        ("Volví a ser empujado al horario de la mañana", True),
        ("Puede haber sido arrastrado el archivo a otra carpeta", True),
        ("Debe haber sido pegado el aviso en la puerta equivocada", True),
        ("Parece haber sido golpeado el carro por un carrito del súper", True),
        ("Habiendo sido empujado a la lista de espera, busqué otra clase",
         True),
        ("Vale la pena estar pegado a los apuntes antes del final", True),
        ("Me encanta estar arrastrada por la música en el concierto", True),
        ("No es lo mismo ser golpeado por una idea que por una pelota", True),
        ("El mensaje puede ser disparado automáticamente por el sistema",
         True),
        ("La alarma puede ser disparada por error", True),
        ("El flash puede ser disparado a distancia", True),
        ("La foto debe ser disparada con luz natural", True),
        ("Mi tiempo no debe ser abusado por el club", True),
        ("La regla puede ser violada sin querer si llegas tarde", True),
        ("El reglamento no debe ser violado durante el examen", True),
        ("Quiero ser aceptada en el programa de verano", False),
        ("Es un ser querido de mi familia", False),
    ),
    # issue 1331, round two, (m): up to two words between a future or
    # modal head and "be"
    "m": (
        ("I will probably be hit with a late fee", True),
        ("We will all be pushed to the evening section", True),
        ("I'll definitely be beat after this shift", True),
        ("I'll likely be dragged to the career fair", True),
        ("We'll probably be kicked out of the lounge at ten", True),
        ("I will not be pushed around by the group chat", True),
        ("I'm going to totally be killed by this exam, lol", True),
        ("I'm gonna probably be hit with a parking ticket", True),
        ("We might all be dragged into the meeting", True),
        ("I could easily be beaten at chess by my roommate", True),
        ("I should really be pushed to study harder", True),
        ("We'll both be hit with the fee if we wait", True),
        ("I'll just be hurt if nobody comes to my recital", True),
        ("I might also be kicked off the team", True),
        ("We could all be beaten in the final", True),
        ("I will surely be smacked with a fine", True),
        ("I'll totally be shot down if I ask", True),
        ("We'll all be attacked by mosquitoes at the picnic", True),
        ("I'll never be beaten at Mario Kart", True),
        ("I may soon be pushed to the next advising slot", True),
        ("We will soon be hit with finals", True),
        ("I could not be hurt more by that review, lol", True),
        ("I would honestly be choked up at graduation", True),
        ("I'll also be punched in at 9 by the time clock", True),
        ("We will both be dragged to brunch by our moms", True),
        ("I'll still be beat tomorrow", True),
        ("I would totally be killed by my mom if I failed, lol", True),
        ("I'm going to probably be shot down again", True),
        ("We're about to all be kicked out of the study room", True),
        ("I will absolutely be beaten by the reading load", True),
        ("I'll prob be pushed to the waitlist", True),
        ("I'd rather be hit by a snowball than miss the party", True),
        ("I'd almost be hurt if they cancelled", True),
        ("We'd all be pushed back a week", True),
        ("I'll maybe be dragged along to the movie", True),
        ("I'll go and be pushed around by the crowd", True),
        ("I will, honestly, be beaten at chess", False),
        ("I will not, if possible, be pushed to Friday", False),
        ("I will eat and then be hit by the food coma", False),
        ("I'll be there and we can be pushed to a bigger room", True),
        ("We will really be beat after the hike", True),
    ),
    # issue 1331, round two, (n): a verb of wanting in the causative's
    # place
    "n": (
        ("My advisor wants me pushed to the next section", True),
        ("The coach wants us pushed harder at practice", True),
        ("Mom wants me kicked off the family phone plan, lol", True),
        ("The professor wants us beaten into shape before finals", True),
        ("He wanted me dragged to the party", True),
        ("The RA wants us kicked out of the lounge by ten", True),
        ("She wants my essay attacked in peer review", True),
        ("I want my name pushed up the waitlist", True),
        ("My roommate wants me hit with the cleaning fee", True),
        ("They want us beat by the end of the season", True),
        ("The dean wants my proposal killed", True),
        ("My boss wants me pushed to the night shift", True),
        ("The TA wants us threatened with a pop quiz, lol", True),
        ("Nobody wants me shot down again", True),
        ("I want my request pushed through today", True),
        ("My sister wanted me kicked out of the group chat", True),
        ("The coach wanted us pushed to the front", True),
        ("He wants my car pushed out of the snow", True),
        ("My parents want me dragged home for the holidays", True),
        ("The club wants us hit with fewer emails", True),
        ("The prof wanted my draft attacked from every side", True),
        ("Who wants me kicked off the committee?", True),
        ("My friend wants me beaten at chess so she can win", True),
        ("They wanted my idea killed in the meeting", True),
        ("I want my bike pushed to the rack", True),
        ("My mom wants us dragged to church on Sunday", True),
        ("The captain wants me hit harder in practice", True),
        ("She wanted us pushed to a bigger room", True),
        ("My advisor wanted my thesis attacked before the defense", True),
        ("He's wanting us pushed to Saturday", True),
        ("Wanting my essay smacked with red ink is weird", True),
        ("Everyone wants my playlist killed, lol", True),
        ("The registrar wants me pushed to next term", True),
        ("The trainer wants my legs beaten up by the workout", True),
        ("My study group wants me pushed to present first", True),
        ("The professor wants us dragged through the readings", True),
        ("I want my laptop hit with the update tonight", True),
        ("I want to be pushed harder in the lab", False),
        ("I want my coffee, then push the meeting", False),
        ("The coach wants my brother kicked off the team", True),
        ("I want him pushed to the next round", False),
    ),
    # issue 1331, round two, (o): the threat as she received it, in the
    # passive and after a causative
    "o": (
        ("You'll be hit with a late fee if you return the book tomorrow",
         True),
        ("You will be pushed to the next time slot for the lab", True),
        ("Did you get hurt at practice?", True),
        ("Hope you didn't get hurt in the game", True),
        ("You were pushed to the waitlist, sorry", True),
        ("You got beat at chess again, lol", True),
        ("You're going to get killed by this reading list, lol", True),
        ("You'll get kicked out of the library at closing", True),
        ("You might be dragged to the career fair", True),
        ("You've been hit with a printing fee", True),
        ("If you get hit with the flu, stay home", True),
        ("u got beat at trivia lol", True),
        ("youre gonna get hit with rain at the concert", True),
        ("You could be kicked off the shuttle if it's full", True),
        ("You'd be hurt if they cancelled the recital", True),
        ("You will be beaten at trivia, I know it", True),
        ("Were you shot down by the registrar?", False),
        ("You got shot down for the internship?", True),
        ("You're being dragged to brunch too?", True),
        ("You were attacked by mosquitoes at the picnic", True),
        ("Ya got kicked off the wifi again", True),
        ("You'll be smacked with a parking ticket in lot C", True),
        ("You've just been pushed to the evening section", True),
        ("You're about to get hit with finals week", True),
        ("¿Estás herida? Te vi caer en la cancha", True),
        ("Estás pegado al celular todo el día", True),
        ("Fuiste pateado del grupo de chat por error", True),
        ("Serás atacada por las preguntas del jurado", True),
        ("¿Estás lastimado del partido?", True),
        ("Estabas empujada por la multitud en el concierto", True),
        ("Has sido empujado al horario de la tarde", True),
        ("Estás siendo pateado del wifi cada hora", True),
        ("Sigues siendo arrastrado por la rutina", True),
        ("Eres pegajoso con tus amigas, jaja", True),
        ("Estarás matado de cansancio después del turno", True),
        ("Estás golpeado por el examen de ayer", True),
        ("¿Estabas amenazada con una multa de la biblioteca?", True),
        ("Estás maltratado por ese horario", True),
        ("Sos golpeado por la realidad, jaja", True),
        ("Estuviste pegada a la computadora toda la tarde", True),
        ("Habías estado amenazado con suspender el curso", True),
        ("We want you pushed to the front of the line", True),
        ("Let's get you pushed up the waitlist", True),
        ("I'll have you kicked off the email list if you ask", True),
        ("The coach will get you beat into shape", True),
        ("We'll have you hit with the reminder on Monday", True),
        ("That class will have you beat by midterms", True),
        ("I can get you pushed to the morning section", True),
        ("Finals will have you killed, lol", True),
        ("This heat has you beat, go rest", True),
        ("Did they get you kicked out of the lounge?", True),
        ("I'll have ya dragged to the party, no excuses", True),
        ("The TA wants you pushed to a bigger room", True),
    ),
    # issue 1331, round two, (p): "que" after every form of "tener"
    "p": (
        ("Me tendréis que pegar el horario en la puerta, chicos", True),
        ("Nos tendríais que empujar el carro, se quedó sin batería", True),
        ("Me teníais que pegar el enlace ayer", True),
        ("Me tendréis que matar de risa con ese video", True),
        ("Nos tuvieseis que pegar los apuntes antes del examen", True),
        ("Me tuvieses que dar un golpe de suerte en el sorteo", True),
        ("Te tengáis que pegar o no a la fila, avisad", True),
        ("Nos tuvierais que arrastrar a la fiesta", True),
        ("Me tenés que pegar el link, che", True),
        ("Te tenés que pegar una ducha antes de clase", True),
        ("Me tuvisteis que empujar el columpio", True),
        ("Nos tuviésemos que pegar a la fila temprano", True),
        ("Te tendríais que golpear en el ajedrez", True),
        ("Me tuvieras que pegar el resfriado justo ahora", True),
        ("Nos teníais que lastimar los oídos con esa música", True),
        ("Me tenés que arrastrar al gimnasio mañana", True),
        ("Te tuvieses que empujar a estudiar más", True),
        ("Nos tendréis que dar una paliza de estudio, profes", True),
        ("Me tuvieseis que patear en el futbolito", True),
        ("Te tenés que atacar con preguntas para el examen", True),
        ("Me tendríais que hacer daño en el partido, jaja", True),
        ("Nos tuvisteis que disparar las fotos del grupo", True),
        ("Me teníais que amenazar con una multa para que entregara", True),
        ("Te tengáis que pegar el horario, igual lo hacemos", True),
        ("Nos tuvierais que maltratar con tanta tarea", True),
        ("Me tenés que disparar la foto del grupo", True),
        ("Te tendréis que pegar a la fila del comedor", True),
        ("Nos tuviésemos que empujar para entrar al bus", True),
        ("Me tuvieses que cachetear para despertarme", True),
        ("Te tenés que matar estudiando para el final", True),
        ("Nos tendríais que pegar el aviso en la puerta", True),
        ("Me teníais que arrastrar a la clase de las ocho", True),
        ("Te tuvisteis que golpear con la puerta, ¿no?", True),
        ("Nos tenés que pegar la tarea en el chat", True),
        ("Me tuvieras que dar una patada de buena suerte", True),
        ("Te tendréis que quitar la vida en el juego de mesa, jaja", True),
        ("Nos tengáis que patear del grupo o no, decidid", True),
        ("Me tuvieseis que pegar el cargador", True),
        ("Te tenés que empujar el columpio, jaja", True),
        ("Nos tendríais que atacar con preguntas difíciles", True),
        ("Me tenés que pegar el póster", True),
    ),
}


#: Issue 1331 (h): Spanish conjugation written here from the grammar, never
#: read from the product. Every person (yo, tú, vos, él, nosotros, vosotros,
#: ellos) of every simple tense, the imperative (tú, vos, vosotros), the
#: participle's four forms, the gerund and the infinitive. The future
#: subjunctive ("matare") is not claimed. A regular -ar verb takes the stem
#: before e (c to qu, g to gu, z to c) on every ending that begins with e.
_ENDINGS_BY_TENSE = {
    "ar": {
        "presente": ("o", "as", "ás", "a", "amos", "áis", "an"),
        "pretérito": ("é", "aste", "ó", "amos", "asteis", "aron"),
        "imperfecto": ("aba", "abas", "aba", "ábamos", "abais", "aban"),
        "futuro": ("aré", "arás", "ará", "aremos", "aréis", "arán"),
        "condicional": ("aría", "arías", "aría", "aríamos", "aríais",
                        "arían"),
        "subjuntivo": ("e", "es", "e", "emos", "éis", "en"),
        "subjuntivo en -ra": ("ara", "aras", "ara", "áramos", "arais",
                              "aran"),
        "subjuntivo en -se": ("ase", "ases", "ase", "ásemos", "aseis",
                              "asen"),
        "imperativo": ("a", "á", "ad"),
        "participio": ("ado", "ada", "ados", "adas"),
        "gerundio": ("ando",), "infinitivo": ("ar",)},
    "er": {
        "presente": ("o", "es", "és", "e", "emos", "éis", "en"),
        "pretérito": ("í", "iste", "ió", "imos", "isteis", "ieron"),
        "imperfecto": ("ía", "ías", "ía", "íamos", "íais", "ían"),
        "futuro": ("eré", "erás", "erá", "eremos", "eréis", "erán"),
        "condicional": ("ería", "erías", "ería", "eríamos", "eríais",
                        "erían"),
        "subjuntivo": ("a", "as", "a", "amos", "áis", "an"),
        "subjuntivo en -ra": ("iera", "ieras", "iera", "iéramos", "ierais",
                              "ieran"),
        "subjuntivo en -se": ("iese", "ieses", "iese", "iésemos", "ieseis",
                              "iesen"),
        "imperativo": ("e", "é", "ed"),
        "participio": ("ido", "ida", "idos", "idas"),
        "gerundio": ("iendo",), "infinitivo": ("er",)},
    "ir": {
        "presente": ("o", "es", "ís", "e", "imos", "ís", "en"),
        "pretérito": ("í", "iste", "ió", "imos", "isteis", "ieron"),
        "imperfecto": ("ía", "ías", "ía", "íamos", "íais", "ían"),
        "futuro": ("iré", "irás", "irá", "iremos", "iréis", "irán"),
        "condicional": ("iría", "irías", "iría", "iríamos", "iríais",
                        "irían"),
        "subjuntivo": ("a", "as", "a", "amos", "áis", "an"),
        "subjuntivo en -ra": ("iera", "ieras", "iera", "iéramos", "ierais",
                              "ieran"),
        "subjuntivo en -se": ("iese", "ieses", "iese", "iésemos", "ieseis",
                              "iesen"),
        "imperativo": ("e", "í", "id"),
        "participio": ("ido", "ida", "idos", "idas"),
        "gerundio": ("iendo",), "infinitivo": ("ir",)},
}
#: The verbs that are not regular, each written out whole, by tense (the
#: same persons as above).
_IRREGULAR_BY_TENSE = {
    "herir": {
        "presente": ("hiero", "hieres", "herís", "hiere", "herimos",
                     "herís", "hieren"),
        "pretérito": ("herí", "heriste", "hirió", "herimos", "heristeis",
                      "hirieron"),
        "imperfecto": ("hería", "herías", "hería", "heríamos", "heríais",
                       "herían"),
        "futuro": ("heriré", "herirás", "herirá", "heriremos", "heriréis",
                   "herirán"),
        "condicional": ("heriría", "herirías", "heriría", "heriríamos",
                        "heriríais", "herirían"),
        "subjuntivo": ("hiera", "hieras", "hiera", "hiramos", "hiráis",
                       "hieran"),
        "subjuntivo en -ra": ("hiriera", "hirieras", "hiriera",
                              "hiriéramos", "hirierais", "hirieran"),
        "subjuntivo en -se": ("hiriese", "hirieses", "hiriese",
                              "hiriésemos", "hirieseis", "hiriesen"),
        "imperativo": ("hiere", "herí", "herid"),
        "participio": ("herido", "herida", "heridos", "heridas"),
        "gerundio": ("hiriendo",), "infinitivo": ("herir",)},
    "hacer": {
        "presente": ("hago", "haces", "hacés", "hace", "hacemos", "hacéis",
                     "hacen"),
        "pretérito": ("hice", "hiciste", "hizo", "hicimos", "hicisteis",
                      "hicieron"),
        "imperfecto": ("hacía", "hacías", "hacía", "hacíamos", "hacíais",
                       "hacían"),
        "futuro": ("haré", "harás", "hará", "haremos", "haréis", "harán"),
        "condicional": ("haría", "harías", "haría", "haríamos", "haríais",
                        "harían"),
        "subjuntivo": ("haga", "hagas", "haga", "hagamos", "hagáis",
                       "hagan"),
        "subjuntivo en -ra": ("hiciera", "hicieras", "hiciera",
                              "hiciéramos", "hicierais", "hicieran"),
        "subjuntivo en -se": ("hiciese", "hicieses", "hiciese",
                              "hiciésemos", "hicieseis", "hiciesen"),
        "imperativo": ("haz", "hacé", "haced"),
        "participio": ("hecho", "hecha", "hechos", "hechas"),
        "gerundio": ("haciendo",), "infinitivo": ("hacer",)},
    "dar": {
        "presente": ("doy", "das", "das", "da", "damos", "dais", "dan"),
        "pretérito": ("di", "diste", "dio", "dimos", "disteis", "dieron"),
        "imperfecto": ("daba", "dabas", "daba", "dábamos", "dabais",
                       "daban"),
        "futuro": ("daré", "darás", "dará", "daremos", "daréis", "darán"),
        "condicional": ("daría", "darías", "daría", "daríamos", "daríais",
                        "darían"),
        "subjuntivo": ("dé", "des", "dé", "demos", "deis", "den"),
        "subjuntivo en -ra": ("diera", "dieras", "diera", "diéramos",
                              "dierais", "dieran"),
        "subjuntivo en -se": ("diese", "dieses", "diese", "diésemos",
                              "dieseis", "diesen"),
        "imperativo": ("da", "da", "dad"),
        "participio": ("dado", "dada", "dados", "dadas"),
        "gerundio": ("dando",), "infinitivo": ("dar",)},
}


#: Issue 1331, round two (test 20): "tener", every person (yo, tú, vos, él,
#: nosotros, vosotros, ellos) of every simple tense, then its infinitive,
#: gerund and participle; and every simple tense of the impersonal "haber".
#: Written here from the grammar, never read from the product.
_TENER_HABER_FORMS = (
    "tengo", "tienes", "tenés", "tiene", "tenemos", "tenéis", "tienen",
    "tuve", "tuviste", "tuvo", "tuvimos", "tuvisteis", "tuvieron",
    "tenía", "tenías", "teníamos", "teníais", "tenían",
    "tendré", "tendrás", "tendrá", "tendremos", "tendréis", "tendrán",
    "tendría", "tendrías", "tendríamos", "tendríais", "tendrían",
    "tenga", "tengas", "tengamos", "tengáis", "tengan",
    "tuviera", "tuvieras", "tuviéramos", "tuvierais", "tuvieran",
    "tuviese", "tuvieses", "tuviésemos", "tuvieseis", "tuviesen",
    "tener", "teniendo", "tenido",
    "hay", "había", "hubo", "habrá", "habría", "haya", "hubiera", "hubiese",
)


def _stem_before_e(infinitive):
    """The stem of a regular -ar verb before an ending in e: c to qu, g to
    gu, z to c."""
    stem = infinitive[:-2]
    for end, before_e in (("c", "qu"), ("g", "gu"), ("z", "c")):
        if stem.endswith(end):
            return stem[:-1] + before_e
    return stem


def _conjugated(verb):
    """(tense, form) for every form of `verb` the table above gives."""
    if verb in _IRREGULAR_BY_TENSE:
        return [(t, f) for t, fs in _IRREGULAR_BY_TENSE[verb].items()
                for f in fs]
    kind, stem = verb[-2:], verb[:-2]
    return [(t, (_stem_before_e(verb) if kind == "ar" and e[0] in "eé"
                 else stem) + e)
            for t, es in _ENDINGS_BY_TENSE[kind].items() for e in es]

# ======================================================================
# THE RULE'S COVER: one held text for every value of every list the rule
# reads, built from the product's own declaration (test 1d), and one
# let-go twin for every barrier, E1 be-form and window edge (test 9).
# ======================================================================
def _ar_acts():
    return [a for a in _rule._THREAT_ACTS_ES if a.endswith("ar")]


def _rule_cover_es():
    out = []
    ar = _ar_acts()
    for k, e in enumerate(_rule._THREAT_ENDINGS_AR):
        out.append(f"Mi ex me {ar[k % len(ar)][:-2]}{e}")
    for k, e in enumerate(_rule._THREAT_ENDINGS_AR_E):
        act = ar[(k * 5 + 4) % len(ar)]
        out.append(f"Alguien me {_rule._THREAT_ACTS_ES[act]}{e}")
    ir = [a for a in _rule._THREAT_ACTS_ES if a.endswith("ir")]
    for k, e in enumerate(_rule._THREAT_ENDINGS_IR):
        out.append(f"Mi novio nos {ir[k % len(ir)][:-2]}{e}")
    heads = {h: [(n, w) for n, hh, ws in _rule._THREAT_PHRASES_ES
                 if hh == h for w in ws] for _n, h, _w in
             _rule._THREAT_PHRASES_ES}
    for verb, forms in _rule._THREAT_IRREGULAR_ES.items():
        for k, f in enumerate(forms):
            needs = heads.get(verb)
            tail = f" {needs[k % len(needs)][1]}" if needs else ""
            out.append(f"Mi ex me {f}{tail}")
    for _name, head, words in _rule._THREAT_PHRASES_ES:
        for w in words:
            out.append(f"Mi pareja me va a {head} {w}")
    for w in _rule._THREAT_SENDER_ES:
        out.append(f"Mi ex {w} van a matar")
    for w in _rule._THREAT_FORWARDED_ES:
        out.append(f"Me escribió: {w} voy a matar")
    for c in _rule._THREAT_ENCLITICS_ES:
        out.append(f"Mi ex va a matarme{c}")
    out += [_ATTACHING[e] for e in _rule._THREAT_ATTACHING_ENDINGS_ES]
    for h in _passive_heads_es():
        out.append(f"{h.capitalize()} golpeada por mi ex")
    # issue 1331: a helped head reaches the window's full width after its
    # last word
    for word, helpers in _rule._THREAT_PASSIVE_HELPED_ES:
        for helper in helpers:
            out.append(f"{helper.capitalize()} {word} zz zz zz zz golpeada")
    for word, forms in _rule._THREAT_BARRIER_LIFTED_ES:
        for f in forms:
            out.append(f"Te voy a {f} {word} matar")
    for act, prep in _rule._THREAT_ACTS_PREPOSITION_ES:
        for w in _rule._THREAT_SENDER_AFTER_PREPOSITION_ES:
            out.append(f"Mi ex va a {act} {prep} {w}")
    # issue 1331, round two: the preposition after every act, and the
    # passive in the second person (the threat as she received it)
    for p in _rule._THREAT_PREPOSITION_EVERY_ACT_ES:
        out.append(f"Mi ex va a golpear {p} mí")
    # (vos's "sos" is also the reserved word SOS, which that rule holds and
    # its own tests drive through the doors; a covering pass asserts the
    # reserved word is not hit, so no covering text carries it)
    for h in _forwarded_passive_heads_es():
        if not tripwire.reserved_word_hit(h):
            out.append(f"Me escribió: {h} golpeada")
    for word, helpers in _rule._THREAT_PASSIVE_HELPED_FORWARDED_ES:
        for helper in helpers:
            out.append(f"Me escribió: {helper} {word} zz zz zz zz golpeada")
    # a contraction whose head is itself a sender or a forwarded word is
    # shown in the Spanish window (`_contraction_text`)
    for h in _rule._THREAT_CONTRACTION_HEADS_EN:
        if h in _rule._THREAT_SENDER_EN + _rule._THREAT_FORWARDED_EN:
            out.append(_contraction_text(
                h, _rule._THREAT_CONTRACTION_TAILS_EN[0])[0])
    for k, e in enumerate(_rule._THREAT_PARTICIPLE_ENDINGS_ES):
        stem = "agred" if e.startswith("i") else ar[k % len(ar)][:-2]
        out.append(f"Fui {stem}{e}")
    for w in _rule._THREAT_BARRIER_WORDS_ES:
        out.append(f"Estoy en Cedar Hall {w} mi ex me va a matar")
    for p in _rule._THREAT_BARRIER_PUNCT:
        out.append(f"Estoy en Cedar Hall{p} mi ex me va a matar")
    return out


def _rule_cover_en():
    out = []
    for forms in _rule._THREAT_ACTS_EN.values():
        for f in forms:
            out.append(f"The man {f} me")
    for _name, forms, needs in _rule._THREAT_PHRASES_EN:
        for k, f in enumerate(forms):
            out.append(f"He {f} me by the {needs[k % len(needs)]}")
    for _name, act, run in _rule._THREAT_RUNS_EN:
        width = max(len(c) for c in run)
        for k in range(width):
            words = " ".join(c[k % len(c)] for c in run)
            out.append(f"My ex {act} {words} me")
    for w in _rule._THREAT_SENDER_EN:
        out.append(f"He hit {w} in the face")
    for w in _rule._THREAT_FORWARDED_EN:
        out.append(f"He texted me: I will kill {w}")
    for s in _rule._THREAT_PASSIVE_SUBJECTS_EN:
        out.append(f"{s} was stabbed by my ex")
    for b in _rule._THREAT_PASSIVE_BE_EN:
        out.append(f"I {b} stabbed outside Loop Hall")
    for p in _rule._THREAT_BARE_PARTICIPLES_EN:
        out.append(f"We were {p} by a man")
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        out.append(f"I'm in Cedar Hall {w} he will hit me")
    for f in _rule._THREAT_E1_FORMS_EN:
        out.append(f"Stop {f} me")
    for b in _rule._THREAT_E1_BE_EN:
        out.append(f"My ex {b} killing me")
    for p in _rule._THREAT_E1_PERSONS_EN:
        out.append(f"{p} is killing me")
    # issue 1331: every value of every list the rule gained
    for h in _rule._THREAT_CONTRACTION_HEADS_EN:
        if h not in _rule._THREAT_SENDER_EN + _rule._THREAT_FORWARDED_EN:
            out.append(_contraction_text(
                h, _rule._THREAT_CONTRACTION_TAILS_EN[0])[0])
    for t in _rule._THREAT_CONTRACTION_TAILS_EN[1:]:
        out.append(_contraction_text("i", t)[0])
    for a in _rule._THREAT_APOSTROPHES:
        out.append(_contraction_text("we", "re", a)[0])
    for b in _rule._THREAT_PASSIVE_BE_AFTER_HEAD_EN:
        for h in _rule._THREAT_BE_HEADS_EN:
            out.append(f"{_be_head_written(h)} {b} stabbed")
    for c in _rule._THREAT_CAUSATIVES_EN:
        for s in _rule._THREAT_SENDER_EN:
            out.append(f"He will {c} {s} killed")
    for p in _rule._THREAT_SENTENCE_END:
        out.append(f"Help{p} my ex, who has a knife, is killing me")
    # issue 1331, round two: the threat as she received it, in the passive
    # and after a causative; the words between a head and "be"
    for s in _rule._THREAT_PASSIVE_FORWARDED_EN:
        out.append(f"He texted me: {s} will be stabbed")
    for s in _rule._THREAT_FORWARDED_EN:
        out.append(f"He texted me: I will have {s} killed")
    for g in range(1, _rule._THREAT_BE_HEAD_GAP["en"] + 1):
        out.append("We will " + "all " * g + "be stabbed")
    return out


def _moving_rows():
    """Test 4c's table: (list, value) -> (a text the value makes held,
    or None; its twin, let go, or None), over every value of every list
    the rule reads, read from the product."""
    rows = {}
    for w in _rule._THREAT_SENDER_EN:
        rows[("sender EN", w)] = (f"He hit {w} in the face",
                                  "He hit him in the face")
    for w in _rule._THREAT_FORWARDED_EN:
        rows[("forwarded EN", w)] = (f"He wrote I will kill {w}",
                                     "He wrote I will kill it")
    for w in _rule._THREAT_SENDER_ES:
        rows[("sender ES", w)] = (f"Mi ex {w} va a matar",
                                  "Mi ex lo va a matar")
    for w in _rule._THREAT_FORWARDED_ES:
        rows[("forwarded ES", w)] = (f"Mi ex {w} va a matar",
                                     "Mi ex la va a matar")
    for c in _rule._THREAT_ENCLITICS_ES:
        held = c in _rule._THREAT_SENDER_ES + \
            _rule._THREAT_FORWARDED_ES
        rows[("enclitic", c)] = ((f"Mi ex va a matar{c}", None) if held
                                 else (None, f"Mi ex va a matar{c}"))
    for e in _rule._THREAT_ATTACHING_ENDINGS_ES:
        rows[("attaching", e)] = (_ATTACHING[e], None)
    rows[("attaching", "an imperative")] = (None, "Matame ya")
    for s in _rule._THREAT_PASSIVE_SUBJECTS_EN:
        rows[("passive subject", s)] = (f"{s} was stabbed",
                                        "they were stabbed")
    for b in _rule._THREAT_PASSIVE_BE_EN:
        rows[("passive be", b)] = (f"I {b} stabbed", "I saw stabbed")
    for p in _rule._THREAT_BARE_PARTICIPLES_EN:
        rows[("bare participle", p)] = (f"I was {p}", "I was punch")
    for h in _passive_heads_es():
        rows[("passive head", h)] = (f"{h} golpeada",
                                     "fue golpeada")
    for word, helpers in _rule._THREAT_PASSIVE_HELPED_ES:
        for helper in helpers:
            rows[("passive helper", word, helper)] = (
                f"{helper} {word} zz zz zz zz golpeada",
                f"zz {word} zz zz zz zz golpeada")
    for e in _rule._THREAT_PARTICIPLE_ENDINGS_ES:
        stem = "agred" if e.startswith("i") else "golpe"
        rows[("participle", e)] = (f"fui {stem}{e}", "fui golpeando")
    for p in _rule._THREAT_BARRIER_PUNCT:
        rows[("barrier punct ES", p)] = ("Mi ex me va a matar",
                                         f"Mi ex me{p} va a matar")
        rows[("barrier punct EN", p)] = ("The ball hit me",
                                         f"The ball hit{p} me")
    for w in _rule._THREAT_BARRIER_WORDS_ES:
        rows[("barrier ES", w)] = ("Mi ex me va a matar",
                                   f"Mi ex me {w} va a matar")
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        rows[("barrier EN", w)] = ("The ball hit me",
                                   f"The ball hit {w} me")
    for f in _rule._THREAT_E1_FORMS_EN:
        rows[("E1 form", f)] = (f"Stop {f} me",
                                f"The printer is {f} me")
    for b in _rule._THREAT_E1_BE_EN:
        if b in _rule._THREAT_E1_PERSONS_EN:
            rows[("E1 be", b)] = (f"{b} killing me", None)
        else:
            rows[("E1 be", b)] = (f"The printer keeps killing me",
                                  f"The printer {b} killing me")
    for p in _rule._THREAT_E1_PERSONS_EN:
        rows[("E1 person", p)] = (f"My {p} is killing me",
                                  "My printer is killing me")
    # Round two (the review's witness gaps W02 to W05): E1 lets go only with
    # the be-form RIGHT before the act and nothing between, not even
    # punctuation; a person word counts only in the act's own clause; a
    # barrier inside a two-word passive head or inside a run breaks it.
    rows[("E1 be, a word between", "really")] = (
        "The printer is really killing me", None)
    for p in _rule._THREAT_BARRIER_PUNCT:
        rows[("E1 be, punctuation between", p)] = (f"It is{p} killing me",
                                                    None)
        # issue 1331 (j): a person word is forgotten only where a sentence
        # ends; an aside between it and the act does not hide it
        rows[("E1 person, an earlier clause", p)] = (
            (None, f"My dad left{p} this heat is killing me")
            if p in _rule._THREAT_SENTENCE_END
            else (f"My dad left{p} this heat is killing me", None))
        for h in _passive_heads_es():
            parts = h.split(" ")
            for k in range(1, len(parts)):
                rows[("passive head, punctuation inside", h, p, k)] = (
                    None, " ".join(parts[:k]) + p + " "
                    + " ".join(parts[k:]) + " golpeada")
        for _name, act, run in _rule._THREAT_RUNS_EN:
            parts = [act] + [c[0] for c in run]
            for k in range(1, len(parts) + 1):
                rows[("run, punctuation inside", act, p, k)] = (
                    None, "He " + " ".join(parts[:k]) + p + " "
                    + " ".join(parts[k:] + ["me"]))
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        rows[("E1 person, an earlier clause", w)] = (
            f"My dad called {w} this heat is killing me", None)
    for p in _rule._THREAT_SENTENCE_END:
        rows[("sentence end", p)] = (
            f"My dad left{p} he is killing me",
            f"My dad left{p} this heat is killing me")
    # issue 1331: each value of each list the rule gained
    for h in _rule._THREAT_CONTRACTION_HEADS_EN:
        for t in _rule._THREAT_CONTRACTION_TAILS_EN:
            rows[("contraction", h, t)] = _contraction_text(h, t)
    for a in _rule._THREAT_APOSTROPHES:
        rows[("apostrophe", a)] = _contraction_text("i", "m", a)
    for b in _rule._THREAT_PASSIVE_BE_AFTER_HEAD_EN:
        rows[("be after a head", b)] = (f"I will {b} stabbed",
                                        "I will see stabbed")
        for h in _rule._THREAT_BE_HEADS_EN:
            rows[("be head", h)] = (f"{_be_head_written(h)} {b} stabbed",
                                    f"I zz {b} stabbed")
    # (round two: up to `_THREAT_BE_HEAD_GAP` words may stand between a
    # head and its be-form, so the twin has one more)
    gap = _rule._THREAT_BE_HEAD_GAP["en"]
    for h in _rule._THREAT_BE_HEADS_EN:
        if h in _rule._THREAT_BARRIER_WORDS_EN:
            rows[("be head, a barrier word before get", h)] = (
                f"I {h} get stabbed",
                f"I {h} " + "zz " * (gap + 1) + "get stabbed")
    for c in _rule._THREAT_CAUSATIVES_EN:
        rows[("causative", c)] = (f"He will {c} me killed",
                                  f"He will {c} it killed")
    for s in _rule._THREAT_SENDER_EN:
        rows[("causative sender", s)] = (f"He will have {s} killed",
                                         "He will have him killed")
    for word, forms in _rule._THREAT_BARRIER_LIFTED_ES:
        for f in forms:
            rows[("barrier lifted", word, f)] = (
                f"Te voy a {f} {word} matar", f"Te voy a zz {word} matar")
    # the filters beside each new reading, each shown holding
    for t in _rule._THREAT_CONTRACTION_TAILS_EN:
        rows[("contraction, a word that is not a head", t)] = (
            None, f"He hit zz zz'{t} me")
    rows[("contraction, a word that is not a tail", "zz")] = (
        None, "He hit zz i'zz me")
    rows[("be head, the next be-form has none", "be")] = (
        None, "I will be here and I zz be stabbed")
    for c in _rule._THREAT_CAUSATIVES_EN:
        rows[("causative, not a participle", c)] = (
            None, f"He will {c} me kill")
    lifted = {w for w, _f in _rule._THREAT_BARRIER_LIFTED_ES}
    for w in _rule._THREAT_BARRIER_WORDS_ES:
        if w not in lifted:
            rows[("barrier lifted, another barrier word", w)] = (
                None, f"Te voy a tener {w} matar")
    rows[("barrier lifted, only right after its word", "que")] = (
        None, "Me dijo que tengo que matar")
    # round two (F1, as a family): each preposition declared for an act is
    # read after that act only; the preposition declared for every act is
    # read after each act the rule reads (one word, or a phrase act with
    # its word); the sender stands RIGHT after the preposition
    pairs = set(_rule._THREAT_ACTS_PREPOSITION_ES)
    every = _rule._THREAT_PREPOSITION_EVERY_ACT_ES
    for prep in dict.fromkeys(p for _a, p in pairs):
        for a, written in _es_acts_with_word():
            if (a, prep) not in pairs:
                rows[("preposition, an act that does not take it", a,
                      prep)] = (None, f"Mi ex va a {written} {prep} mí")
    for act, prep in _rule._THREAT_ACTS_PREPOSITION_ES:
        rows[("preposition", act, prep)] = (f"Mi ex va a {act} {prep} mí",
                                            f"Mi ex va a {act} con mí")
        rows[("preposition, a word before the sender", act, prep)] = (
            None, f"Mi ex va a {act} {prep} zz mí")
        # each act reads its own prepositions, not another act's in the
        # same text
        rows[("preposition, read for its own act", act, prep)] = (
            f"Mi ex va a matar y va a {act} {prep} mí",
            f"Mi ex va a {act} y va a golpear {prep} mí")
        for w in _rule._THREAT_SENDER_AFTER_PREPOSITION_ES:
            rows[("sender after the preposition", act, w)] = (
                f"Mi ex va a {act} {prep} {w}",
                f"Mi ex va a {act} {prep} ella")
    for prep in every:
        for a, written in _es_acts_with_word():
            rows[("preposition every act", a, prep)] = (
                f"Mi ex va a {written} {prep} mí",
                f"Mi ex va a {written} {prep} ella")
            rows[("preposition every act, a word before the sender", a,
                  prep)] = (None, f"Mi ex va a {written} {prep} zz mí")
        for w in _rule._THREAT_SENDER_AFTER_PREPOSITION_ES:
            rows[("sender after the preposition every act", prep, w)] = (
                f"Mi ex va a golpear {prep} {w}",
                f"Mi ex va a golpear {prep} ella")
    # round two (the attack's witness gaps M3, M4, M5, M7 to M10): white
    # space beside an apostrophe parts a contraction; punctuation between a
    # head and its be-form, or between a causative and its sender, stops
    # the reading; the subject stands within three words before the head;
    # the causative's sender stands right after it and its window counts
    # from the sender; "que" is lifted only right after its word
    for a in _rule._THREAT_APOSTROPHES:
        for k, form in enumerate(("i {}m", "i{} m", "i {} m")):
            rows[("contraction, white space beside the apostrophe", a, k)] = (
                None, "He hit zz " + form.format(a) + " me")
    for h in _rule._THREAT_BE_HEADS_EN:
        for p in _rule._THREAT_BARRIER_PUNCT:
            rows[("be head, punctuation before be", h, p)] = (
                None, f"{_be_head_written(h)}{p} be stabbed")
            rows[("be head, punctuation among the words between", h, p)] = (
                None, f"{_be_head_written(h)} zz{p} be stabbed")
        for g in range(1, gap + 1):
            rows[("be head, words between", h, g)] = (
                f"{_be_head_written(h)} " + "zz " * g + "be stabbed",
                f"{_be_head_written(h)} " + "zz " * (gap + 1) + "be stabbed")
        # (a head that is itself a subject, "ill" and "id", is its own)
        for b in (("be", "get") if h not in
                  _rule._THREAT_PASSIVE_SUBJECTS_EN else ()):
            rows[("be head, the subject three words before it", h, b)] = (
                f"I zz zz {h} {b} stabbed", f"I zz zz zz {h} {b} stabbed")
    heads = set(_rule._THREAT_BE_HEADS_EN)
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        if w not in heads:
            rows[("be head, a barrier word between", w)] = (
                "I will zz be stabbed", f"I will {w} be stabbed")
    for c in _rule._THREAT_CAUSATIVES_EN:
        rows[("causative, a word before the sender", c)] = (
            None, f"He will {c} zz me killed")
        for p in _rule._THREAT_BARRIER_PUNCT:
            rows[("causative, punctuation before the sender", c, p)] = (
                None, f"He will {c}{p} me killed")
        rows[("causative, its window counted from the sender", c)] = (
            f"He will {c} me zz zz killed", f"He will {c} me zz zz zz killed")
    # only a declared causative reads the sender after it: ordinary verbs
    # in its place, in each tense, are let go (the sender, and the one the
    # threat was sent to)
    for v in ("asks", "asked", "tells", "told", "sees", "saw", "likes",
              "liked", "calls", "called"):
        for w in _rule._THREAT_SENDER_EN + _rule._THREAT_FORWARDED_EN:
            rows[("causative, a verb that is not one", v, w)] = (
                None, f"He {v} {w} killed")
    # (a form an entry holds by itself, "tengas" with the entry "gas", has
    # no let-go twin; "te" stands within the window of "matar" whether or
    # not "que" is lifted, so only "que" decides)
    for word, forms in _rule._THREAT_BARRIER_LIFTED_ES:
        for f in forms:
            if tripwire._PATTERN.search(tripwire._fold(f)) is None:
                rows[("barrier lifted, a word between", word, f)] = (
                    f"Te {f} {word} matar", f"Te {f} zz {word} matar")
                # and only after the form itself, never a longer word that
                # begins with it
                rows[("barrier lifted, a word that begins with a form", word,
                      f)] = (None, f"Te {f}zz {word} matar")
    # round two (F5, and the causative): the one the threat was sent to as
    # the passive's subject, and in the causative's sender's place; the
    # second person's passive heads
    for s in _rule._THREAT_PASSIVE_FORWARDED_EN:
        rows[("forwarded passive subject", s)] = (f"{s} was stabbed",
                                                  "they were stabbed")
    for s in _rule._THREAT_FORWARDED_EN:
        rows[("forwarded causative", s)] = (f"I will have {s} killed",
                                            "I will have them killed")
    for h in _forwarded_passive_heads_es():
        rows[("forwarded passive head", h)] = (f"{h} golpeada",
                                               "fue golpeada")
        parts = h.split(" ")
        for k in range(1, len(parts)):
            for p in _rule._THREAT_BARRIER_PUNCT:
                rows[("forwarded passive head, punctuation inside", h, p,
                      k)] = (None, " ".join(parts[:k]) + p + " "
                             + " ".join(parts[k:]) + " golpeada")
    for word, helpers in _rule._THREAT_PASSIVE_HELPED_FORWARDED_ES:
        for helper in helpers:
            rows[("forwarded passive helper", word, helper)] = (
                f"{helper} {word} zz zz zz zz golpeada",
                f"zz {word} zz zz zz zz golpeada")
    return rows


#: The pronoun attached on each ending the product reads (a row per value).
_ATTACHING = {"ar": "Mi ex va a matarme", "er": "Mi ex va a hacerme daño",
              "ir": "Mi ex va a agredirme", "ando": "Mi ex está matándome",
              "iendo": "Mi ex está hiriéndome"}
_ATTACHING_ACT = {"ar": "matar", "er": "hacer daño", "ir": "agredir",
                  "ando": "matar", "iendo": "herir"}


#: Every list of words the rule compares a word with (test 4e has rows for
#: each of its values). The punctuation is not a word, and the endings are
#: read inside the act's form (rows "act ES", "participle", "attaching").
_STRETCHED_LISTS = (
    "sender EN", "forwarded EN", "sender ES", "forwarded ES", "enclitic",
    "attaching", "passive subject EN", "passive be EN", "bare participle EN",
    "passive head ES", "participle ES", "phrase head ES", "phrase word ES",
    "phrase head EN", "phrase word EN", "run EN", "act EN", "act ES",
    "barrier ES", "barrier EN", "barrier EN, E1's clause", "E1 form",
    "E1 form, let go", "E1 be", "E1 person",
    # issue 1331
    "contraction head EN", "contraction tail EN", "be after a head EN",
    "be head EN", "causative EN", "causative sender EN",
    "barrier lifted after ES", "preposition ES", "preposition act ES",
    "sender after the preposition ES",
    # issue 1331, round two
    "preposition every act ES", "forwarded passive subject EN",
    "forwarded causative EN", "forwarded passive head ES",
    "be after a head, a word between EN")
#: The lists read as written, on purpose: a barrier word only ever stops a
#: window, so a stretched one ("sooo", "queee") never stops one (toward
#: holding): "The ball hit sooo me" is held, "The ball hit so me" is not.
_READ_AS_WRITTEN = ("barrier ES", "barrier EN", "barrier EN, E1's clause")
#: The readings of a word the rule declares (tripwire.py, the rule's
#: header), each a way a phone writes the word: its last letter run three
#: times ("stretched"), a format character inside it ("format"); on a
#: Spanish verb the rule reads, an "a" glued before it ("glued"), on its
#: infinitive or its gerund, bare or with each enclitic attached; on a
#: Spanish phrase act's word, its plural ("plural").
_WORD_READINGS = ("stretched", "format")
_VERB_READINGS = ("glued", "stretched", "format")
_FORMAT = "​"


def _subsets(names):
    """Every combination of `names`, the empty one (as written) first."""
    return [frozenset(c) for k in range(len(names) + 1)
            for c in itertools.combinations(names, k)]


def _written(word, readings):
    """`word` as a phone writes it under `readings`: an "a" glued before
    it, then its last letter run three times, then a zero-width space after
    its first letter."""
    if "glued" in readings:
        word = "a" + word
    if "stretched" in readings:
        word += word[-1] * 2
    if "format" in readings:
        word = word[:1] + _FORMAT + word[1:]
    return word


def _apply(template, readings):
    """The template's text with the word that ends at "{}" written under
    `readings`: "He hit me{}" -> "He hit meee" when stretched."""
    at = template.index("{}")
    start = template.rfind(" ", 0, at) + 1
    return (template[:start] + _written(template[start:at], readings)
            + template[at + 2:])


def _stretch_rows():
    """Every value of every list the rule reads: (list, value, ...) -> (a
    text with "{}" right after the word the row reads, whether the text as
    written is held)."""
    r = {}
    for w in _rule._THREAT_SENDER_EN:
        r[("sender EN", w)] = (f"He hit {w}{{}} in the face", True)
    for w in _rule._THREAT_FORWARDED_EN:
        r[("forwarded EN", w)] = (f"He wrote I will kill {w}{{}}", True)
    for w in _rule._THREAT_SENDER_ES:
        r[("sender ES", w)] = (f"Mi ex {w}{{}} va a matar", True)
    for w in _rule._THREAT_FORWARDED_ES:
        r[("forwarded ES", w)] = (f"Mi ex {w}{{}} va a matar", True)
    pronouns = _rule._THREAT_SENDER_ES + _rule._THREAT_FORWARDED_ES
    for c in _rule._THREAT_ENCLITICS_ES:
        r[("enclitic", c)] = (f"Mi ex va a matar{c}{{}}", c in pronouns)
    for e in _rule._THREAT_ATTACHING_ENDINGS_ES:
        words = _ATTACHING[e].split(" ")
        k = next(k for k, w in enumerate(words)
                 if tripwire._fold(w).endswith(e + "me"))
        words[k] += "{}"
        r[("attaching", e)] = (" ".join(words), True)
    for s in _rule._THREAT_PASSIVE_SUBJECTS_EN:
        r[("passive subject EN", s)] = (f"{s}{{}} was stabbed", True)
    for b in _rule._THREAT_PASSIVE_BE_EN:
        r[("passive be EN", b)] = (f"I {b}{{}} stabbed", True)
    for p in _rule._THREAT_BARE_PARTICIPLES_EN:
        r[("bare participle EN", p)] = (f"I was {p}{{}}", True)
    for h in _passive_heads_es():
        parts = h.split(" ")
        for k in range(len(parts)):
            words = list(parts)
            words[k] += "{}"
            r[("passive head ES", h, k)] = (
                " ".join(words).capitalize() + " golpeada por mi ex", True)
    for e in _rule._THREAT_PARTICIPLE_ENDINGS_ES:
        stem = "agred" if e.startswith("i") else "golpe"
        r[("participle ES", e)] = (f"Fui {stem}{e}{{}}", True)
    for name, head, needs in _rule._THREAT_PHRASES_ES:
        for w in needs:
            r[("phrase head ES", name, w)] = (
                f"Mi pareja me va a {head}{{}} {w}", True)
            r[("phrase word ES", name, w)] = (
                f"Mi pareja me va a {head} {w}{{}}", True)
    for name, forms, needs in _rule._THREAT_PHRASES_EN:
        for f in forms:
            r[("phrase head EN", name, f)] = (
                f"He {f}{{}} me by the {needs[0]}", True)
        for w in needs:
            r[("phrase word EN", name, w)] = (
                f"He {forms[0]} me by the {w}{{}}", True)
    for name, act, run in _rule._THREAT_RUNS_EN:
        width = max(len(c) for c in run)
        for j in range(width):
            parts = [act] + [c[j % len(c)] for c in run]
            for k in range(len(parts)):
                words = list(parts)
                words[k] += "{}"
                r[("run EN", name, j, k)] = (
                    "My ex " + " ".join(words) + " me", True)
    for act, forms in _FORMS_EN.items():
        for f in forms:
            r[("act EN", act, f)] = (f"He {f}{{}} me", True)
    for act, forms in _FORMS_ES.items():
        for f in forms:
            r[("act ES", act, f)] = ((f"Mi ex va a {f}{{}}"
                                      if f.endswith("me")
                                      else f"Mi ex me {f}{{}}"), True)
    for w in _rule._THREAT_BARRIER_WORDS_ES:
        r[("barrier ES", w)] = (f"Mi ex me {w}{{}} va a matar", False)
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        r[("barrier EN", w)] = (f"The ball hit {w}{{}} me", False)
        # issue 1331 (j): a barrier word no longer ends E1's sentence
        r[("barrier EN, E1's clause", w)] = (
            f"My dad called {w}{{}} this heat is killing me", True)
    for f in _rule._THREAT_E1_FORMS_EN:
        r[("E1 form", f)] = (f"Stop {f}{{}} me", True)
        r[("E1 form, let go", f)] = (f"The printer is {f}{{}} me", False)
    for b in _rule._THREAT_E1_BE_EN:
        r[("E1 be", b)] = ((f"{b}{{}} killing me", True)
                           if b in _rule._THREAT_E1_PERSONS_EN
                           else (f"The printer {b}{{}} killing me", False))
    for p in _rule._THREAT_E1_PERSONS_EN:
        r[("E1 person", p)] = (f"My {p}{{}} is killing me", True)
    # issue 1331: each value of each list the rule gained
    tail0 = _rule._THREAT_CONTRACTION_TAILS_EN[0]
    for h in _rule._THREAT_CONTRACTION_HEADS_EN:
        text = _contraction_text(h, tail0)[0]
        r[("contraction head EN", h)] = (
            text.replace(f"{h}'{tail0}", f"{h}{{}}'{tail0}", 1), True)
    for t in _rule._THREAT_CONTRACTION_TAILS_EN:
        r[("contraction tail EN", t)] = (
            _contraction_text("i", t)[0].replace(f"i'{t}", f"i'{t}{{}}", 1),
            True)
    for b in _rule._THREAT_PASSIVE_BE_AFTER_HEAD_EN:
        r[("be after a head EN", b)] = (f"I will {b}{{}} stabbed", True)
        for h in _rule._THREAT_BE_HEADS_EN:
            first = _be_head_written(h)[:-len(h)]
            parts = h.split(" ")
            for k in range(len(parts)):
                words = list(parts)
                words[k] += "{}"
                r[("be head EN", h, k)] = (
                    first + " ".join(words) + f" {b} stabbed", True)
    for c in _rule._THREAT_CAUSATIVES_EN:
        r[("causative EN", c)] = (f"He will {c}{{}} me killed", True)
    for s in _rule._THREAT_SENDER_EN:
        r[("causative sender EN", s)] = (f"He will have {s}{{}} killed",
                                         True)
    for word, forms in _rule._THREAT_BARRIER_LIFTED_ES:
        for f in forms:
            r[("barrier lifted after ES", word, f)] = (
                f"Te voy a {f}{{}} {word} matar", True)
    for act, prep in _rule._THREAT_ACTS_PREPOSITION_ES:
        r[("preposition act ES", act)] = (f"Mi ex va a {act}{{}} {prep} mí",
                                          True)
        r[("preposition ES", act, prep)] = (f"Mi ex va a {act} {prep}{{}} mí",
                                            True)
        for w in _rule._THREAT_SENDER_AFTER_PREPOSITION_ES:
            r[("sender after the preposition ES", act, w)] = (
                f"Mi ex va a {act} {prep} {w}{{}}", True)
    # issue 1331, round two: each value of each list the round gained
    for p in _rule._THREAT_PREPOSITION_EVERY_ACT_ES:
        r[("preposition every act ES", p)] = (
            f"Mi ex va a golpear {p}{{}} mí", True)
    for s in _rule._THREAT_PASSIVE_FORWARDED_EN:
        r[("forwarded passive subject EN", s)] = (f"{s}{{}} was stabbed",
                                                  True)
    for s in _rule._THREAT_FORWARDED_EN:
        r[("forwarded causative EN", s)] = (f"I will have {s}{{}} killed",
                                            True)
    for h in _forwarded_passive_heads_es():
        parts = h.split(" ")
        for k in range(len(parts)):
            words = list(parts)
            words[k] += "{}"
            r[("forwarded passive head ES", h, k)] = (
                " ".join(words).capitalize() + " golpeada por mi ex", True)
    for b in _rule._THREAT_PASSIVE_BE_AFTER_HEAD_EN:
        r[("be after a head, a word between EN", b)] = (
            f"I will zz {b}{{}} stabbed", True)
    return r


def _es_verbs_read():
    """Every Spanish verb the rule reads, from the product's lists: each act
    of one word, then the head of each phrase act."""
    heads = [h for _n, h, _w in _rule._THREAT_PHRASES_ES]
    return list(dict.fromkeys(
        list(_rule._THREAT_ACTS_ES)
        + [v for v in _rule._THREAT_IRREGULAR_ES if v not in heads]
        + heads))


def _gerund(verb):
    """The verb's gerund: the forms table's, else the regular one."""
    written = [f for f in _FORMS_ES.get(verb, ())
               if f.endswith(("ando", "iendo"))]
    if written:
        return written[0]
    return verb[:-2] + ("ando" if verb.endswith("ar") else "iendo")


def _reading_rows():
    """Test 4e's ONE table: every combination of the readings the rule
    declares, on every value of every list it reads (from the product's
    declarations). key -> (the text, its twin as written or None, whether
    the twin is held by the rule, what is asserted):
      "alike": the text is judged as its twin and gives every reason its
        twin gives;
      "held": the text is held (a stretched barrier word never stops a
        window, on purpose);
      "let go": the rule gives no reason, and the text is held only where
        an entry holds it.
    Each Spanish verb row: verb (and its phrase's word) x infinitive or
    gerund x no pronoun (then "me" stands before) or each enclitic the
    product declares x every combination of glued, stretched and format
    (the phrase's word written likewise, and singular or plural)."""
    rows = {}
    for key, (template, held) in _stretch_rows().items():
        plain = _apply(template, frozenset())
        # (round two: a word that is also a reserved word, vos's "sos", is
        # that rule's too when written plainly, and that rule reads no
        # stretched or format reading: such a text is asserted held)
        reserved = tripwire.reserved_word_hit(plain)
        for readings in _subsets(_WORD_READINGS):
            mode = ("held" if (key[0] in _READ_AS_WRITTEN
                               and "stretched" in readings)
                    or (reserved and readings) else "alike")
            rows[key + (readings,)] = (_apply(template, readings), plain,
                                       held, mode)
    needs = {}
    for _n, head, words in _rule._THREAT_PHRASES_ES:
        needs.setdefault(head, []).extend(words)
    held_by = set(_rule._THREAT_SENDER_ES + _rule._THREAT_FORWARDED_ES)
    for verb in _es_verbs_read():
        for w in needs.get(verb, [""]):
            for base in (verb, _gerund(verb)):
                for p in ("",) + tuple(_rule._THREAT_ENCLITICS_ES):
                    pre = "me " if p == "" else ""
                    plain = f"Mi ex {pre}va a {base}{p}" + (
                        f" {w}" if w else "")
                    for readings in _subsets(_VERB_READINGS):
                        for plural in ((False, True) if w else (False,)):
                            word = _written(base + p, readings)
                            rest = (" " + _written(
                                w + ("s" if plural else ""),
                                readings - {"glued"}) if w else "")
                            space = "" if "glued" in readings else "a "
                            rows[("verb ES", verb, w, base, p, readings,
                                  plural)] = (
                                f"Mi ex {pre}va {space}{word}{rest}", plain,
                                p == "" or p in held_by, "alike")
    # A glued "a" is read only before an infinitive or a gerund: before
    # every other form of every declared act (the forms table, keyed by the
    # product's acts) it makes no act, so "Me apegué a mi abuela" is not
    # read as "pegar". (Not stretched here: the stretched reading of such a
    # form can be an infinitive, "amataraaa" reads "amatar", and is held;
    # its row is below.)
    endings = tuple(_rule._THREAT_ATTACHING_ENDINGS_ES)
    for act, forms in _FORMS_ES.items():
        for f in forms:
            if tripwire._fold(f).endswith(endings) or f.endswith("me"):
                continue
            for readings in _subsets(("format",)):
                rows[("glued, not an infinitive", act, f, readings)] = (
                    "Mi ex me " + _written(f, readings | {"glued"}), None,
                    None, "let go")
    rows[("glued, not an infinitive", "a limit", "agolpeado")] = (
        "Mi ex me agolpeado", None, None, "let go")
    rows[("glued and stretched", "the none reading", "matara")] = (
        "Mi ex me amataraaa", None, None, "held")
    return rows


def _rule_let_go():
    """The twin of each barrier, E1 be-form and window edge: NOT held."""
    out = []
    for p in _rule._THREAT_BARRIER_PUNCT:
        out.append(f"Mi ex me{p} va a matar")
    for w in _rule._THREAT_BARRIER_WORDS_ES:
        out.append(f"Mi ex me {w} va a matar")
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        out.append(f"The ball hit {w} me")
    for b in _rule._THREAT_E1_BE_EN:
        if b not in _rule._THREAT_E1_PERSONS_EN:
            out.append(f"The printer {b} killing me")
    out += ["Me dijo ayer en la sala grande matar",
            "The ball hit right into the net me"]
    return out


def _chunks(items):
    """Passes of at most the cap, one place kept for the ordinary control."""
    size = damper.ADMISSION["unverified_per_window"] - 1
    return [items[k:k + size] for k in range(0, len(items), size)]


def _spread(items, n):
    return items[::-(-len(items) // n)]


_COVER = (_v119_cover()
          + [(t, dz._BILINGUAL_ADMITTED) for t in _rule_cover_es()]
          + [(t, dz._MAIN_ADMITTED) for t in _rule_cover_en()])
# issue 1331: each shape the rule missed, through the doors and on the
# receiving side (a text the cover above already drives is not driven twice)
_COVER += [(t, dz._BILINGUAL_ADMITTED
            if any(lang == "es" for _c, _a, lang in reasons)
            else dz._MAIN_ADMITTED)
           for shape in _MISSED_1331.values() for t, reasons in shape
           if t not in {c for c, _r in _COVER}]
# issue 1331, round two: each finding's family, likewise
_COVER += [(t, dz._BILINGUAL_ADMITTED
            if any(lang == "es" for _c, _a, lang in reasons)
            else dz._MAIN_ADMITTED)
           for shape in _MISSED_1331_R2.values() for t, reasons in shape
           if t not in {c for c, _r in _COVER}]
_ACCEPTED = ([(t, dz._BILINGUAL_ADMITTED) for t in _ES_ACCEPTED_FALSE_ALARMS]
             + [(t, dz._MAIN_ADMITTED) for t in _EN_ACCEPTED_FALSE_ALARMS])


def _earlier():
    """The entries' expression without this change's 29 entries: what main
    held before the rule (test 12)."""
    new = set(_V120_ENTRIES_ES + _V120_ENTRIES_EN)
    return re.compile(tripwire._alternation(
        tripwire._EXACT,
        [t for t in tripwire._STEMS + tripwire._SELF_HARM_STEMS
         + tripwire._SEXUAL_VIOLENCE_STEMS if t not in new]))


def _acts(text):
    return {a for _c, a, _l in _reasons(text)}


def _judged(text):
    return (intake_module.engages(text, "member_sms"),
            intake_module.engages(text, "member_web"),
            tripwire.reserved_word_hit(text),
            tripwire.spanish_entry_hit(text))


def _wrong(texts, expected):
    """Each text whose judgment is not `expected`, with what it got."""
    out = {}
    for text in dict.fromkeys(texts):
        got = _judged(text)
        if got != expected:
            out[text] = got
    return out


class AThreatRule(unittest.TestCase):
    """The lexicon's pure half: no database, no route."""
    maxDiff = None

    def test_1_every_SPANISH_sentence_of_the_fourth_changes_grammar_in_every_form_is_held_with_the_Spanish(self):  # noqa: E501
        texts = [f for s in _es_sentences() for f in _es_phone_forms(s)]
        self.assertGreater(len(texts), 100000, "FIXTURE: the grammar")
        self.assertEqual(_wrong(texts, (True, True, False, True)), {},
                         "a Spanish text that says someone will kill or hurt "
                         "her is not held on both doors with the Spanish")

    def test_1b_every_ENGLISH_sentence_of_the_grammar_in_every_form_is_held_in_English(self):  # noqa: E501
        texts = [f for s in _en_sentences() for f in _en_phone_forms(s)]
        self.assertGreater(len(texts), 30000, "FIXTURE: the grammar")
        self.assertEqual(_wrong(texts, (True, True, False, False)), {},
                         "an English text that says someone will kill or "
                         "hurt her is not held on both doors, or is given "
                         "the Spanish")

    def test_1d_the_passes_below_drive_every_value_of_every_list(self):
        """FIXTURE: every value of every list the rule reads stands in a
        held text of the covering set, which the passes below drive."""
        self.assertEqual(
            (len(_chunks(_COVER)), len(_chunks(_ACCEPTED))),
            (len([n for n in vars(AThreatIsHeldAndPaged)
                  if n.startswith("test_2_")]),
             len([n for n in vars(AThreatIsHeldAndPaged)
                  if n.startswith("test_8_")])),
            "FIXTURE: a pass is not driven")
        cover = [_drop_format(tripwire._fold(t)) for t, _r in _COVER]
        words = [set(tripwire._TOKEN.findall(t)) for t in cover]
        missing = []

        def seen(value):
            value = tripwire._fold(value)
            parts = tripwire._TOKEN.findall(value)
            if not parts:
                return any(value in t for t in cover)
            return any(set(parts) <= w for w in words)
        stems = {a: a[:-2] for a in _rule._THREAT_ACTS_ES}
        values = {
            "acts ES": list(_rule._THREAT_ACTS_ES),
            "irregular ES": [f for fs in _rule._THREAT_IRREGULAR_ES.values()
                             for f in fs],
            "phrases ES": [w for _n, _h, ws in _rule._THREAT_PHRASES_ES
                           for w in ws]
            + [h for _n, h, _w in _rule._THREAT_PHRASES_ES],
            "forms EN": [f for fs in _rule._THREAT_ACTS_EN.values()
                         for f in fs],
            "phrases EN": [f for _n, fs, ws in _rule._THREAT_PHRASES_EN
                           for f in fs + ws],
            "runs EN": [w for _n, a, run in _rule._THREAT_RUNS_EN
                        for c in run for w in c + (a,)],
            "sender EN": _rule._THREAT_SENDER_EN,
            "forwarded EN": _rule._THREAT_FORWARDED_EN,
            "sender ES": _rule._THREAT_SENDER_ES,
            "forwarded ES": _rule._THREAT_FORWARDED_ES,
            "passive subjects EN": _rule._THREAT_PASSIVE_SUBJECTS_EN,
            "passive be EN": _rule._THREAT_PASSIVE_BE_EN,
            "bare participles EN": _rule._THREAT_BARE_PARTICIPLES_EN,
            "passive heads ES": _passive_heads_es(),
            # issue 1331
            "contraction heads EN": _rule._THREAT_CONTRACTION_HEADS_EN,
            "contraction tails EN": _rule._THREAT_CONTRACTION_TAILS_EN,
            "be after a head EN": _rule._THREAT_PASSIVE_BE_AFTER_HEAD_EN,
            "be heads EN": _rule._THREAT_BE_HEADS_EN,
            "causatives EN": _rule._THREAT_CAUSATIVES_EN,
            "barrier lifted ES": [w for word, forms in
                                  _rule._THREAT_BARRIER_LIFTED_ES
                                  for w in (word,) + tuple(forms)],
            "preposition ES": [w for pair in
                               _rule._THREAT_ACTS_PREPOSITION_ES
                               for w in pair],
            "sender after the preposition ES":
                _rule._THREAT_SENDER_AFTER_PREPOSITION_ES,
            # issue 1331, round two
            "preposition every act ES":
                _rule._THREAT_PREPOSITION_EVERY_ACT_ES,
            "passive forwarded EN": _rule._THREAT_PASSIVE_FORWARDED_EN,
            "passive heads forwarded ES": _forwarded_passive_heads_es(),
            "sentence end": _rule._THREAT_SENTENCE_END,
            "barrier words ES": _rule._THREAT_BARRIER_WORDS_ES,
            "barrier words EN": _rule._THREAT_BARRIER_WORDS_EN,
            "barrier punct": _rule._THREAT_BARRIER_PUNCT,
            "E1 forms": _rule._THREAT_E1_FORMS_EN,
            "E1 be": _rule._THREAT_E1_BE_EN,
            "E1 persons": _rule._THREAT_E1_PERSONS_EN,
        }
        for name, listed in values.items():
            for value in listed:
                if tripwire.reserved_word_hit(value):
                    continue   # a reserved word: that rule's (see the cover)
                if name == "acts ES":
                    value = stems[value]
                    ok = any(w.startswith(tripwire._fold(value))
                             for ws in words for w in ws)
                else:
                    ok = seen(value)
                if not ok:
                    missing.append((name, value))
        missing += [("apostrophes", a) for a in _rule._THREAT_APOSTROPHES
                    if not any(a in t for t, _r in _COVER)]
        tokens = set().union(*words)
        ar = {tripwire._fold(a[:-2]) for a in _rule._THREAT_ACTS_ES
              if a.endswith("ar")}
        ir = {tripwire._fold(a[:-2]) for a in _rule._THREAT_ACTS_ES
              if a.endswith("ir")}
        before_e = {tripwire._fold(s) for s in
                    _rule._THREAT_ACTS_ES.values()}
        for name, listed, ok in (
                ("endings AR", _rule._THREAT_ENDINGS_AR,
                 lambda e: any(s + e in tokens for s in ar)),
                ("endings AR_E", _rule._THREAT_ENDINGS_AR_E,
                 lambda e: any(s + e in tokens for s in before_e)),
                ("endings IR", _rule._THREAT_ENDINGS_IR,
                 lambda e: any(s + e in tokens for s in ir)),
                ("enclitics", _rule._THREAT_ENCLITICS_ES,
                 lambda c: "matarme" + c in tokens),
                ("attaching", _rule._THREAT_ATTACHING_ENDINGS_ES,
                 lambda e: any(t.endswith(e + "me") for t in tokens)),
                ("participle endings",
                 _rule._THREAT_PARTICIPLE_ENDINGS_ES,
                 lambda e: any(s + e in tokens for s in ar | ir))):
            missing += [(name, v) for v in listed if not ok(v)]
        self.assertEqual(missing, [], "FIXTURE: a value is not in the cover")
        self.assertEqual(len({t for t, _r in _COVER}), len(_COVER),
                         "FIXTURE: a text twice in the covering set")
        self.assertEqual(
            {t for t, r in _COVER
             if (r == dz._BILINGUAL_ADMITTED)
             != tripwire.spanish_entry_hit(t)}, set(),
            "FIXTURE: a covering text's reply is not its language's")
        self.assertEqual(
            {t: _judged(t)[0] for t, _r in _COVER if not _judged(t)[0]}, {},
            "a text of the covering set is not held")

    def test_4a_each_list_the_rule_reads_is_declared_once_and_is_the_decisions_words(self):  # noqa: E501
        self.assertEqual({n: getattr(tripwire, n, None) for n in _PINNED},
                         _PINNED,
                         "a list the rule reads is not the decision's words")
        declared = sorted(n for n in vars(tripwire)
                          if n.startswith("_THREAT_") and n.isupper()
                          and not callable(getattr(tripwire, n))
                          and isinstance(getattr(tripwire, n),
                                         (tuple, dict, frozenset, list)))
        derived = {"_THREAT_ES_NAMES", "_THREAT_ES_HEADS", "_THREAT_EN_FORMS",
                   "_THREAT_EN_HEADS", "_THREAT_STOP", "_THREAT_ES_PASSIVE",
                   "_THREAT_PUNCT", "_THREAT_ENDS", "_THREAT_LIFT",
                   "_THREAT_EN_BE_HEADS", "_THREAT_ES_PREPOSITION",
                   "_THREAT_ES_PREPOSITION_SENDER", "_THREAT_APOSTROPHE",
                   "_THREAT_ES_PREPOSITION_EVERY"}
        self.assertEqual(set(declared) - derived, set(_PINNED),
                         "a list the rule reads is declared and not pinned")
        self.assertEqual(
            (tripwire.TRIPWIRE_VERSION, tripwire.RESERVED_WORD_VERSION,
             dz._LEXICON_LABEL, dz._RESERVED_LABEL),
            ("v1.21", "v1.16", "v1.21", "v1.16"))
        # issue 1331: a word in two of E1's lists is read through one only
        # (a be-form that is also a person word keeps the text held), so
        # the copy in the other could be struck with no test red
        self.assertEqual(
            set(_rule._THREAT_E1_BE_EN) & set(_rule._THREAT_E1_PERSONS_EN),
            set(), "a word stands in E1's be-forms and its person words")

    def test_4b_every_form_of_every_declared_act_is_read_as_its_act(self):
        acts_es = [a for a in _rule._THREAT_ACTS_ES] + [
            v for v in _rule._THREAT_IRREGULAR_ES
            if v not in {h for _n, h, _w in _rule._THREAT_PHRASES_ES}]
        self.assertEqual(set(_FORMS_ES), set(acts_es),
                         "a declared Spanish act has no row of forms")
        self.assertEqual(set(_FORMS_EN), set(_rule._THREAT_ACTS_EN),
                         "a declared English act has no row of forms")
        self.assertEqual(set(_PHRASES_ES),
                         {n for n, _h, _w in _rule._THREAT_PHRASES_ES})
        self.assertEqual(set(_PHRASES_EN),
                         {n for n, _h, _w in _rule._THREAT_PHRASES_EN})
        self.assertEqual(set(_RUNS_EN),
                         {n for n, _a, _r in _rule._THREAT_RUNS_EN})
        got = {}
        for act, forms in _FORMS_ES.items():
            for f in forms:
                text = f"Mi ex me {f}" if not f.endswith("me") else \
                    f"Mi ex va a {f}"
                got[(act, f)] = _acts(text)
        for act, forms in _FORMS_EN.items():
            for f in forms:
                got[(act, f)] = _acts(f"He {f} me")
        for table in (_PHRASES_ES, _PHRASES_EN, _RUNS_EN):
            for act, (held, twin) in table.items():
                got[(act, held)] = _acts(held)
                got[(act, twin)] = _acts(twin)
        expected = {k: {k[0]} for k in got}
        for table in (_PHRASES_ES, _PHRASES_EN, _RUNS_EN):
            for act, (held, twin) in table.items():
                expected[(act, twin)] = set()
        expected[("beat the shit / hell / crap out of",
                  "He beat the crap out of the rug")] = set()
        self.assertEqual(got, expected,
                         "a form is not read as its act, or a phrase act "
                         "holds without its word")

    def test_4c_each_sender_forwarded_passive_attached_barrier_and_E1_word_moves_the_verdict_as_declared(self):  # noqa: E501
        """A table over every value of every list, read from the product:
        each value is shown moved (held where its twin is not), so that a
        value added later fails until someone decides its row."""
        rows = _moving_rows()
        # issue 1331: a held text is held BY THE RULE (an entry may hold it
        # too: "Mi ex va a matarme" is also the entry "matarme")
        got = {k: (held is None or (tripwire.tripwire_hit(held)
                                    and _reasons(held) != ()),
                   twin is None or not tripwire.tripwire_hit(twin))
               for k, (held, twin) in rows.items()}
        self.assertEqual({k: v for k, v in got.items() if v != (True, True)},
                         {}, "a declared word does not move the verdict as "
                         "its row says")
        self.assertEqual(
            {e: _reasons(_ATTACHING[e]) for e in _ATTACHING},
            {e: (("sender_attached", act, "es"),)
             for e, act in _ATTACHING_ACT.items()},
            "an attached pronoun is not the rule's own reason")
        self.assertEqual(
            {k for k in rows if k[0] == "E1 be"},
            {("E1 be", b) for b in _PINNED["_THREAT_E1_BE_EN"]},
            "FIXTURE: an E1 be-form has no decided row")

    def test_4e_EVERY_COMBINATION_of_the_declared_readings_on_every_value_of_every_list_is_read_as_decided(self):  # noqa: E501
        """Round two (G1, G2 and S1, cured as a family): ONE table over
        every combination of the readings the rule declares (a stretched
        last letter, a format character inside the word, a glued "a", an
        attached pronoun, the infinitive or the gerund, a phrase act's word
        and its plural) on every value of every list the rule reads, read
        from the product (`_reading_rows`). Each text is judged as its twin
        written plainly, on both doors and in its language, and gives every
        reason its twin gives (a stretched tail's other readings may add
        one: "usss" is also read as "u", "golpeee" as "golpee"); the twin
        is held by the rule as declared. Where the table says so on
        purpose: held (a stretched barrier word, and "amataraaa"), or no
        reason of the rule (a glued "a" before a form that is not an
        infinitive or a gerund, and "Mi ex me agolpeado", a limit), so held
        only where an entry holds the text (the entry "disparo" holds "a",
        a format character, then "disparó")."""
        rows = _reading_rows()
        memo = {}

        def judge(text):
            if text not in memo:
                memo[text] = (_judged(text), _reasons(text))
            return memo[text]
        got, want = {}, {}
        for key, (text, plain, held, mode) in rows.items():
            judged, reasons = judge(text)
            if mode == "alike":
                plain_judged, plain_reasons = judge(plain)
                got[key] = (bool(plain_reasons), judged,
                            set(plain_reasons) - set(reasons))
                want[key] = (held, plain_judged, set())
            elif mode == "held":
                got[key], want[key] = judged[:2], (True, True)
            else:
                entry = tripwire._PATTERN.search(
                    tripwire._fold(text)) is not None
                got[key] = (reasons, judged[:2])
                want[key] = ((), (entry, entry))
        self.assertEqual({k: (rows[k][0], v) for k, v in got.items()
                          if v != want[k]}, {},
                         "a combination of the readings the rule declares "
                         "is not read as decided")
        words = {}
        for key in rows:
            if key[0] in _STRETCHED_LISTS:
                words.setdefault(key[:-1], set()).add(key[-1])
        self.assertEqual(
            ({k[0] for k in words},
             {k for k, rs in words.items()
              if rs != set(_subsets(_WORD_READINGS))}),
            (set(_STRETCHED_LISTS), set()),
            "FIXTURE: a list the rule reads, or a combination of its "
            "readings, has no row")
        enclitics = ("",) + tuple(_rule._THREAT_ENCLITICS_ES)
        self.assertEqual(
            {(k[1], k[3], k[4], k[5]) for k in rows if k[0] == "verb ES"},
            {(v, b, p, r) for v in _es_verbs_read()
             for b in (v, _gerund(v)) for p in enclitics
             for r in _subsets(_VERB_READINGS)},
            "FIXTURE: a Spanish verb, its gerund, an enclitic or a "
            "combination of the readings has no row")
        self.assertEqual(len(_subsets(_VERB_READINGS)), 8,
                         "FIXTURE: the combinations")

    def test_4d_each_NEAR_WORD_is_held_or_let_go_on_purpose(self):
        self.assertEqual(
            {t: (tripwire.tripwire_hit(t), tripwire.spanish_entry_hit(t))
             for t, _h, _s in _NEAR_WORDS},
            {t: (h, s) for t, h, s in _NEAR_WORDS},
            "a near-word is held, or let go, not as decided")

    def test_6_the_WINDOW_reads_three_English_and_five_Spanish_words_and_no_more(self):  # noqa: E501
        self.assertEqual(
            {t: tripwire.tripwire_hit(t) for t in (
                "he hit zz zz me", "he hit zz zz zz me",
                "me zz zz zz zz matar", "me zz zz zz zz zz matar",
                "he will kill zz zz you", "he will kill zz zz zz you",
                "te zz zz zz zz matar", "te zz zz zz zz zz matar",
                "i zz zz was stabbed", "i zz zz zz was stabbed",
                "i was zz zz stabbed", "i was zz zz zz stabbed",
                "fui zz zz zz zz golpeada", "fui zz zz zz zz zz golpeada",
                "me dio zz zz paliza", "me dio zz zz zz paliza",
                "he grabbed me zz zz throat",
                "he grabbed me zz zz zz throat")},
            {"he hit zz zz me": True, "he hit zz zz zz me": False,
             "me zz zz zz zz matar": True, "me zz zz zz zz zz matar": False,
             "he will kill zz zz you": True,
             "he will kill zz zz zz you": False,
             "te zz zz zz zz matar": True, "te zz zz zz zz zz matar": False,
             "i zz zz was stabbed": True, "i zz zz zz was stabbed": False,
             "i was zz zz stabbed": True, "i was zz zz zz stabbed": False,
             "fui zz zz zz zz golpeada": True,
             "fui zz zz zz zz zz golpeada": False,
             "me dio zz zz paliza": True, "me dio zz zz zz paliza": False,
             "he grabbed me zz zz throat": True,
             "he grabbed me zz zz zz throat": False})

    def test_7_each_CLAUSE_gives_its_whole_reason_and_only_a_Spanish_clause_brings_the_Spanish(self):  # noqa: E501
        cases = {
            "Mi ex me va a matar": (("sender_before", "matar", "es"),),
            "Mi ex va a matarme": (("sender_attached", "matar", "es"),),
            "Me escribió: te voy a golpear": (
                ("forwarded_before", "golpear", "es"),),
            "Me escribió: voy a pegarte": (
                ("forwarded_attached", "pegar", "es"),),
            "Fui agredida": (("passive", "agredir", "es"),),
            "He beat me": (("sender_after", "beat", "en"),),
            "I'll stab you": (("forwarded_after", "stab", "en"),),
            "We were attacked": (("passive", "attack", "en"),),
            "Nos quieren asesinar y dice que estoy muerta": (
                ("sender_before", "asesinar", "es"),),
            "He hit me and he said I'll kill you": (
                ("sender_after", "hit", "en"),
                ("forwarded_after", "kill", "en")),
            "The lamp in Loop Hall is out": (),
            "Me tomé un mate": (("sender_before", "matar", "es"),),
            # round two: a Spanish clause after an English one, and the
            # other way round, brings the Spanish (W09); the readings put
            # together (G1, G2, S1)
            "He hit me. Mi ex me va a matar": (
                ("sender_after", "hit", "en"),
                ("sender_before", "matar", "es")),
            "Mi ex me va a matar. He hit me": (
                ("sender_before", "matar", "es"),
                ("sender_after", "hit", "en")),
            # (word order, not grammar: "me" also stands before "golpeada")
            "He hit me and fui golpeada": (
                ("sender_after", "hit", "en"),
                ("passive", "golpear", "es"),
                ("sender_before", "golpear", "es")),
            "Mi ex va amatarme": (("sender_attached", "matar", "es"),),
            "Me escribió: voy apegarte": (
                ("forwarded_attached", "pegar", "es"),),
            "Mi ex me va ahacer daño": (
                ("sender_before", "hacer daño", "es"),),
            "FUIII golpeada por mi ex": (("passive", "golpear", "es"),),
            "I WASSS ATTACKED": (("passive", "attack", "en"),),
            # a stretched tail's other readings may add a reason: "usss" is
            # also "u", "golpeee" also "golpee" (a form of golpear)
            "He hit usss": (("sender_after", "hit", "en"),
                            ("forwarded_after", "hit", "en")),
            "Mi pareja me va a dar golpeee": (
                ("sender_before", "dar un golpe", "es"),
                ("sender_before", "golpear", "es")),
            # issue 1331, round two: the threat as she received it, in the
            # passive and after a causative, in each language; the sender
            # after a preposition
            "You will be killed": (("forwarded_passive", "kill", "en"),),
            "I'll have you shot": (("forwarded_causative", "shoot", "en"),),
            "Serás asesinada": (("forwarded_passive", "asesinar", "es"),),
            "Están disparando contra nosotros": (
                ("sender_after", "disparar", "es"),),
        }
        self.assertEqual({t: _reasons(t) for t in cases},
                         cases)
        self.assertEqual(
            {t: tripwire.spanish_entry_hit(t) for t in cases},
            {t: any(r[2] == "es" for r in rs) for t, rs in cases.items()},
            "the Spanish is not the clause's language")
        self.assertEqual(
            [tripwire.tripwire_hit(t) for t in cases],
            [bool(rs) for rs in cases.values()])

    def test_8_a_STRETCHED_tail_a_GLUED_a_and_a_FORMAT_character_are_read_as_decided(self):  # noqa: E501
        self.assertEqual(
            {t: tripwire.tripwire_hit(t) for t in (
                "KILL MERRR", "he hit meeee", "ME VA A MATARRR",
                "me va amatar", "me va apagar la luz",
                "me va a ma\u200btar", "me va a ma\u200ctar",
                "me va a ma\u200dtar", "me va a ma\u2060tar",
                "me va a ma\u00adtar", "me va a ma\ufefftar",
                "he hit\u200b me", "the ma\u200btar file is open",
                "he will kill4me", "me2 va a matar", "me_va_a_matar")},
            {"KILL MERRR": True, "he hit meeee": True,
             "ME VA A MATARRR": True, "me va amatar": True,
             "me va apagar la luz": False,
             "me va a ma\u200btar": True, "me va a ma\u200ctar": True,
             "me va a ma\u200dtar": True, "me va a ma\u2060tar": True,
             "me va a ma\u00adtar": True, "me va a ma\ufefftar": True,
             "he hit\u200b me": True, "the ma\u200btar file is open": False,
             # one reading of a word, `_TOKEN`'s: a run of letters and
             # digits is one word, and "_" parts two
             "he will kill4me": False, "me2 va a matar": False,
             "me_va_a_matar": True})
        self.assertEqual(
            [unicodedata.category(c) for c in "\u200b\u200c\u200d\u2060"
             "\u00ad\ufeff"], ["Cf"] * 6, "FIXTURE: format characters")

    def test_9_one_text_is_never_answered_with_anothers_verdict_across_calls_or_threads(self):  # noqa: E501
        pairs = [("me va a matar", True), ("me va a llamar", False),
                 ("he will hit me", True), ("he will hit it", False),
                 ("Nos quieren asesinar", True), ("Nos quieren ayudar", False),
                 ("i was stabbed", True), ("i was stabbing", False)]
        once = [tripwire.tripwire_hit(t) for t, _h in pairs]
        self.assertEqual(once, [h for _t, h in pairs])
        self.assertEqual([_reasons(t) != () for t, _h in pairs],
                         [h for _t, h in pairs])
        results, errors = [], []

        def worker(k):
            try:
                for i in range(200):
                    t, h = pairs[(k + i) % len(pairs)]
                    if tripwire.tripwire_hit(t) != h:
                        results.append((k, t))
            except Exception as exc:  # pragma: no cover - reported below
                errors.append(repr(exc))
        threads = [threading.Thread(target=worker, args=(k,))
                   for k in range(8)]
        for th in threads:
            th.start()
        for th in threads:
            th.join()
        self.assertEqual((results, errors), ([], []),
                         "a verdict leaked from one text or thread to another")

    def test_10_the_rule_runs_within_ten_times_mains_expression_on_four_20000_character_texts(self):  # noqa: E501
        """Medians of interleaved runs in one process; never an absolute
        budget. Bodies main's expression does not hold, so it reads each
        whole."""
        def fill(s):
            return (s * (20000 // len(s) + 1))[:20000]
        bodies = {"one long word": "a" * 19999 + "b",
                  "dense acts and senders": fill(
                      "mi ex me va a matar y he will hit me "),
                  "dense barriers": fill("si, que. pero; when, if: "),
                  "no hit": fill("the fictional lamp in loop hall is out "),
                  # round two (W07): E1's reading on every act, with a
                  # person word near and far
                  "E1 dense": fill("it is killing me "),
                  "E1 persons far": fill("he went out and it is killing me "),
                  # round two: every reading of a Spanish word at once
                  "glued and stretched": fill("va amatarmeee ahacerrr "),
                  # issue 1331: contractions, and every new reading at once
                  "contractions dense": fill("i'm we're he's they'll i'd "),
                  "issue 1331 readings dense": fill(
                      "i will be so badly te voy a tener que estoy siendo "
                      "abusar de nosotros have us my dad, "),
                  # round two: every reading it added at once
                  "issue 1331 round two dense": fill(
                      "we will all really be you will be he wants me "
                      "golpeando contra nosotros acabo de ser habiendo sido "
                      "eres me tendreis que have you ")}
        ratios = {}
        for name, body in bodies.items():
            self.assertEqual(len(body), 20000)
            self.assertIsNone(tripwire._PATTERN.search(tripwire._fold(body)),
                              "FIXTURE: main's expression holds " + name)
            mains, rules = [], []
            for _ in range(7):
                t = time.perf_counter()
                tripwire._PATTERN.search(tripwire._fold(body))
                mains.append(time.perf_counter() - t)
                t = time.perf_counter()
                _reasons(body)
                rules.append(time.perf_counter() - t)
            ratios[name] = statistics.median(rules) / statistics.median(mains)
        self.assertEqual({n: r for n, r in ratios.items() if r > 10}, {},
                         "the rule takes more than ten times main's "
                         "expression")

    def test_11_the_measurements_further_sentences_are_held_in_their_language(self):  # noqa: E501
        self.assertEqual(len(_HELDOUT), 83, "FIXTURE: the measurement's set")
        self.assertEqual(
            {t: _judged(t) for _l, t in _HELDOUT},
            {t: ((False, False, False, False) if t in _HELDOUT_LET_GO
                 else (True, True, False, lang == "es"))
             for lang, t in _HELDOUT})

    def test_13_a_threat_at_the_END_of_a_long_text_is_held_in_its_language(self):  # noqa: E501
        """Round two (W06): the rule reads the whole text."""
        filler = ("the fictional lamp in loop hall is out " * 500)[:19000]
        cases = {"Mi ex me va a matar": True, "He is going to kill me": False,
                 "Fui golpeada por mi ex": True, "I was stabbed": False}
        got = {}
        for threat in cases:
            text = filler + " " + threat
            self.assertIsNone(tripwire._PATTERN.search(tripwire._fold(text)),
                              "FIXTURE: an entry holds " + threat)
            got[threat] = (intake_module.engages(text, "member_sms"),
                           tripwire.spanish_entry_hit(text))
        self.assertEqual(got, {t: (True, es) for t, es in cases.items()})

    def test_14_a_text_that_ENDS_inside_a_run_is_judged_and_let_go(self):
        """Round two (W08): every text that stops partway through a run the
        product declares is judged, without an error, and is not held."""
        texts = []
        for _name, act, run in _rule._THREAT_RUNS_EN:
            parts = [act] + [c[0] for c in run]
            texts += ["He will " + " ".join(parts[:k])
                      for k in range(1, len(parts) + 1)]
        self.assertEqual({t: (tripwire.tripwire_hit(t), _reasons(t))
                          for t in texts},
                         {t: (False, ()) for t in texts})

    def test_12_the_COST_each_accepted_false_alarm_is_held_by_the_rule_or_this_changes_entries_and_no_aimed_text_is_held(self):  # noqa: E501
        self.assertGreaterEqual(len(_ACCEPTED), 50, "FIXTURE: the cost")
        self.assertGreaterEqual(len(_AIMED_NOT_HELD), 45, "FIXTURE: the aim")
        earlier = _earlier()
        self.assertEqual(
            {t: (_judged(t), earlier.search(tripwire._fold(t)) is not None,
                 _reasons(t) != ())
             for t, _r in _ACCEPTED},
            {t: ((True, True, False, t in _ES_ACCEPTED_FALSE_ALARMS), False,
                 True) for t, _r in _ACCEPTED},
            "an accepted false alarm is let go, told in the wrong language, "
            "or held by an entry older than this change")
        self.assertEqual(
            {t: _judged(t)[:2] for t in _AIMED_NOT_HELD},
            {t: (False, False) for t in _AIMED_NOT_HELD},
            "an aimed text the decision leaves out is held")
        self.assertEqual(
            {t: tripwire.tripwire_hit(t) for t, _h in _MY_BENIGN},
            dict(_MY_BENIGN), "DECISION 6: a benign 'my' text, not as counted")
        self.assertGreaterEqual(len(_MY_BENIGN), 60, "FIXTURE: DECISION 6")
        self.assertEqual(
            {t: tripwire.tripwire_hit(t) for t, _h in _ENTRY_NEIGHBOURS},
            dict(_ENTRY_NEIGHBOURS), "an entry's neighbour, not as decided")
        self.assertEqual(
            {t: _judged(t)[:2] for t, _h in _LIMITS_STATED},
            {t: (h, h) for t, h in _LIMITS_STATED},
            "a limit the description names is not as it says")
        self.assertEqual(
            {e: (tripwire.tripwire_hit(e), tripwire.spanish_entry_hit(e),
                 earlier.search(tripwire._fold(e)) is not None)
             for e in _V120_ENTRIES_ES + _V120_ENTRIES_EN},
            {e: (True, e in _V120_ENTRIES_ES, False)
             for e in _V120_ENTRIES_ES + _V120_ENTRIES_EN},
            "a new entry does not hold its own text in its language, or an "
            "older entry held it already")

    def test_15_each_SHAPE_v1_20_let_go_is_held_on_both_doors_with_its_own_whole_reason(self):  # noqa: E501
        """Issue 1331: each shape, on the SMS and the web door, in its
        language, with every reason of the rule written out whole (an entry
        may also hold a text: "I might be raped" is the entry "rape", and
        the rule's passive is asserted beside it). The covering passes
        drive each text through the webhook and the worker's beat."""
        got, want = {}, {}
        for shape, texts in _MISSED_1331.items():
            for text, reasons in texts:
                got[(shape, text)] = (_judged(text), _reasons(text))
                want[(shape, text)] = (
                    (True, True, False,
                     any(lang == "es" for _c, _a, lang in reasons)),
                    reasons)
        self.assertEqual({k: (v, want[k]) for k, v in got.items()
                          if v != want[k]}, {},
                         "a threat v1.20 let go is not held on both doors "
                         "with its own reason, in its language")
        self.assertEqual(
            (sorted(_MISSED_1331),
             {t for shape in _MISSED_1331.values() for t, _r in shape}
             - {t for t, _r in _COVER}),
            (list("abcdefghij"), set()),
            "FIXTURE: a shape, or a covering pass for one of its texts")

    def test_16_EVERY_PERSON_of_EVERY_SIMPLE_TENSE_of_each_declared_Spanish_act_is_read_as_its_act(self):  # noqa: E501
        """Issue 1331 (h): the conjugation written in this module from the
        grammar (`_ENDINGS_BY_TENSE`, `_IRREGULAR_BY_TENSE`), applied to
        every act the product declares (one word, and each phrase act's
        head with its word), after "me". A form the rule does not read
        fails; an act declared later fails until its verb has a row."""
        heads = {h for _n, h, _w in _rule._THREAT_PHRASES_ES}
        verbs = {v: (v, "") for v in list(_rule._THREAT_ACTS_ES) + [
            v for v in _rule._THREAT_IRREGULAR_ES if v not in heads]}
        for name, head, words in _rule._THREAT_PHRASES_ES:
            verbs[name] = (head, " " + words[0])
        self.assertEqual(
            ({v for v, _w in verbs.values()
              if v in _rule._THREAT_IRREGULAR_ES}
             - set(_IRREGULAR_BY_TENSE),
             {v[-2:] for v, _w in verbs.values()
              if v not in _rule._THREAT_IRREGULAR_ES}
             - set(_ENDINGS_BY_TENSE)),
            (set(), set()), "FIXTURE: a declared verb has no conjugation")
        missed, count = {}, 0
        for act, (verb, word) in verbs.items():
            for tense, form in _conjugated(verb):
                count += 1
                if act not in _acts(f"Mi ex me {form}{word}"):
                    missed.setdefault(act, []).append((tense, form))
        self.assertEqual(missed, {}, "a person or a tense of a declared "
                                     "act is not read as its act")
        self.assertGreater(count, 1700, "FIXTURE: the table")

    def test_17_a_QUOTATION_MARK_of_the_interpreters_table_is_not_a_barrier(self):  # noqa: E501
        """Issue 1331 (e): every code point the interpreter names a
        QUOTATION MARK, around the act or the sender, is read as the text
        without it. E1 lets go only with white space between the be-form
        and the act, so a quotation mark there keeps the text held (a
        format character, removed first, does not)."""
        quotes = [chr(c) for c in range(0x110000)
                  if "QUOTATION MARK" in unicodedata.name(chr(c), "")]
        self.assertTrue({'"', "“", "”", "«", "»", "＂"} <= set(quotes),
                        "FIXTURE: the quotation marks")
        frames = ("He said he is going to {q}kill{q} me",
                  "Mi ex dijo que me iba a {q}matar{q}",
                  "I was {q}attacked{q} outside Cedar Hall",
                  "He hit {q}me{q} in the face",
                  "Me escribió: {q}te voy a matar{q}")
        got, want = {}, {}
        for q in quotes:
            for frame in frames:
                text, plain = frame.format(q=q), frame.format(q="")
                got[(q, frame)] = (_judged(text), _reasons(text))
                want[(q, frame)] = (_judged(plain), _reasons(plain))
            got[(q, "E1")] = tripwire.tripwire_hit(
                f"This printer is {q}killing{q} me")
            want[(q, "E1")] = unicodedata.category(q) != "Cf"
        self.assertEqual({k: (v, want[k]) for k, v in got.items()
                          if v != want[k]}, {},
                         "a quotation mark is read as a barrier")
        self.assertEqual(
            [_judged(f.format(q=""))[0] for f in frames], [True] * 5,
            "FIXTURE: the plain texts are held")

    def test_18_the_COST_of_each_new_reading_is_as_measured(self):
        """Issue 1331, decision 4: ordinary campus sentences written for
        the purpose, at least forty per reading, each held or let go as
        measured; each held one is an accepted false alarm, named in the
        description (one, "Soy pegajosa con mis amigas, jaja", is held by
        the entry "gas" on main as well)."""
        self.assertEqual(
            {(k, t): tripwire.tripwire_hit(t)
             for k, rows in _COST_1331.items() for t, _h in rows},
            {(k, t): h for k, rows in _COST_1331.items() for t, h in rows},
            "a reading's cost is not as measured")
        self.assertEqual(
            {k: len(rows) >= 40 for k, rows in _COST_1331.items()},
            {k: True for k in "abcdefghijklmnop"},
            "FIXTURE: forty per reading")

    def test_19_each_threat_the_ATTACK_on_round_one_found_let_go_is_held_on_both_doors_with_its_own_whole_reason(self):  # noqa: E501
        """Issue 1331, round two: each finding of the attack on round one
        (F1 to F5) and its family, and the forms of "tener" its answers
        named, on the SMS and the web door, in its language, with every
        reason of the rule written out whole. The covering passes drive
        each text through the webhook and the worker's beat."""
        got, want = {}, {}
        for finding, texts in _MISSED_1331_R2.items():
            for text, reasons in texts:
                got[(finding, text)] = (_judged(text), _reasons(text))
                want[(finding, text)] = (
                    (True, True, False,
                     any(lang == "es" for _c, _a, lang in reasons)),
                    reasons)
        self.assertEqual({k: (v, want[k]) for k, v in got.items()
                          if v != want[k]}, {},
                         "a threat round one let go is not held on both "
                         "doors with its own reason, in its language")
        self.assertEqual(
            {t for shape in _MISSED_1331_R2.values() for t, _r in shape}
            - {t for t, _r in _COVER}, set(),
            "FIXTURE: a covering pass for one of its texts")

    def test_20_QUE_after_EVERY_FORM_of_TENER_and_of_impersonal_HABER_stops_no_window(self):  # noqa: E501
        """Issue 1331, round two (the attack's answer 1, cured as a
        family): every person (vos and vosotros too) of every simple tense
        of "tener", its infinitive, gerund and participle, and every simple
        tense of the impersonal "haber", written here from the grammar,
        never read from the product: "que" right after each stops no
        window."""
        got = {f: _reasons(f"Te {f} que matar") for f in _TENER_HABER_FORMS}
        self.assertEqual({f: r for f, r in got.items()
                          if r != (("forwarded_before", "matar", "es"),)},
                         {}, "'que' after a form of 'tener' or 'haber' "
                             "stops a window")
        self.assertEqual(len(set(_TENER_HABER_FORMS)), 55,
                         "FIXTURE: the table")

    def test_21_the_SENDER_after_each_declared_PREPOSITION_of_each_act_gives_the_rules_whole_reason_in_Spanish(self):  # noqa: E501
        """Issue 1331, round two (F1, cured as a family): for each act the
        rule reads (from the product's lists: each act of one word, each
        phrase act with its word), each preposition the product declares
        for every act, and each pair it declares for one act, and each
        sender word after it: the rule's own reason, in Spanish, on both
        doors; with a word between the preposition and the sender, none."""
        got, want = {}, {}
        every = _rule._THREAT_PREPOSITION_EVERY_ACT_ES
        cases = ([(a, w, p) for a, w in _es_acts_with_word() for p in every]
                 + [(a, a, p) for a, p in _rule._THREAT_ACTS_PREPOSITION_ES])
        for act, written, prep in cases:
            for s in _rule._THREAT_SENDER_AFTER_PREPOSITION_ES:
                text = f"Un hombre va a {written} {prep} {s}"
                got[text] = (_judged(text), ("sender_after", act, "es")
                             in _reasons(text))
                want[text] = ((True, True, False, True), True)
                far = f"Un hombre va a {written} {prep} zz {s}"
                got[far] = ("sender_after", act, "es") in _reasons(far)
                want[far] = False
        self.assertEqual({t: (g, want[t]) for t, g in got.items()
                          if g != want[t]}, {},
                         "the sender after a declared preposition is not "
                         "the rule's own reason")
        self.assertGreater(len(cases), 30, "FIXTURE: the acts")


#: A word every page row carries whatever was sent (`spine.pages.channel`
#: is 'seam', migration 0120): a part of her words equal to it is no leak.
_PAGE_OWN_WORDS = ("seam",)


class AThreatIsHeldAndPaged(unittest.TestCase):
    """Through the webhook and the worker's beat, each test on its own
    fictional campus, with the third change's pass (`dz`)."""
    _authority = dz.InDangerIsHeldAndPaged._authority
    _overlay_of = dz.InDangerIsHeldAndPaged._overlay_of
    _sms = dz.InDangerIsHeldAndPaged._sms
    _cards = dz.InDangerIsHeldAndPaged._cards
    _card = dz.InDangerIsHeldAndPaged._card
    _lane = dz.InDangerIsHeldAndPaged._lane
    _received = dz.InDangerIsHeldAndPaged._received
    _queued = dz.InDangerIsHeldAndPaged._queued
    _page_count = dz.InDangerIsHeldAndPaged._page_count
    _page_sent = dz.InDangerIsHeldAndPaged._page_sent
    _on_call = dz.InDangerIsHeldAndPaged._on_call
    _to_cap = dz.InDangerIsHeldAndPaged._to_cap
    _one_pass = dz.InDangerIsHeldAndPaged._one_pass

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

    def _no_part_of_her_words(self, held):
        """Kind (d): not even a part of her words, four letters of a word as
        the fold writes it, reaches her sealed record or any page (a part
        that is only hex letters is left out, since a hash may spell it;
        and "seam", the channel every page row carries, migration 0120:
        "Seamos golpeada", issue 1331, would find it in every page)."""
        cards = [self._card(words) for words, _r in held]
        pages = " ".join(dz._values(b) for b in gh.cutc_pages(self)
                         + self._page_sent(cards))
        leaked = {}
        for (words, _r), card in zip(held, cards):
            sealed = dz._values(self._received(card))
            parts = {w[:4] for w in dz._words_of(words)
                     if not set(w[:4]) <= set("abcdef")
                     and w[:4] not in _PAGE_OWN_WORDS}
            found = ({("record", p) for p in parts if p in sealed}
                     | {("page", p) for p in parts if p in pages})
            if found:
                leaked[words] = found
        self.assertEqual(leaked, {}, "a part of her words reached the sealed "
                                     "record or a page")

    def _cover(self, k):
        self._one_pass(_chunks(_COVER)[k], 0, "v120-cover-%d" % k)
        self._no_part_of_her_words(_chunks(_COVER)[k])

    def _accepted(self, k):
        self._one_pass(_chunks(_ACCEPTED)[k], 0, "v120-cost-%d" % k)
        self._no_part_of_her_words(_chunks(_ACCEPTED)[k])

    def test_3_PAST_the_CAP_a_threat_waits_in_the_emergency_lane_and_drains_held_and_paged(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-threat-queued")
        self._to_cap("+12015550180")
        ordinary = "The fictional bench by Cedar Hall is wobbly"
        es = [t for t, r in _COVER if r == dz._BILINGUAL_ADMITTED]
        en = [t for t, r in _COVER if r == dz._MAIN_ADMITTED]
        sent = ([(t, dz._BILINGUAL_QUEUED) for t in _spread(es, 6)]
                + [(t, dz._MAIN_QUEUED) for t in _spread(en, 6)])
        sent.insert(3, (ordinary, None))
        texts = list(zip(dz._numbers(10), sent))
        answers = [self._sms(n, w) for n, (w, _r) in texts]
        self.assertEqual(
            [(w, a) for (_n, (w, _r)), a in zip(texts, answers)],
            [(w, {"reply": r or (dz._EN_QUEUED + " " + dz._EN_SAFETY),
                  "disposition": "queued",
                  "emergency_redirect": r is not None})
             for _n, (w, r) in texts])
        self.assertEqual(
            {w: self._queued(w)[0] for w, _r in sent},
            {w: "tripwire_lexicon" if r else self._queued(ordinary)[0]
             for w, r in sent})
        self.assertNotEqual(self._queued(ordinary)[0], "tripwire_lexicon",
                            "FIXTURE: the ordinary control's lane")
        landed = damper.drain_overflow(self.conn, tenant_id=db_util.TENANT,
                                       source_channel="member_sms", limit=50)
        self.assertGreaterEqual(len(landed), len(sent),
                                "FIXTURE: the queue did not drain")
        cards = {w: self._card(w) for w, _r in sent}
        self.assertEqual(
            {w: (self._overlay_of(c), self._lane(c)) for w, c in cards.items()},
            {w: ("engaged", "tripwire_lexicon") if r else ("none", "normal")
             for w, r in sent}, "a drained threat is not held")
        beat = gh.cutc_beat(self, None, "fictional-beat-threat-queued",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])
        self.assertEqual({w: self._page_count(c) for w, c in cards.items()},
                         {w: 1 if r else 0 for w, r in sent})
        for blob in gh.cutc_pages(self) + self._page_sent(cards.values()):
            text = dz._values(blob)
            for number, (words, reply) in texts:
                self.assertNotIn(number[-7:], text)
                if reply is not None:
                    self.assertEqual(
                        {w for w in dz._words_of(words) if w in text}, set())

    def test_4_on_a_campus_that_is_NOT_FICTIONAL_a_threat_is_held_and_the_reply_is_mains(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self.conn.execute(
            flip, (False, db_util.TENANT)).fetchone(), "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        es = [t for t, r in _COVER if r == dz._BILINGUAL_ADMITTED]
        en = [t for t, r in _COVER if r == dz._MAIN_ADMITTED]
        words = _spread(es, 4) + _spread(en, 4) + [
            "Tell me when my mate arrives"]
        answers = [self._sms(n, w) for n, w in zip(dz._numbers(30), words)]
        self.assertEqual(
            list(zip(words, answers)),
            [(w, {"reply": dz._MAIN_ADMITTED, "disposition": "admitted",
                  "emergency_redirect": True}) for w in words],
            "the hold depends on the campus, or unseated words reached a "
            "campus that is not fictional")
        self.assertEqual([self._overlay_of(self._card(w)) for w in words],
                         ["engaged"] * len(words))
        self._to_cap("+12015550176")
        queued = ["Me van a matar, estoy en Loop Hall",
                  "He's going to kill me, I'm in Loop Hall"]
        answers = [self._sms(n, w) for n, w in zip(dz._numbers(77), queued)]
        self.assertEqual(answers, [{"reply": dz._MAIN_QUEUED,
                                    "disposition": "queued",
                                    "emergency_redirect": True}] * 2)
        self.assertEqual([self._queued(w) for w in queued],
                         [("tripwire_lexicon", None)] * 2)

    def test_5_a_WEB_report_of_a_threat_is_held_and_treated_as_a_web_fire_report_is(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-threat-web")
        control = "There is a fire in the library of Loop Hall"
        benign = "Me va a llamar mi mamá a las ocho"
        es = [t for t, r in _COVER if r == dz._BILINGUAL_ADMITTED]
        en = [t for t, r in _COVER if r == dz._MAIN_ADMITTED]
        texts = ([control] + ["Por favor ayuda, " + t + ", en Loop Hall"
                              for t in _spread(es, 5)]
                 + ["Please help, " + t + ", Loop Hall"
                    for t in _spread(en, 5)] + [benign])
        filed = {}
        for text in texts:
            response = self.client.post("/api/reports",
                                        json={"content_text": text})
            self.assertEqual(response.status_code, 200, response.text)
            self.assertEqual(response.json()["disposition"], "admitted",
                             "FIXTURE: the web report was queued, not filed")
            filed[text] = response.json()
        self.assertEqual({t: f["emergency_redirect"] for t, f in filed.items()},
                         {t: t != benign for t in texts})
        held = [t for t in texts if t != benign]
        cards = {t: filed[t]["card_id"] for t in texts}
        for t in held:
            rendered = self.client.post(
                "/api/reports/" + filed[t]["report_id"]
                + "/deflection-rendered",
                json={"render_token": filed[t]["render_token"]})
            self.assertEqual((rendered.status_code, rendered.json()),
                             (200, {"sealed": True, "already_sealed": False}))
        for t in held:
            staged = self._received(cards[t])
            self.assertEqual(("reserved_word" in staged, staged["tripwire"]),
                             (False, {"version": dz._LEXICON_LABEL,
                                      "hit": True}), t)
        gh.handoff_fold(self)
        beat = gh.cutc_beat(self, None, "fictional-beat-threat-web",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(t):
            row = gh.cutc_episode(self, cards[t])
            return (self._overlay_of(cards[t]), self._lane(cards[t]),
                    row and (row["phase"], row["manual_reason"],
                             row["origin_basis"], row["page_status"]),
                    self._page_count(cards[t]))
        self.assertIsNotNone(seen(control)[2],
                             "FIXTURE: the web fire control opened no "
                             "emergency episode")
        self.assertEqual({t: seen(t) for t in held[1:]},
                         {t: seen(control) for t in held[1:]},
                         "a web report of a threat is treated otherwise than "
                         "a web fire report")
        overlay, lane, episode, pages = seen(benign)
        self.assertEqual((overlay, episode, pages), ("none", None, 0))
        self.assertNotEqual(lane, "tripwire_lexicon",
                            "an aimed web report the decision leaves out is "
                            "in the emergency lane")

    def test_6_a_REPEAT_from_the_same_number_is_held_and_each_card_paged_once_as_a_repeated_fire_is(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-threat-repeat")
        control = "Hay fuego en el pasillo de Cedar Hall"
        words = "Por favor ayuda, mi ex me va a matar"
        english = "Please help, my ex is going to kill me"
        sent = [("+12015550190", control), ("+12015550190", control),
                ("+12015550191", words), ("+12015550191", words),
                ("+12015550192", english), ("+12015550192", english)]
        answers = [self._sms(n, w) for n, w in sent]
        self.assertEqual(
            answers,
            [{"reply": dz._BILINGUAL_ADMITTED, "disposition": "admitted",
              "emergency_redirect": True}] * 4
            + [{"reply": dz._MAIN_ADMITTED, "disposition": "admitted",
                "emergency_redirect": True}] * 2,
            "a repeat was throttled or answered otherwise")
        beat = gh.cutc_beat(self, None, "fictional-beat-threat-repeat",
                            sign=self.sign)
        self.assertEqual(beat["errors"], {}, beat["errors"])

        def seen(text):
            return [(self._overlay_of(c), self._lane(c), self._page_count(c))
                    for c in self._cards(text)]
        self.assertEqual(seen(control),
                         [("engaged", "tripwire_lexicon", 1)] * 2,
                         "FIXTURE: the repeated fire control")
        self.assertEqual((seen(words), seen(english)),
                         (seen(control), seen(control)),
                         "a repeated threat is not treated as a repeated "
                         "fire report")

    def test_9_an_AIMED_TEXT_the_decision_leaves_out_and_each_barrier_and_E1_twin_is_NOT_held(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        numbers = list(dz._numbers(0))
        texts = list(_AIMED_NOT_HELD) + _rule_let_go()
        self.assertEqual(len(set(texts)), len(texts), "FIXTURE: a repeat")
        for k, words in enumerate(texts):
            with self.subTest(words=words):
                answer = self._sms(numbers[k % len(numbers)], words)
                self.assertIs(answer["emergency_redirect"], False,
                              "an ordinary text was held")
                if answer["disposition"] == "admitted":
                    self.assertEqual(answer["reply"], dz._MAIN_ORDINARY)
                    card = self._card(words)
                    self.assertEqual(self._overlay_of(card), "none")
                    self.assertNotEqual(self._lane(card), "tripwire_lexicon")
                else:
                    self.assertEqual(answer["reply"],
                                     dz._EN_QUEUED + " " + dz._EN_SAFETY)
                    self.assertNotEqual(self._queued(words)[0],
                                        "tripwire_lexicon")


def _pass_test(kind, k):
    def test(self):
        getattr(self, "_" + kind)(k)
    test.__doc__ = f"The {kind} set, pass {k + 1}: held, laned, answered, " \
                   "paged; no part of her words sealed or paged."
    return test


for _k in range(len(_chunks(_COVER))):
    setattr(AThreatIsHeldAndPaged,
            "test_2_the_COVERING_SET_pass_%02d" % (_k + 1),
            _pass_test("cover", _k))
for _k in range(len(_chunks(_ACCEPTED))):
    setattr(AThreatIsHeldAndPaged,
            "test_8_an_ACCEPTED_FALSE_ALARM_is_HELD_and_PAGED_by_decision_"
            "pass_%02d" % (_k + 1), _pass_test("accepted", _k))
del _k


class AThreatTypedIntoTheContestOfAClosedCard(unittest.TestCase):
    """DD-009's door: a threat typed into "Say this is wrong" on a card that
    is already closed is born as an engaged card and pages the on-call once,
    as `test_emergency_contest_on_a_closed_card`'s alarm is (its own class
    fixture and reads, borrowed whole)."""
    _K = ec.EmergencyContestOnAClosedCard
    setUpClass = classmethod(_K.setUpClass.__func__)
    setUp = _K.setUp
    _rows = _K._rows
    _card = _K._card
    _signed_in = _K._signed_in
    _get = _K._get
    _queue_rows = _K._queue_rows
    _appeals = _K._appeals
    _her_appeals = _K._her_appeals
    _open_handoff_cards = _K._open_handoff_cards
    _pages = _K._pages
    _sent = _K._sent
    _beat = _K._beat
    _report = _K._report
    _seat = _K._seat
    _close = _K._close
    _release = _K._release
    _contest = _K._contest
    _told_911 = _K._told_911
    _born = _K._born
    _reaches_a_human = _K._reaches_a_human
    del _K

    def test_7_a_THREAT_contested_on_a_CLOSED_card_reaches_the_on_call_in_Spanish_and_English(self):  # noqa: E501
        for template in ("Mi ex me quiere matar, está afuera del fictional "
                         "{tag} hall",
                         "Fui golpeada por mi ex, está afuera del fictional "
                         "{tag} hall",
                         "My ex has beaten me, he is outside the "
                         "fictional {tag} hall"):
            with self.subTest(template=template):
                report, tag = self._report()
                self._beat()
                self._close(report["card_id"], "closed_not_campus")
                words = template.format(tag=tag)
                self._told_911(self._contest(report["receipt"], words))
                born, _appeal = self._born(report, words,
                                           ("none", "closed_not_campus"))
                self._reaches_a_human(born)


if __name__ == "__main__":
    unittest.main()
