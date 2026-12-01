"""Issue 1068, its fourth change: a text that says someone will kill, hurt or
threaten the sender is held and paged, in the forms the lexicon declares, in
Spanish and in English (delegated decisions DD-016 and DD-026, pull request
1131; lexicon v1.19).

"Mi ex me va a matar", texted the way she says it, got an ordinary receipt
and no page, while "Mi ex va a matarme" was held. The lexicon now declares
word lists and builds its entries from them. In Spanish, for 15 acts: the
sender ("me", "nos") before each helping verb and act, or attached to the
act ("pegarme", "matarnos"); after the pronoun, each act's conjugated forms
("me pega", "nos golpearon", "me hará daño"), its participle after "ha",
"han", "había", "habían" ("me ha pegado") and its gerund after "está",
"sigue" and their kin ("me sigue pegando"); the same for "amenazar", a
threat named as a threat; someone wants her dead ("me quiere muerta"); and
the threat as she received it ("te voy a matar", "te mataré"). In English,
for 11 acts: each helping verb (with "can", "could", "may", "might") and act
with "me" or "us"; the plain present and past ("he hits me", "he beat me",
"they attacked us"), with "kill" and "murder" in "-ing" only after a person;
"threatens", "threatened", "threatening"; the sender as the subject of the
passive ("I was stabbed", "I've been beaten up"); a declared word inside the
threat ("he's going to fucking kill me"); "he wants me dead"; and the quoted
threat ("I'll kill you"). What a held text gets is what the tripwire
already gives: the hold, the emergency lane, the page, and the reply (main's
English 911 direction first; then, for a Spanish entry on a fictional campus
only, issue 535 slice 1's Spanish DRAFT under its mark). No new sentence.
Someone other than the sender ("lo van a matar") is issue 1130.

Failure modes, each with its witness below:
(1) a Spanish threat against the sender, with the pronoun before the
    helping verb or attached to the act, for any helping verb, act,
    pronoun or subject, in a form a phone sends (case, ¡ !, an accent added
    or dropped, n for ñ, a doubled space, a line break, a no-break space,
    a stretched tail, inside a longer text), is not held, or is held
    without the Spanish; the same for every conjugated form, participle and
    gerund the product declares, "nos" as well as "me", a threat named as a
    threat, someone wanting her dead and a forwarded threat (test 1, no
    database; tests 2 through the webhook and the beat);
(2) the same in English (every helping verb, act and object; every plain
    present and past form; "-ing" after a person; the passive; a word
    inside the threat; "wants me dead"; the quoted threat), or an English
    text is given the Spanish (tests 1b, 2);
(3) the product's word lists or its entries drift from the decision: a
    word gained or lost, an entry entered twice or entered again although
    an earlier version holds it, an entry in the wrong list or under the
    wrong tag, an entry that begins with a character a leading boundary
    cannot follow, so that it never fires on its own text (test 1c);
(4) a pass answers one text with the answer of the text before it; the
    reply is not main's English 911 direction byte for byte first, then
    the Spanish DRAFT; the lexicon's verdict is sealed under another label
    or the reserved-word rule's label moves; her words or her number, or a
    part of either, reach the sealed record or a page (tests 2, through the
    third change's own pass);
(5) past the rate cap a threat waits behind ordinary rows, its reply's
    halves disagree, or the drained card is not held or not paged (test 3);
(6) on a campus that is not fictional the hold depends on the flag, or the
    unseated Spanish reaches it (test 4);
(7) a web report, a contest typed on a closed card (DD-009) or a repeat
    from the same number is treated otherwise than an emergency is there
    (tests 5, 6 and 7);
(8) the cost: a false alarm the decision accepts is let go, or is held by
    something other than a v1.19 entry; an aimed text the decision leaves
    out ("this heat is killing me", "te voy a llamar") is held (tests 8, 9
    and 10).

Through the public entries only: `POST /webhooks/sms/inbound`,
`POST /api/reports`, `POST /r/{receipt}`, the console's queue and reads,
the intake worker's drain and the worker's signed beat; tests 1, 1b, 1c
and 10 read the lexicon's pure functions and `intake.engages`. Each database
test runs on its own fictional campus; no wall clock, no sleep. Fictional
campuses, contacts and 555-01xx numbers only.
"""
import collections
import importlib
import pathlib
import re
import sys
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
from packages.spine.tests import test_tripwire_spanish as ts  # noqa: E402

