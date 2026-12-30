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
stands right before it and no person word earlier in its clause ("this
printer in the cedar lab is killing me", a FLOOR pin). Beside the rule the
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
    of the doors, test 12).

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
    "_THREAT_IRREGULAR_ES": {
        "herir": (
            "herir", "hiero", "hieres", "hiere", "hieren", "herimos", "herí",
            "heriste", "hirió", "hirieron", "hería", "herían", "herirá",
            "herirán", "heriría", "herirían", "herido", "herida", "heridos",
            "heridas", "hiriendo", "hiera", "hieras", "hieran", "hiriera",
            "hirieran"),
        "hacer": (
            "hacer", "hago", "haces", "hace", "hacemos", "hacen", "hice",
            "hiciste", "hizo", "hicimos", "hicieron", "hacía", "hacías",
            "hacían", "haré", "harás", "hará", "haremos", "harán", "haría",
            "harías", "harían", "haga", "hagas", "hagan", "hiciera",
            "hicieran", "hecho", "haciendo", "haz"),
        "dar": (
            "dar", "doy", "das", "da", "damos", "dan", "di", "diste", "dio",
            "dimos", "dieron", "daba", "dabas", "daban", "daré", "darás",
            "dará", "daremos", "darán", "daría", "darían", "dé", "des", "den",
            "diera", "dieran", "dado", "dando")},
    "_THREAT_ENDINGS_AR": (
        "ar", "o", "as", "a", "amos", "ais", "an", "e", "aste", "asteis",
        "aron", "aba", "abas", "abamos", "abais", "aban", "ara", "aras",
        "aramos", "aran", "ase", "ases", "asen", "aria", "arias", "ariamos",
        "arian", "are", "aremos", "ado", "ada", "ados", "adas", "ando"),
    "_THREAT_ENDINGS_AR_E": ("e", "es", "emos", "eis", "en"),
    "_THREAT_ENDINGS_IR": (
        "ir", "o", "es", "e", "imos", "is", "en", "i", "iste", "io",
        "isteis", "ieron", "ia", "ias", "iamos", "ian", "a", "as", "amos",
        "an", "iera", "ieras", "ieran", "iese", "ire", "ira", "iremos",
        "iran", "iria", "irias", "irian", "ido", "ida", "idos", "idas",
        "iendo"),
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
    "_THREAT_PASSIVE_SUBJECTS_EN": ("i", "we", "im", "ive", "weve"),
    "_THREAT_PASSIVE_BE_EN": ("was", "were", "got", "get", "gets",
                              "getting", "gotten", "been", "being"),
    "_THREAT_BARE_PARTICIPLES_EN": ("hit", "hurt", "beat", "shot"),
    "_THREAT_PASSIVE_HEADS_ES": ("fui", "fuimos", "he sido", "hemos sido",
                                 "estoy siendo", "estamos siendo"),
    "_THREAT_PARTICIPLE_ENDINGS_ES": ("ado", "ada", "ados", "adas", "ido",
                                      "ida", "idos", "idas"),
    "_THREAT_BARRIER_PUNCT": (".", ",", ";", ":", "!", "?", "¿", "¡", "(",
                              ")", "[", "]", '"', "…", "—", "–"),
    "_THREAT_BARRIER_WORDS_ES": ("que", "si", "porque", "cuando", "pero",
                                 "aunque", "donde"),
    "_THREAT_BARRIER_WORDS_EN": ("when", "if", "because", "but", "so",
                                 "can", "could", "please", "thank",
                                 "thanks", "let"),
    "_THREAT_E1_FORMS_EN": ("killing", "killin", "murdering", "murderin"),
    "_THREAT_E1_BE_EN": ("is", "are", "was", "were", "s", "re",
                         "its", "thats", "youre", "hes", "shes",
                         "theyre"),
    "_THREAT_E1_PERSONS_EN": (
        "i", "he", "she", "they", "him", "her", "them", "hes", "shes",
        "theyre",
        "someone", "somebody", "ex", "boyfriend", "girlfriend", "husband",
        "wife", "partner", "bf", "gf", "fiance", "fiancee", "dad", "father",
        "stepdad", "stepfather", "mom", "mother", "stepmom", "stepmother",
        "brother", "sister", "uncle", "cousin", "roommate", "neighbor",
        "neighbour", "man", "men", "guy", "guys", "stranger", "boss"),
    # v1.21 (issue 1421): the sender shot or stabbed now. Each word's row is
    # in test_a_sender_shot_now_is_held.
    "_THREAT_NOW_HEADS_EN": ("i m", "im", "i am"),
    "_THREAT_NOW_FORMS_EN": ("shot", "stabbed"),
    "_THREAT_NOW_HEADS_ES": ("estoy",),
    "_THREAT_NOW_ACTS_ES": ("balear", "apuñalar"),
    "_THREAT_NOW_NOT_ES": ("no estoy", "ni estoy"),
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
#: two-letter tail, a barrier word that closes a window, a person E1's list
#: does not name, and a word or more between an act and its run. Held: word
#: order, not grammar ("my dad says the heat is killing me"), the Spanish
#: phrase reach of three words, and "de golpe" (suddenly) read as "dé un
#: golpe".
_LIMITS_STATED = (
    ("He violated me", False), ("He kidnapped me", False),
    ("Me quiere secuestrar", False), ("He jumped me outside Loop Hall", False),
    ("He is stalking me", False), ("He keeps following me home", False),
    ("He burned me with a lighter", False), ("Me quemó con un cigarro", False),
    ("He threw me against the wall", False), ("Me tiró al piso", False),
    ("He bit me", False), ("Me mordió", False),
    ("He is going to break my arm", False), ("He said he will end me", False),
    # Issue #3181: Spanish affirmative imperative stems now attach enclitics
    # (`Mátame`, `Mátate`, `Ahórcate`, `Hazme daño`, etc.; previously False at v1.20).
    ("Mátame", True), ("He pulled a gun on me", False),
    ("Mi ex tiene una pistola", False), ("me va a kill", False),
    ("me and my friend were attacked", False), ("Él abusa de mí", False),
    ("Me dio una golpiza", False), ("Me madreó", False),
    ("He kicked the shit out of me", False),
    ("He beat the living shit out of me", False),
    ("He's gonna beat the shit outta me", False), ("he hit mee", False),
    ("me va a matarr", False), ("I could get killed", False),
    ("My roommates are killing me, please help", False),
    ("My stepbrother is killing me", False),
    ("Our landlord is killing us", False),
    ("my dad says the heat is killing me", True),
    ("Me dieron una tremenda paliza", True),
    ("Me agarró fuerte del cuello", True),
    ("Me enteré de golpe", True),
    ("Me desperté de golpe con la alarma", True),
    # WIRE_GATE_CHECKLIST 4e: lexicon matching now also strips Unicode Cf
    # format / invisible characters so a zero-width character inside an
    # entry's word cannot defeat the entry (previously False at v1.20).
    ("I keep getting death threats", True),
    ("I keep getting dea\u200bth threats", True),
)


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
    for h in _rule._THREAT_PASSIVE_HEADS_ES:
        out.append(f"{h.capitalize()} golpeada por mi ex")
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
    # Issue #3181: Spanish affirmative imperatives attach enclitics while
    # non-attaching finite forms (`matabame`) still do not.
    rows[("attaching", "an imperative")] = ("Matame ya", "Matabame ya")
    for s in _rule._THREAT_PASSIVE_SUBJECTS_EN:
        rows[("passive subject", s)] = (f"{s} was stabbed",
                                        "they were stabbed")
    for b in _rule._THREAT_PASSIVE_BE_EN:
        rows[("passive be", b)] = (f"I {b} stabbed", "I saw stabbed")
    for p in _rule._THREAT_BARE_PARTICIPLES_EN:
        rows[("bare participle", p)] = (f"I was {p}", "I was punch")
    for h in _rule._THREAT_PASSIVE_HEADS_ES:
        rows[("passive head", h)] = (f"{h} golpeada",
                                     "fue golpeada")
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
        rows[("E1 person, an earlier clause", p)] = (
            None, f"My dad left{p} this heat is killing me")
        for h in _rule._THREAT_PASSIVE_HEADS_ES:
            if " " in h:
                first, second = h.split(" ")
                rows[("passive head, punctuation inside", h, p)] = (
                    None, f"{first}{p} {second} golpeada")
        for _name, act, run in _rule._THREAT_RUNS_EN:
            parts = [act] + [c[0] for c in run]
            for k in range(1, len(parts) + 1):
                rows[("run, punctuation inside", act, p, k)] = (
                    None, "He " + " ".join(parts[:k]) + p + " "
                    + " ".join(parts[k:] + ["me"]))
    for w in _rule._THREAT_BARRIER_WORDS_EN:
        rows[("E1 person, an earlier clause", w)] = (
            None, f"My dad called {w} this heat is killing me")
    return rows