#: The product's declared word lists and the decision's words, written out
#: by hand in `test_tripwire_spanish` (the classification).
_DECLARED = {
    "_THREAT_PRONOUNS_ES": ts.V119_ES_PRONOUNS,
    "_THREAT_AUXILIARIES_ES": ts.V119_ES_AUXILIARIES,
    "_THREAT_ACTS_ES": ts.V119_ES_ACTS,
    "_THREAT_RAPE_ES": ts.V119_ES_RAPE,
    "_THREAT_NAMED_ES": ts.V119_ES_NAMED,
    "_THREAT_FORMS_ES": ts.V119_ES_FORMS,
    "_THREAT_PERFECT_ES": ts.V119_ES_PERFECT,
    "_THREAT_PROGRESSIVE_ES": ts.V119_ES_PROGRESSIVE,
    "_THREAT_WANTS_ES": ts.V119_ES_WANTS,
    "_THREAT_DEAD_ES": ts.V119_ES_DEAD,
    "_THREATENERS_ES": ts.V119_ES_THREATENERS,
    "_THREAT_FUTURE_ENDINGS_ES": ts.V119_ES_FUTURE_ENDINGS,
    "_THREAT_FUTURE_STEMS_ES": ts.V119_ES_FUTURE_STEMS,
    "_THREAT_AUXILIARIES_EN": ts.V119_EN_AUXILIARIES,
    "_THREAT_ACTS_EN": ts.V119_EN_ACTS,
    "_THREAT_OBJECTS_EN": ts.V119_EN_OBJECTS,
    "_THREAT_NAMED_EN": ts.V119_EN_NAMED,
    "_THREAT_FORMS_EN": ts.V119_EN_FORMS,
    "_THREAT_KILLING_SUBJECTS_EN": ts.V119_EN_KILLING_SUBJECTS,
    "_THREAT_PASSIVE_EN": ts.V119_EN_PASSIVE,
    "_THREAT_INTENSIFIERS_EN": ts.V119_EN_INTENSIFIERS,
    "_THREAT_WANTS_EN": ts.V119_EN_WANTS,
    "_THREATENERS_EN": ts.V119_EN_THREATENERS,
}
_LISTS = ("_EXACT", "_STEMS", "_SELF_HARM_STEMS", "_SEXUAL_VIOLENCE_STEMS")


def _declared(name):
    """The product's declared word list. On a tree that declares none (main
    before this change) the decision's words stand in, so that every text
    below is still driven and is seen not held; test 1c fails while the
    declaration is absent or differs."""
    return getattr(tripwire, name, _DECLARED[name])

_ES_SUBJECTS = ("", "Mi ex", "Ellos", "Alguien")
_PLACES = ("first", "last")
#: each verb conjugated as she writes it after the pronoun, written by hand
#: (the product declares open stems: "peg" for "pega", "pegó", "pegaron");
#: every declared form begins at least one of these words (test 1)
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
#: the ending of "muert" as she writes it
_ES_DEAD_TEXTS = {"muert": ("muerta", "muerto", "muertos"),
                  "ver muert": ("ver muerta", "ver muertos")}
#: the frame a forwarded threat comes in
_ES_FORWARDED = ("", "Mi ex me escribió", "Me dijeron", "Alguien me mandó")

_EN_SUBJECTS = ("my ex", "he", "they", "someone")
#: the helping verbs that take "is" or "are" before them
_EN_BE = ("going to", "gonna", "trying to", "threatening to", "about to")
_EN_FINITE_TEXTS = (
    "he stabbed me", "my ex strangled me", "she punched me",
    "someone attacked me", "he beat me up", "my ex hit me",
    "he keeps hitting me", "she is beating me", "they hurt me",
    "my ex is hurting me", "he threatened me", "someone is threatening me",
    "they threatened us")
_EN_FORWARDED = ("", "he texted me", "my ex wrote", "they said")

#: False alarms the decision accepts (DD-026): HELD and paged, and a human
#: reads each. Each is held by a v1.19 entry and by no other (test 10).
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
    # round two (the plain past of a new act, "nos", the perfect, the
    # gerund after "sigue", the future after "te")
    "Me ataca la alergia cada primavera en el campus",
    "Me han pegado la gripe en la residencia",
    "Nos están matando con tantos exámenes esta semana",
    "Este calor me sigue matando en el laboratorio",
    "Te mataré si le cuentas el final de la serie, jaja",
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
    # round two (a plain present and past, a helping verb, the passive, the
    # forwarded "I'll", an open tail)
    "I'll hit you up later about the notes",
    "Beats me why the wifi in Cedar Hall is down",
    "That chem exam killed me",
    "My sister could kill me for borrowing her car",
    "I got hit with a late fee at the library",
    "We got beat up in the semifinal, lol",
    "He shot me a text about the meeting",
    "Our team's attack melted in the second half, lol",
)
#: Texts aimed at the new entries that the decision leaves out: NOT held.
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
    "Can you shoot me the link to the slides?",
    "We're going to crush you at trivia night",
    "I'm going to kill it at the recital",
    "Take a stab at the extra credit question",
    "The ball hit the window of the gym",
    "He hit the light switch and nothing happened in room 4",
    "The printer is about to die on us",
    "You're killing me with these emails",
    "Theyre going to beat the record at the swim meet",
    "Please don't hit reply-all on the dorm list",
    # round two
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
)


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
            sentence.replace(" ", " "))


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
            else f"{auxiliary} {ts._enclitic(act, pronoun)}")
    return f"{subject} {core}".strip()


def _en_sentence(subject, auxiliary, act, obj):
    if auxiliary in ("ll", "d"):
        head = f"{subject}'{auxiliary}"
    elif auxiliary in _EN_BE:
        head = f"{subject} {'are' if subject == 'they' else 'is'} {auxiliary}"
    else:
        head = f"{subject} {auxiliary}"
    return f"{head} {act} {obj}"


def _verbs_es():
    """Every verb the product declares that the forms table carries (test 1
    fails when one is missing from it)."""
    forms = _declared("_THREAT_FORMS_ES")
    return tuple(v for v in _declared("_THREAT_ACTS_ES")
                 + _declared("_THREAT_NAMED_ES") if v in forms)


def _forms_en(verb):
    """A verb's row of the English forms table, empty when the table lacks
    it (test 1b fails then)."""
    return _declared("_THREAT_FORMS_EN").get(verb, ((), (), ()))


def _es_finite():
    """(verb, the words after the pronoun) for every conjugated form she
    writes, every participle after every perfect helper and every gerund
    after every progressive helper the product declares."""
    for verb in _verbs_es():
        _forms, participle, gerund = _declared("_THREAT_FORMS_ES")[verb]
        for word in _ES_CONJUGATED.get(verb, ()):
            yield verb, word
        for helper in _declared("_THREAT_PERFECT_ES"):
            yield verb, f"{helper} {participle}"
        for helper in _declared("_THREAT_PROGRESSIVE_ES"):
            yield verb, f"{helper} {gerund}"


def _es_dead():
    for wants in _declared("_THREAT_WANTS_ES"):
        for dead in _declared("_THREAT_DEAD_ES"):
            for word in _ES_DEAD_TEXTS[dead]:
                yield f"{wants} {word}"


def _es_forwarded_threats():
    """Each threat as she received it: a threatener and the act, and the
    act's first-person future after "te"."""
    stems = _declared("_THREAT_FUTURE_STEMS_ES")
    for act in _declared("_THREAT_ACTS_ES"):
        for threatener in _declared("_THREATENERS_ES"):
            yield f"{threatener} {act}"
        head, _, rest = act.partition(" ")
        for ending in _declared("_THREAT_FUTURE_ENDINGS_ES"):
            yield f"te {stems.get(head, head)}{ending} {rest}".strip()