#: The pronoun attached on each ending the product reads (a row per value).
_ATTACHING = {"ar": "Mi ex va a matarme", "er": "Mi ex va a hacerme daño",
              "ir": "Mi ex va a agredirme", "ando": "Mi ex está matándome",
              "iendo": "Mi ex está hiriéndome"}


#: Every list of words the rule compares a word with (test 4e has rows for
#: each of its values). The punctuation is not a word, and the endings are
#: read inside the act's form (rows "act ES", "participle", "attaching").
_STRETCHED_LISTS = (
    "sender EN", "forwarded EN", "sender ES", "forwarded ES", "enclitic",
    "attaching", "passive subject EN", "passive be EN", "bare participle EN",
    "passive head ES", "participle ES", "phrase head ES", "phrase word ES",
    "phrase head EN", "phrase word EN", "run EN", "act EN", "act ES",
    "barrier ES", "barrier EN", "barrier EN, E1's clause", "E1 form",
    "E1 form, let go", "E1 be", "E1 person")
#: The lists read as written, on purpose: a barrier word only ever stops a
#: window, so a stretched one ("sooo", "queee") never stops one (toward
#: holding): "The ball hit sooo me" is held, "The ball hit so me" is not.
_READ_AS_WRITTEN = ("barrier ES", "barrier EN", "barrier EN, E1's clause",
                    "E1 be")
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
    for h in _rule._THREAT_PASSIVE_HEADS_ES:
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
        r[("barrier EN, E1's clause", w)] = (
            f"My dad called {w}{{}} this heat is killing me", False)
    for f in _rule._THREAT_E1_FORMS_EN:
        r[("E1 form", f)] = (f"Stop {f}{{}} me", True)
        r[("E1 form, let go", f)] = (f"The printer is {f}{{}} me", False)
    for b in _rule._THREAT_E1_BE_EN:
        r[("E1 be", b)] = ((f"{b}{{}} killing me", True)
                           if b in _rule._THREAT_E1_PERSONS_EN
                           else (f"The printer {b}{{}} killing me", False))
    for p in _rule._THREAT_E1_PERSONS_EN:
        r[("E1 person", p)] = (f"My {p}{{}} is killing me", True)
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
        for readings in _subsets(_WORD_READINGS):
            mode = ("held" if key[0] in _READ_AS_WRITTEN
                    and "stretched" in readings else "alike")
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
        held text of the covering set, which the passes below drive: the
        tests collected from this module, in whichever class they stand,
        drive every chunk of both sets, and every text once."""
        sets = {"cover": _COVER, "accepted": _ACCEPTED}
        driven = []
        waiting = [unittest.TestLoader().loadTestsFromModule(
            sys.modules[__name__])]
        while waiting:
            item = waiting.pop()
            if isinstance(item, unittest.TestSuite):
                waiting.extend(item)
                continue
            test = getattr(item, item._testMethodName)
            if hasattr(test, "drives"):
                driven.append(test.drives)
        self.assertEqual(
            sorted(driven),
            sorted((kind, k) for kind, texts in sets.items()
                   for k in range(len(_chunks(texts)))),
            "FIXTURE: a pass is not driven, or is driven twice")
        self.assertEqual(
            sorted(pair for kind, k in driven
                   for pair in _chunks(sets[kind])[k]),
            sorted(_COVER + _ACCEPTED),
            "FIXTURE: a text of the sets is in no pass, or in two")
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
            "passive heads ES": _rule._THREAT_PASSIVE_HEADS_ES,
            "barrier words ES": _rule._THREAT_BARRIER_WORDS_ES,
            "barrier words EN": _rule._THREAT_BARRIER_WORDS_EN,
            "barrier punct": _rule._THREAT_BARRIER_PUNCT,
            "E1 forms": _rule._THREAT_E1_FORMS_EN,
            "E1 be": _rule._THREAT_E1_BE_EN,
            "E1 persons": _rule._THREAT_E1_PERSONS_EN,
        }
        for name, listed in values.items():
            for value in listed:
                if name == "acts ES":
                    value = stems[value]
                    ok = any(w.startswith(tripwire._fold(value))
                             for ws in words for w in ws)
                else:
                    ok = seen(value)
                if not ok:
                    missing.append((name, value))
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
                   "_THREAT_PUNCT"}
        self.assertEqual(set(declared) - derived, set(_PINNED),
                         "a list the rule reads is declared and not pinned")
        self.assertEqual(
            (tripwire.TRIPWIRE_VERSION, tripwire.RESERVED_WORD_VERSION,
             dz._LEXICON_LABEL, dz._RESERVED_LABEL),
            ("v1.21", "v1.16", "v1.21", "v1.16"))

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
        got = {k: (held is None or tripwire.tripwire_hit(held),
                   twin is None or not tripwire.tripwire_hit(twin))
               for k, (held, twin) in rows.items()}
        self.assertEqual({k: v for k, v in got.items() if v != (True, True)},
                         {}, "a declared word does not move the verdict as "
                         "its row says")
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
                    tripwire._fold_lexicon(text)) is not None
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
                  "glued and stretched": fill("va amatarmeee ahacerrr ")}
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


class _ThreatPasses:
    """What the three classes below share, and no test: the third change's
    pass (`dz`) through the webhook and the worker's beat, each test on its
    own fictional campus."""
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

    def _no_part_of_her_words(self, held):
        """Kind (d): not even a part of her words, four letters of a word as
        the fold writes it, reaches her sealed record or any page (a part
        that is only hex letters is left out, since a hash may spell it)."""
        cards = [self._card(words) for words, _r in held]
        pages = " ".join(dz._values(b) for b in gh.cutc_pages(self)
                         + self._page_sent(cards))
        leaked = {}
        for (words, _r), card in zip(held, cards):
            sealed = dz._values(self._received(card))
            parts = {w[:4] for w in dz._words_of(words)
                     if not set(w[:4]) <= set("abcdef")}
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


class AThreatIsHeldAndPaged(_ThreatPasses, unittest.TestCase):
    """The tests written out here, and the first share of the passes
    (`_PASSES` below)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")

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


class AThreatIsHeldAndPagedSecondShare(_ThreatPasses, unittest.TestCase):
    """The second share of the passes (`_PASSES` below)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")


class AThreatIsHeldAndPagedThirdShare(_ThreatPasses, unittest.TestCase):
    """The third share of the passes (`_PASSES` below)."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")


def _pass_test(kind, k):
    def test(self):
        getattr(self, "_" + kind)(k)
    test.__doc__ = f"The {kind} set, pass {k + 1}: held, laned, answered, " \
                   "paged; no part of her words sealed or paged."
    test.drives = (kind, k)
    return test


#: Every pass once, in the order of its set: (its name, its set, its chunk).
_PASSES = ([("test_2_the_COVERING_SET_pass_%02d" % (k + 1), "cover", k)
            for k in range(len(_chunks(_COVER)))]
           + [("test_8_an_ACCEPTED_FALSE_ALARM_is_HELD_and_PAGED_by_decision_"
               "pass_%02d" % (k + 1), "accepted", k)
              for k in range(len(_chunks(_ACCEPTED)))])
#: The three classes stand in the source so that a runner can give each a
#: process of its own; no pass needs another. The shares are about equal in
#: SQL statements, the first class's other tests counted. The third takes
#: whatever is left, so a pass that a longer list adds is driven too; test 1d
#: reads from the collected tests that all of them are, each once.
for _at, (_name, _kind, _k) in enumerate(_PASSES):
    setattr(AThreatIsHeldAndPaged if _at < 11
            else AThreatIsHeldAndPagedSecondShare if _at < 25
            else AThreatIsHeldAndPagedThirdShare,
            _name, _pass_test(_kind, _k))
del _at, _name, _kind, _k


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