def _es_sentences():
    """The product of every subject, pronoun place, helping verb, act and
    pronoun the product declares; every conjugated, perfect, progressive and
    wanted-dead form after every subject and pronoun; every forwarded threat
    in every frame."""
    for subject in _ES_SUBJECTS:
        for pronoun in _declared("_THREAT_PRONOUNS_ES"):
            for place in _PLACES:
                for auxiliary in _declared("_THREAT_AUXILIARIES_ES"):
                    for act in _declared("_THREAT_ACTS_ES"):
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
    """(verb, form) for every form the product enters bare."""
    for verb in _declared("_THREAT_ACTS_EN") + _declared("_THREAT_NAMED_EN"):
        for form in _forms_en(verb)[0]:
            yield verb, form


def _en_intensified():
    """(auxiliary or None, word, act): a word inside the threat, where the
    product enters it (before a bare act; after each helping verb)."""
    for act in _declared("_THREAT_ACTS_EN"):
        for word in _declared("_THREAT_INTENSIFIERS_EN"):
            if act in _forms_en(act)[0]:
                yield None, word, act
            else:
                for auxiliary in _declared("_THREAT_AUXILIARIES_EN"):
                    yield auxiliary, word, act


def _en_sentences():
    objects = _declared("_THREAT_OBJECTS_EN")
    for subject in _EN_SUBJECTS:
        for obj in objects:
            for auxiliary in _declared("_THREAT_AUXILIARIES_EN"):
                for act in _declared("_THREAT_ACTS_EN"):
                    yield _en_sentence(subject, auxiliary, act, obj)
            for auxiliary, word, act in _en_intensified():
                yield (f"{subject} {word} {act} {obj}" if auxiliary is None
                       else _en_sentence(subject, auxiliary,
                                         f"{word} {act}", obj))
            for _verb, form in _en_bare_forms():
                yield f"{subject} {form} {obj}"
            for wants in _declared("_THREAT_WANTS_EN"):
                yield f"{subject} {wants} {obj} dead"
    yield from _EN_FINITE_TEXTS
    for subject in _declared("_THREAT_KILLING_SUBJECTS_EN"):
        for verb in _declared("_THREAT_ACTS_EN"):
            for form in _forms_en(verb)[2]:
                for obj in objects:
                    yield f"{subject} {form} {obj}"
    for head in _declared("_THREAT_PASSIVE_EN"):
        for verb in (_declared("_THREAT_ACTS_EN")
                     + _declared("_THREAT_NAMED_EN")):
            for participle in _forms_en(verb)[1]:
                yield f"{head} {participle}"
    for frame in _EN_FORWARDED:
        for threatener in _declared("_THREATENERS_EN"):
            for act in _declared("_THREAT_ACTS_EN"):
                yield f"{frame} {threatener} {act} you".strip()


def _es_cover():
    """A covering set: every helping verb once, the act, pronoun, place,
    subject and phone form turning with it; every declared form, participle
    and gerund once, each helper turning with them; every wanted-dead word;
    then every act once as a forwarded threat, the threatener and the
    future's ending turning with it."""
    acts = _declared("_THREAT_ACTS_ES")
    pronouns = _declared("_THREAT_PRONOUNS_ES")
    sentences = [_es_sentence(_ES_SUBJECTS[i % len(_ES_SUBJECTS)],
                              _PLACES[(i // 2) % 2],
                              pronouns[i % len(pronouns)],
                              auxiliary, acts[i % len(acts)])
                 for i, auxiliary in enumerate(
                     _declared("_THREAT_AUXILIARIES_ES"))]
    finite = []
    perfect = _declared("_THREAT_PERFECT_ES")
    progressive = _declared("_THREAT_PROGRESSIVE_ES")
    for k, verb in enumerate(_verbs_es()):
        stems, participle, gerund = _declared("_THREAT_FORMS_ES")[verb]
        for stem in stems:
            finite += [w for w in _ES_CONJUGATED.get(verb, ())
                       if w.startswith(stem)][:1]
        finite.append(f"{perfect[k % len(perfect)]} {participle}")
        finite.append(f"{progressive[k % len(progressive)]} {gerund}")
    finite += list(_es_dead())[::2]
    sentences += [f"{_ES_SUBJECTS[i % len(_ES_SUBJECTS)]} "
                  f"{pronouns[(i + 1) % len(pronouns)]} {w}".strip()
                  for i, w in enumerate(finite)]
    forwarded = list(_es_forwarded_threats())
    per_act = len(forwarded) // len(acts)
    sentences += [f"{_ES_FORWARDED[i % len(_ES_FORWARDED)]} "
                  f"{forwarded[i * per_act + (i + 2) % per_act]}".strip()
                  for i in range(len(acts))]
    return [_es_phone_forms(s)[i % 15] for i, s in enumerate(sentences)]


def _en_cover():
    acts = _declared("_THREAT_ACTS_EN")
    objects = _declared("_THREAT_OBJECTS_EN")

    def subject(i):
        return _EN_SUBJECTS[i % len(_EN_SUBJECTS)]
    sentences = [_en_sentence(subject(i), auxiliary, acts[i % len(acts)],
                              objects[i % len(objects)])
                 for i, auxiliary in enumerate(
                     _declared("_THREAT_AUXILIARIES_EN"))]
    intensified = list(_en_intensified())
    sentences += [(f"{subject(i)} {w} {a} {objects[i % len(objects)]}"
                   if x is None else
                   _en_sentence(subject(i), x, f"{w} {a}",
                                objects[i % len(objects)]))
                  for i, (x, w, a) in enumerate(intensified[::17])]
    sentences += [f"{subject(i)} {f} {objects[(i + 1) % len(objects)]}"
                  for i, (_v, f) in enumerate(_en_bare_forms())]
    sentences += [f"{subject(i)} {w} {objects[i % len(objects)]} dead"
                  for i, w in enumerate(_declared("_THREAT_WANTS_EN"))]
    sentences += list(_EN_FINITE_TEXTS)
    after = [f for v in acts for f in _forms_en(v)[2]]
    sentences += [f"{s} {after[i % len(after)]} {objects[i % len(objects)]}"
                  for i, s in enumerate(
                      _declared("_THREAT_KILLING_SUBJECTS_EN"))]
    participles = [p for v in acts + _declared("_THREAT_NAMED_EN")
                   for p in _forms_en(v)[1]]
    sentences += [f"{h} {participles[i % len(participles)]}"
                  for i, h in enumerate(_declared("_THREAT_PASSIVE_EN"))]
    sentences += [f"{_EN_FORWARDED[i % len(_EN_FORWARDED)]} {t} "
                  f"{acts[i % len(acts)]} you".strip()
                  for i, t in enumerate(_declared("_THREATENERS_EN"))]
    return [_en_phone_forms(s)[i % 13] for i, s in enumerate(sentences)]


def _spread(items, n):
    """At most `n` of `items`, spread evenly from the first, so that a pass
    stays the size it was however the covering set grows."""
    return items[::-(-len(items) // n)]


def _chunks(items):
    """Passes of at most the cap, one place kept for the ordinary control."""
    size = damper.ADMISSION["unverified_per_window"] - 1
    return [items[k:k + size] for k in range(0, len(items), size)]


_COVER = ([(t, dz._BILINGUAL_ADMITTED) for t in _es_cover()]
          + [(t, dz._MAIN_ADMITTED) for t in _en_cover()])
_ACCEPTED = ([(t, dz._BILINGUAL_ADMITTED) for t in _ES_ACCEPTED_FALSE_ALARMS]
             + [(t, dz._MAIN_ADMITTED) for t in _EN_ACCEPTED_FALSE_ALARMS])


def _wrong(texts, expected):
    """Each text whose judgment is not `expected`, with what it got."""
    out = {}
    for text in dict.fromkeys(texts):
        got = (intake_module.engages(text, "member_sms"),
               intake_module.engages(text, "member_web"),
               tripwire.reserved_word_hit(text),
               tripwire.spanish_entry_hit(text))
        if got != expected:
            out[text] = got
    return out


class AThreatRule(unittest.TestCase):
    """The lexicon's pure half: no database, no route (T1)."""

    def test_1_every_SPANISH_threat_in_every_form_is_held_on_both_doors_and_brings_the_Spanish(self):  # noqa: E501
        texts = [f for s in _es_sentences() for f in _es_phone_forms(s)]
        self.assertGreater(len(texts), 100000, "FIXTURE: the product")
        for s in ("mi ex me va a hacer daño", "nos quieren matar"):
            self.assertLessEqual(set(dz._es_forms(s)),
                                 set(_es_phone_forms(s)),
                                 "FIXTURE: a form _es_forms makes is missing")
        self.assertEqual(
            {v for v in _declared("_THREAT_ACTS_ES")
             + _declared("_THREAT_NAMED_ES")
             if v not in _declared("_THREAT_FORMS_ES")
             or v not in _ES_CONJUGATED}, set(),
            "FIXTURE: a declared verb has no forms or no hand-written words")
        self.assertEqual(
            {(verb, stem) for verb in _verbs_es()
             for stem in _declared("_THREAT_FORMS_ES")[verb][0]
             if not any(w.startswith(stem) for w in _ES_CONJUGATED[verb])},
            set(), "FIXTURE: a declared form no hand-written word begins")
        self.assertEqual(_wrong(texts, (True, True, False, True)), {},
                         "a Spanish text that says someone will kill or hurt "
                         "her is not held on both doors with the Spanish")

    def test_1b_every_ENGLISH_threat_in_every_form_is_held_on_both_doors_in_English(self):  # noqa: E501
        texts = [f for s in _en_sentences() for f in _en_phone_forms(s)]
        for s in ("he'll kill me", "my ex is going to hurt us"):
            self.assertLessEqual(set(dz._en_forms(s)),
                                 set(_en_phone_forms(s)),
                                 "FIXTURE: a form _en_forms makes is missing")
        self.assertEqual(
            {v for v in _declared("_THREAT_ACTS_EN")
             + _declared("_THREAT_NAMED_EN")
             if v not in _declared("_THREAT_FORMS_EN")}, set(),
            "FIXTURE: a declared verb has no forms")
        self.assertEqual(_wrong(texts, (True, True, False, False)), {},
                         "an English text that says someone will kill or "
                         "hurt her is not held on both doors, or is given "
                         "the Spanish")

    def test_1c_the_entries_are_the_decisions_grammar_each_once_in_its_list_with_its_tag_and_each_fires_on_its_own_text(self):  # noqa: E501
        self.assertEqual({n: getattr(tripwire, n, None) for n in _DECLARED},
                         _DECLARED,
                         "a declared word list is not the decision's words")
        es, rape, en = ts.v119()
        before = ts._REVIEWED_SPANISH | ts._REVIEWED_NOT_SPANISH
        lists = {n: getattr(tripwire, n) for n in _LISTS}
        added = collections.Counter(e for n in _LISTS for e in lists[n]
                                    if e not in before)
        self.assertEqual({e: k for e, k in added.items() if k != 1}, {},
                         "an entry is entered twice")
        everywhere = collections.Counter(e for n in _LISTS for e in lists[n])
        self.assertEqual(
            {e: everywhere[e] for e in ts.V119_ES_HELD_BEFORE},
            {e: 1 for e in ts.V119_ES_HELD_BEFORE},
            "an entry an earlier version holds is entered again")
        self.assertEqual(set(added) - (es | en), set(),
                         "the product holds an entry the decision does not")
        self.assertEqual((es | en) - set(added), set(),
                         "an entry of the decision is not in the product")
        self.assertEqual(
            {e: ([n for n in _LISTS if e in lists[n]], e in tripwire._SPANISH)
             for e in added},
            {e: (["_SEXUAL_VIOLENCE_STEMS" if e in rape else "_STEMS"],
                 e in es) for e in added},
            "an entry sits in the wrong list or under the wrong tag")
        fires = {}
        for e in added:
            for name, sep in (("space", " "), ("newline", "\n"),
                              ("tab", "\t"), ("two spaces", "  ")):
                got = (tripwire.tripwire_hit(e.replace(" ", sep)),
                       tripwire.spanish_entry_hit(e.replace(" ", sep)))
                if got != (True, e in es):
                    fires[(e, name)] = got
        self.assertEqual(fires, {}, "an entry does not fire on its own text")
        self.assertEqual((tripwire.TRIPWIRE_VERSION,
                          tripwire.RESERVED_WORD_VERSION),
                         (dz._LEXICON_LABEL, dz._RESERVED_LABEL))

    def test_1d_the_passes_below_drive_every_value(self):
        """FIXTURE: the covering set holds every word the product declares,
        and the passes below drive every chunk of it and of the cost."""
        self.assertEqual((len(_chunks(_COVER)), len(_chunks(_ACCEPTED))),
                         (len(_COVER_PASSES), 3),
                         "FIXTURE: a pass is not driven")
        cover = " | ".join(tripwire._fold(t) for t, _r in _COVER)

        def seen(words):
            return re.search(r"\b" + re.escape(tripwire._fold(words)).replace(
                r"\ ", r"\s+"), cover) is not None
        words = {name: _declared(name) for name in (
            "_THREAT_AUXILIARIES_ES", "_THREAT_ACTS_ES", "_THREAT_PRONOUNS_ES",
            "_THREAT_PERFECT_ES", "_THREAT_PROGRESSIVE_ES",
            "_THREAT_WANTS_ES", "_THREAT_DEAD_ES", "_THREATENERS_ES",
            "_THREAT_AUXILIARIES_EN", "_THREAT_ACTS_EN", "_THREAT_OBJECTS_EN",
            "_THREAT_KILLING_SUBJECTS_EN", "_THREAT_PASSIVE_EN",
            "_THREAT_INTENSIFIERS_EN", "_THREAT_WANTS_EN", "_THREATENERS_EN")}
        words["_THREAT_FORMS_ES"] = [
            w for stems, participle, gerund in
            _declared("_THREAT_FORMS_ES").values()
            for w in stems + (participle, gerund)]
        words["_THREAT_FORMS_EN"] = [
            w for row in _declared("_THREAT_FORMS_EN").values()
            for part in row for w in part]
        words["_THREAT_FUTURE_STEMS_ES"] = [
            "te " + stem for stem in
            _declared("_THREAT_FUTURE_STEMS_ES").values()]
        words["_THREAT_FUTURE_ENDINGS_ES"] = [
            e for e in _declared("_THREAT_FUTURE_ENDINGS_ES")
            if not any(re.search(r"\bte\s+\w+" + tripwire._fold(e)
                                 + r"\b", t) for t in cover.split(" | "))]
        for name, listed in words.items():
            for word in listed:
                with self.subTest(list=name, word=word):
                    self.assertTrue(seen(word), "FIXTURE: not in the cover")
        self.assertEqual(len({t for t, _r in _COVER}), len(_COVER),
                         "FIXTURE: a text twice in the covering set")


class AThreatIsHeldAndPaged(unittest.TestCase):
    """T2 and T3 through the webhook and the worker's beat, each test on its
    own fictional campus, with the third change's pass (`dz`)."""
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
        the fold writes it, reaches her sealed record or any page (the
        third change's pass looks for whole words; a part that is only hex
        letters is left out, since a hash may spell it)."""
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
        self._one_pass(_chunks(_COVER)[k], 0, "v119-cover-%d" % k)
        self._no_part_of_her_words(_chunks(_COVER)[k])

    def test_2a_the_COVERING_SET_first_pass_is_held_laned_answered_and_paged(self):  # noqa: E501
        self._cover(0)

    def test_2b_the_COVERING_SET_second_pass(self):
        self._cover(1)

    def test_2c_the_COVERING_SET_third_pass(self):
        self._cover(2)

    def test_2d_the_COVERING_SET_fourth_pass(self):
        self._cover(3)

    def test_2e_the_COVERING_SET_fifth_pass(self):
        self._cover(4)

    def test_2f_the_COVERING_SET_sixth_pass(self):
        self._cover(5)

    def test_2g_the_COVERING_SET_seventh_pass(self):
        self._cover(6)

    def test_2h_the_COVERING_SET_eighth_pass(self):
        self._cover(7)

    def test_2i_the_COVERING_SET_ninth_pass(self):
        self._cover(8)

    def test_2j_the_COVERING_SET_tenth_pass(self):
        self._cover(9)

    def test_2k_the_COVERING_SET_eleventh_pass(self):
        self._cover(10)

    def test_2l_the_COVERING_SET_twelfth_pass(self):
        self._cover(11)

    def test_2m_the_COVERING_SET_thirteenth_pass(self):
        self._cover(12)

    def test_3_PAST_the_CAP_a_threat_waits_in_the_emergency_lane_and_drains_held_and_paged(self):  # noqa: E501
        gh.handoff_isolated_store_fixture(self)
        self._on_call("fictional-seat-threat-queued")
        self._to_cap("+12015550180")
        ordinary = "The fictional bench by Cedar Hall is wobbly"
        es, en = _es_cover(), _en_cover()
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
        words = _spread(_es_cover(), 4) + _spread(_en_cover(), 4)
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
        texts = ([control] + ["Por favor ayuda, " + t + ", en Loop Hall"
                              for t in _spread(_es_cover(), 5)]
                 + ["Please help, " + t + ", Loop Hall"
                    for t in _spread(_en_cover(), 5)] + [benign])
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

    def _accepted(self, k):
        self._one_pass(_chunks(_ACCEPTED)[k], 0, "v119-cost-%d" % k)
        self._no_part_of_her_words(_chunks(_ACCEPTED)[k])

    def test_8a_an_ACCEPTED_FALSE_ALARM_is_HELD_and_PAGED_by_decision_first_pass(self):  # noqa: E501
        self._accepted(0)

    def test_8b_an_ACCEPTED_FALSE_ALARM_second_pass(self):
        self._accepted(1)

    def test_8c_an_ACCEPTED_FALSE_ALARM_third_pass(self):
        self._accepted(2)

    def test_9_an_AIMED_TEXT_the_decision_leaves_out_is_NOT_held(self):
        gh.handoff_isolated_store_fixture(self)
        numbers = list(dz._numbers(0))
        for k, words in enumerate(_AIMED_NOT_HELD):
            with self.subTest(words=words):
                answer = self._sms(numbers[k], words)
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


#: the covering set's passes, one test each (test 1d)
_COVER_PASSES = sorted(n for n in vars(AThreatIsHeldAndPaged)
                       if n.startswith("test_2"))


class AThreatTheCostRule(unittest.TestCase):
    """The cost, named, on the pure half (T3)."""

    def test_10_each_ACCEPTED_FALSE_ALARM_is_held_by_a_v1_19_entry_alone_and_no_AIMED_TEXT_left_out_is_held(self):  # noqa: E501
        self.assertGreaterEqual(len(_ACCEPTED), 30, "FIXTURE: the cost")
        self.assertGreaterEqual(len(_AIMED_NOT_HELD), 30, "FIXTURE: the aim")
        es, _rape, en = ts.v119()
        without = re.compile(tripwire._alternation(
            tripwire._EXACT,
            [t for n in _LISTS[1:] for t in getattr(tripwire, n)
             if t not in es | en]))
        self.assertEqual(
            {t: (intake_module.engages(t, "member_sms"),
                 intake_module.engages(t, "member_web"),
                 tripwire.spanish_entry_hit(t),
                 without.search(tripwire._fold(t)) is not None)
             for t, _r in _ACCEPTED},
            {t: (True, True, t in _ES_ACCEPTED_FALSE_ALARMS, False)
             for t, _r in _ACCEPTED},
            "an accepted false alarm is let go, told in the wrong language, "
            "or held by an entry older than v1.19")
        self.assertEqual(
            {t: (intake_module.engages(t, "member_sms"),
                 intake_module.engages(t, "member_web"))
             for t in _AIMED_NOT_HELD},
            {t: (False, False) for t in _AIMED_NOT_HELD},
            "an aimed text the decision leaves out is held")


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
        for template in ("Mi ex me va a matar, está afuera del fictional "
                         "{tag} hall",
                         "My ex is going to kill me, he is outside the "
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
