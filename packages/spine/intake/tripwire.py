# The §5.1a versioned keyword tripwire — runs BEFORE U1 with NO model
# dependency (D-026 leg ii). Multilingual by law (BS-26): the 2:14 AM
# reporter is disproportionately LEP night-shift staff. Recall-biased:
# a false positive routes toward the emergency screen and understanding
# continues — the cheap direction. The lexicon is one input, not the whole
# floor (SEC-4): the surface's affirmative control is pass 2's leg, and the
# lexicon grows from missed-emergency eval cases as an adversarial corpus.
import re
import unicodedata

# v1.2 — the re-read's catch cured: v1.1 put BOTH boundaries on every
# word and silently killed plural/inflected recall (weapons · explosions ·
# fires · inconscientes · armas · fuegos) — the precision direction again,
# on the recall floor. Only "gas" ever had a proven collision ("gasket"),
# so ONLY "gas" carries the trailing boundary; every other term matches
# open-prefix as v1 did. v1.1 stays sealed in the payloads it judged —
# the version bump is the record.
# v1.3 — the slice-close redundancy pass's finding: the lexicon missed
# the gravest phrasings INSIDE the primary supported language — cardiac
# ("not breathing"), weapon-event ("active shooter", "gunman"), and the
# collapse/overdose/choking/seizure family. This IS the adversarial
# corpus growing, arriving from a red-team instead of from a person's
# bad night, which is the cheaper way to learn it.
# v1.4 — the door caught v1.3's own cure going the WRONG WAY: deleting
# bare "shooting" to kill a nuisance false positive ("shooting a video")
# silently cost recall on the gravest class — "there is a shooting in
# the student union" stopped firing. Phrase-gated instead. The rule this
# leaves behind: on a life-safety floor, NEVER trade a false positive
# away for a false negative; gate the phrase, or keep the noise.
# v1.5 — the confirming door's P3 gap list taken rather than docketed
# (school shooting · people ARE shooting · keeps shooting · shooting
# on). Gating leaks BY CONSTRUCTION: it covers the inflections listed
# and no others, so this list is never "done" — it widens at every
# touch, and a cheap recall gain always beats carrying a known miss.
# v1.6 — 2026-09-28, September 2 ruling 14 / PR-29: EXACT loses only
# its leading boundary. Its trailing boundary, STEMS and fold are unchanged.
# The seed description below records the pre-ruling two-boundary behavior;
# now xgas reaches the floor, while gasket still does not.
# v1.7 GS-1 source cut, 2026-10-03 (Q35/R235 exact-write release).
# Provenance: founder-ratified v0 (2026-09-03); the accepted Oct-01 GS plan,
# its original witness brief A3, and the Oct-02 settlement-delta door adopted
# by PR276. These continuation records are not claims of landed-main authority.
# All 144 original entries remain, including the duplicate self-harm "suicid".
# The six Spanish/eight English selected pairs are implemented here; native
# review and full consumer/floor evidence remain owed. Selected GS1b recall-
# preserving format-character handling remains unimplemented in this cut.
# Historical regex timings (8-10 and 23-40 ms per 20,000-character call at the old
# named cuts in the GS plan/door) are observations, not a current proved bound.
# evidence/briefs/drive_d02_claims.py remains unchanged, stale and unexecuted.
# The selected "dragging her into" gate remains: it loses bare "dragging her"
# plus any ending not on the list; the A3 entries kept win back just the cases they cover.
# NEVER trade a false positive away for a false negative; gate the phrase, or keep the noise
# A hit is not told apart by tense: a matching past disclosure takes the same
# lane, hold, page and emergency SMS reply as a present danger. R218's
# own-screen crisis/confidential resources, SV1, GS1b, EM2x and TW3 remain owed.
# v1.14 — not a lexicon version: it labels the reserved-word rule at the foot
# of this file (`RESERVED_WORD_VERSION`), sealed under its own `reserved_word`
# key. `tripwire_hit` is unchanged, so the lexicon stays v1.7; v1.8 to v1.13
# are skipped because an unlanded lexicon line already used them.
# v1.15 (2026-10-31) — not a lexicon version either: the same reserved-word
# rule gains one clause, a text whose every word is HELP (see the foot of this
# file). `tripwire_hit` is unchanged, so the lexicon stays v1.7.
# v1.16 (2026-11-30) — not a lexicon version either: the same reserved-word
# rule gains the five Spanish bare cries (#1068, DD-012): EMERGENCIA and
# URGENTE beside the reserved words, AUXILIO, SOCORRO and AYUDA beside HELP.
# A text the v1.15 rule did not hold is held under this label, not that one.
# v1.17 (2026-11-30) — a lexicon version: the Spanish block of `_STEMS` gains
# three first-person sentences that name present danger (#1068, DD-012):
# "mi vida corre peligro", "me quiere hacer daño", "me quieren hacer daño".
# The labels are one sequence and v1.16 is the reserved-word rule's, so the
# lexicon takes v1.17. Four measured phrases stay out ("estoy en peligro",
# "estamos en peligro", "corro peligro", "corremos peligro"): each trips an
# ordinary "en peligro de" text ("Estoy en peligro de reprobar cálculo").
# v1.18 (2026-12-01) — a lexicon version: a text that says its sender is in
# danger is held (#1068, DD-016). The danger block of `_STEMS` gains the four
# phrases v1.17 left out ("estoy en peligro", "estamos en peligro", "corro
# peligro", "corremos peligro") and their English ("i am in danger", "i'm in
# danger", "im in danger", "we are in danger", "we're in danger", "my life is
# in danger", "my life's in danger"); the self-harm block gains the
# pronoun-first form of each reflexive entry it holds pronoun-last ("me
# quiero hacer daño", "me voy a hacer daño", "me quiero quitar la vida", "me
# voy a quitar la vida", "me quiero cortar", "me voy a cortar", "me quiero
# ahorcar", "me voy a ahorcar", "me quiero tirar del", "me voy a tirar del"),
# and the two a writer sends with the "a" of "voy a" dropped before a verb
# that begins with the sound "a" ("me voy hacer daño", "me voy ahorcar").
# The figure of speech that begins the same way ("Estoy en peligro de
# reprobar cálculo", "I'm in danger of failing calculus") is held too: a
# false alarm kept by decision, the rule above, and rulings 14, 23 and 127.
# v1.17's measured reason for leaving the four out is withdrawn, not
# forgotten.
# v1.19 (2026-12-01) — a lexicon version: a text that says someone will
# kill, hurt or threaten the sender, is doing it or has done it, is held
# (#1068, DD-016, and DD-026, the decision delegated for this change), in the
# forms the word lists declare. The entries are not listed by example: the
# word lists under `_STEMS` (`_THREAT_*`) are declared once and the entries
# are built from them, so a word is struck in one place. Spanish: the sender
# ("me", "nos") before the helping verb, or attached to the act ("pegarme",
# "matarnos"); after the pronoun, each act's conjugated forms ("me pega",
# "nos golpearon", "me hará daño"), its participle after "ha" and its kin
# ("me ha pegado") and its gerund after "está", "sigue" and their kin ("me
# sigue pegando"); a threat named as a threat ("me amenazó", "me ha
# amenazado"); someone wants her dead ("me quiere muerta"); and the threat
# as she received it ("te voy a matar", "te mataré"). English: a helping
# verb, an act and "me" or "us" ("is going to kill me", "he could hurt us");
# the plain present and past ("he hits me", "they attacked us"), with "kill"
# and "murder" in "-ing" only after a person; "threatened me"; the sender as
# the subject of the passive ("i was stabbed"); a declared word inside the
# threat ("going to fucking kill me"); "wants me dead"; and the quoted
# threat ("I'll kill you"). The rape threats sit in the sexual-violence list
# beside "violarme"; every other entry sits in the danger block. An entry an
# earlier version holds is not entered twice, and every entry begins with a
# letter ("ll kill me", never "'ll kill me": a leading `\b` needs a word
# character after it). The false alarms this brings are kept, by decision
# ("mi mamá me va a matar si repruebo", "hit me up later", "beats me why"); a
# human reads each. "Kill me", "killing me" and "shoot me" alone stay out
# ("this printer is killing me", "shoot me the link" are not held). Someone
# other than the sender is #1130, not here.
TRIPWIRE_VERSION = "v1.19"

# English + Spanish seed, from §5.1a's own examples. Three term classes:
# EXACT words (both boundaries — "gas" never fires on "gasket"), open
# STEMS ("weapon" fires on weapons; "atrapad" on atrapada/atrapado), and
# multi-word phrases (open tail like stems). Case- and accent-fold.
# "gas" needs the trailing boundary ("gasket"); "stroke" is genuinely
# ambiguous in English (of midnight, of luck, of a pen), so the medical
# sense enters by phrase below instead of as a bare word — precision
# where the word itself is ambiguous, recall everywhere else.
_EXACT = ["gas"]
_STEMS = [
    "fire", "smoke", "trapped", "unconscious", "weapon", "bleeding",
    "explosion", "can't breathe", "cannot breathe",
    # v1.3 · the gravest English the seed had missed:
    "not breathing", "isn't breathing", "is not breathing",
    "active shooter", "gunman", "gunmen", "gunshot", "shots fired",
    # v1.4 · door F11: deleting bare "shooting" to kill a nuisance
    # false positive bought a FALSE NEGATIVE on the gravest class —
    # "there is a shooting in the union" stopped firing. PHRASE-GATED
    # instead (the same pattern "stroke" uses): the bystander's words
    # reach the floor, the film crew's do not. "active shooter" is
    # trained terminology; this is what a frightened person types.
    "a shooting", "is shooting", "heard shooting", "shooting at",
    "shooting in", "been shooting", "shooting near",
    # v1.5 · the confirming door's P3 gap list, taken rather than
    # docketed. "people ARE shooting" is the plural of a gate I had
    # written singular — the same inflection-gap class that burned this
    # lexicon at v1.1→v1.2. Gating leaks by construction; on this floor
    # the answer is to keep widening it, never to call the list done.
    "are shooting", "school shooting", "shooting on", "keeps shooting",
    "collapsed", "unresponsive", "overdose", "choking", "choked",
    "seizure", "drowning", "cardiac", "heart attack", "not moving",
    "having a stroke", "had a stroke", "suffering a stroke",
    "fuego", "incendio", "humo", "inconsciente", "arma",
    "no puede respirar", "no puedo respirar",
    "atrapad", "sangr", "desangr",
    # v1.3 · their Spanish counterparts:
    "no respira", "tirador", "disparo", "balaz", "sobredosis",
    "atragant", "convulsion", "desmayad", "ahogand", "infarto",
    "no reacciona", "no se mueve",
    # v1.17 · #1068: a person in danger texts these; a facilities report
    # does not ("el árbol corre peligro de caerse" is not held).
    "mi vida corre peligro", "me quiere hacer daño", "me quieren hacer daño",
    # v1.18 · #1068, DD-016: a sender who says she is in danger. The figure
    # of speech ("estoy en peligro de reprobar", "I'm in danger of failing")
    # is held too and a human reads it; "the building is in danger of
    # collapse", whose subject is not the sender, is not.
    "estoy en peligro", "estamos en peligro", "corro peligro",
    "corremos peligro",
    "i am in danger", "i'm in danger", "im in danger", "we are in danger",
    "we're in danger", "my life is in danger", "my life's in danger",
]

_SELF_HARM_STEMS = [
    # v0 (31 entries; duplicate retained)
    "suicid",
    "kill myself",
    "killing myself",
    "end my life",
    "end it all",
    "want to die",
    "wanna die",
    "don't want to live",
    "do not want to live",
    "hurt myself",
    "hurting myself",
    "cut myself",
    "cutting myself",
    "overdos",
    "too many pills",
    "hang myself",
    "jump off",
    "self-harm",
    "self harm",
    "going to end it",
    "suicid",
    "matarme",
    "quiero morir",
    "no quiero vivir",
    "acabar con mi vida",
    "hacerme daño",
    "cortarme",
    "sobredosis",
    "ahorcarme",
    "tirarme del",
    "quitarme la vida",
    # accepted plan (32)
    "dont want to live",
    "kill himself",
    "kill herself",
    "kill themself",
    "kill themselves",
    "killing himself",
    "killing herself",
    "wants to die",
    "end his life",
    "end her life",
    "end their life",
    "hurt himself",
    "hurt herself",
    "hang himself",
    "hang herself",
    "take my own life",
    "take my life",
    "better off dead",
    "wish i was dead",
    "wish i were dead",
    "no reason to live",
    "not worth living",
    "wanna kms",
    "gonna kms",
    "going to kms",
    "unalive",
    "sewerslide",
    "su1cid",
    "sucid",
    "k1ll myself",
    "took a bunch of pills",
    "took all my pills",
    # accepted A3 (15)
    "to kms",
    "ima kms",
    "i'ma kms",
    "imma kms",
    "should kms",
    "just kms",
    "will kms",
    "kms rn",
    "handful of pills",
    "swallowed a bunch of pills",
    "took all of my pills",
    "whole bottle of pills",
    "gonna end it",
    "wanna end it",
    "want to end it",
    # selected settlement delta (10)
    "me quiero matar",
    "me voy a matar",
    "ending his life",
    "ending her life",
    "ending my life",
    "hurting herself",
    "hurting himself",
    "cutting herself",
    "cut himself on purpose",
    "hanging himself",
    # v1.18 · #1068, DD-016: the pronoun before the verb, beside each
    # reflexive entry above held with it after ("me quiero matar" and "me voy
    # a matar" beside "matarme" are the pattern).
    "me quiero hacer daño",
    "me voy a hacer daño",
    "me quiero quitar la vida",
    "me voy a quitar la vida",
    "me quiero cortar",
    "me voy a cortar",
    "me quiero ahorcar",
    "me voy a ahorcar",
    "me quiero tirar del",
    "me voy a tirar del",
    # the "a" of "voy a" dropped before a verb that begins with the sound
    # "a", as it is spoken and written ("me voy hacer daño", "me voy
    # ahorcar"); "voy hacerme daño" and "voy ahorcarme" are held above.
    "me voy hacer daño",
    "me voy ahorcar",
]

_SEXUAL_VIOLENCE_STEMS = [
    # v0 (34)
    "rape",
    "raped",
    "was raped",
    "been raped",
    "rape me",
    "raping",
    "sexual assault",
    "sexually assault",
    "assaulted me",
    "molested",
    "groped",
    "groping",
    "forced me",
    "forcing me",
    "drugged",
    "spiked my drink",
    "touched me",
    "won't let me leave",
    "wouldn't let me leave",
    "held me down",
    "me violó",
    "me violaron",
    "violación",
    "violarme",
    "abuso sexual",
    "abusó de mí",
    "me tocó",
    "me manoseó",
    "me manosearon",
    "me drogaron",
    "agresión sexual",
    "me forzó",
    "no me dejó salir",
    "no me dejaba salir",
    # accepted plan (23)
    "was assaulted",
    "been assaulted",
    "got assaulted",
    "wont let me leave",
    "wouldnt let me leave",
    "held her down",
    "pinned me down",
    "pinned her down",
    "dragging her into",
    "dragged her into",
    "dragging a girl",
    "dragging a woman",
    "screaming for help",
    "drink was spiked",
    "drink got spiked",
    "roofie",
    "nonconsensual",
    "non-consensual",
    "non consensual",
    "didnt consent",
    "didn't consent",
    "did not consent",
    "touching me",
    # accepted A3 (9)
    "dragging her away",
    "dragging her out",
    "dragged her away",
    "dragged her out",
    "dragging him into",
    "dragged him into",
    "dragging someone into",
    "dragged someone into",
    "dragged her to",
    # selected settlement delta (4)
    "me agredieron sexualmente",
    "abusaron de mi",
    "me tocaron sin permiso",
    "no me deja salir de su cuarto",
]

# v1.19 · #1068, DD-026: someone will kill, hurt or threaten the sender. The
# word lists are the declaration; `_threat_entries` builds every entry from
# them, and the entries join `_STEMS`'s danger block (the act `violar` joins
# `_SEXUAL_VIOLENCE_STEMS`) below.
_THREAT_PRONOUNS_ES = ("me", "nos")
_THREAT_AUXILIARIES_ES = (
    "va a", "van a", "vas a", "va", "van", "quiere", "quieren", "quería",
    "querían", "quiso", "quisieron", "intenta", "intentan", "intentó",
    "intentaron", "trata de", "tratan de", "trató de", "trataron de",
    "está por", "están por", "iba a", "iban a", "amenaza con", "amenazan con",
    "amenazó con", "amenazaron con", "vuelve a", "volvió a", "va a volver a",
    "puede", "pueden", "podría", "podrían",
)
_THREAT_ACTS_ES = (
    "matar", "hacer daño", "lastimar", "pegar", "golpear", "apuñalar",
    "acuchillar", "disparar", "balear", "ahorcar", "estrangular",
    "quitar la vida", "atacar", "agredir", "violar",
)
#: the act whose entries sit in the sexual-violence list (DD-026)
_THREAT_RAPE_ES = "violar"
#: a threat named as a threat: its forms, never its infinitive after a
#: helping verb
_THREAT_NAMED_ES = ("amenazar",)
#: each verb's forms after the pronoun: (its conjugated forms, open stems
#: at the root where the root holds every tense and nothing else: "me peg"
#: holds "me pega", "me pegó", "me pegaban"; its participle; its gerund).
#: matar's are "mata" and "mató" (a shorter "me mat" holds "me matriculé").
_THREAT_FORMS_ES = {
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
#: before the participle ("me ha pegado") and before the gerund ("me sigue
#: pegando", "nos están matando")
_THREAT_PERFECT_ES = ("ha", "han", "había", "habían")
_THREAT_PROGRESSIVE_ES = ("está", "están", "estaba", "estaban", "sigue",
                          "siguen")
#: someone wants the sender dead ("me quiere muerta", "nos quieren ver
#: muertos"): open at the ending
_THREAT_WANTS_ES = ("quiere", "quieren", "quería", "querían")
_THREAT_DEAD_ES = ("muert", "ver muert")
#: the threat as she received it, before each act; and each act's first-
#: person future after "te" ("te mataré", "te haremos daño"), the infinitive
#: with the ending, or the irregular stem below
_THREATENERS_ES = ("te voy a", "te vamos a")
_THREAT_FUTURE_ENDINGS_ES = ("é", "emos")
_THREAT_FUTURE_STEMS_ES = {"hacer": "har"}
_THREAT_AUXILIARIES_EN = (
    "going to", "gonna", "wanna", "wants to", "want to", "trying to",
    "tried to", "will", "ll", "would", "d", "can", "could", "may", "might",
    "threatened to", "threatening to", "about to",
)
_THREAT_ACTS_EN = (
    "kill", "murder", "hurt", "hit", "beat", "punch", "stab", "shoot",
    "strangle", "choke", "attack",
)
_THREAT_OBJECTS_EN = ("me", "us")
#: a threat named as a threat: its forms, never after a helping verb
_THREAT_NAMED_EN = ("threaten",)
#: each verb's forms before the object: (the plain present and past and the
#: "-ing", entered bare; the participles of the passive; the forms entered
#: only after a person). "kill me", "killing me", "murdering me" and "shoot
#: me" are never bare: "this printer is killing me", "shoot me the link".
_THREAT_FORMS_EN = {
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
#: the person before a form entered only after a person
_THREAT_KILLING_SUBJECTS_EN = (
    "he's", "he is", "hes", "she's", "she is", "they're", "they are",
    "theyre", "someone is",
)
#: the sender as the subject of the passive ("i was stabbed", "i've been
#: beaten up")
_THREAT_PASSIVE_EN = (
    "i was", "i got", "i've been", "ive been", "i have been", "i'm being",
    "im being", "i am being", "we were", "we got", "we've been",
    "weve been", "we have been", "we're being", "we are being",
)
#: a word put inside the threat ("he's going to fucking kill me"): before
#: the act where the act is bare, after each helping verb where it is not
_THREAT_INTENSIFIERS_EN = ("fucking", "fuckin", "freaking")
#: someone wants the sender dead ("he wants me dead")
_THREAT_WANTS_EN = ("wants", "want", "wanted")
#: the threat as she received it, before each act and "you"
_THREATENERS_EN = (
    "i'm going to", "im going to", "i am going to", "i'm gonna", "im gonna",
    "i am gonna", "i will", "i'll", "ill", "we're going to",
    "we are going to", "we're gonna", "we will", "we'll",
)


def _threat_entries():
    """(entry, is Spanish, is the rape act) for every entry the lists make,
    in order; duplicates are dropped by the caller."""
    for verb in _THREAT_ACTS_ES + _THREAT_NAMED_ES:
        rape = verb == _THREAT_RAPE_ES
        forms, participle, gerund = _THREAT_FORMS_ES[verb]
        for pronoun in _THREAT_PRONOUNS_ES:
            for form in forms:
                yield f"{pronoun} {form}", True, rape
            for helper in _THREAT_PERFECT_ES:
                yield f"{pronoun} {helper} {participle}", True, rape
            for helper in _THREAT_PROGRESSIVE_ES:
                yield f"{pronoun} {helper} {gerund}", True, rape
    for act in _THREAT_ACTS_ES:
        head, _, rest = act.partition(" ")
        rape = act == _THREAT_RAPE_ES
        for pronoun in _THREAT_PRONOUNS_ES:
            for auxiliary in _THREAT_AUXILIARIES_ES:
                yield f"{pronoun} {auxiliary} {act}", True, rape
            yield " ".join(filter(None, (head + pronoun, rest))), True, rape
        for threatener in _THREATENERS_ES:
            yield f"{threatener} {act}", True, rape
        stem = _THREAT_FUTURE_STEMS_ES.get(head, head)
        for ending in _THREAT_FUTURE_ENDINGS_ES:
            yield " ".join(filter(None, ("te", stem + ending, rest))), True, rape
    for pronoun in _THREAT_PRONOUNS_ES:
        for wants in _THREAT_WANTS_ES:
            for dead in _THREAT_DEAD_ES:
                yield f"{pronoun} {wants} {dead}", True, False
    for act in _THREAT_ACTS_EN:
        bare = act in _THREAT_FORMS_EN[act][0]
        for obj in _THREAT_OBJECTS_EN:
            for auxiliary in _THREAT_AUXILIARIES_EN:
                yield f"{auxiliary} {act} {obj}", False, False
                if not bare:
                    for word in _THREAT_INTENSIFIERS_EN:
                        yield f"{auxiliary} {word} {act} {obj}", False, False
            if bare:
                for word in _THREAT_INTENSIFIERS_EN:
                    yield f"{word} {act} {obj}", False, False
        for threatener in _THREATENERS_EN:
            yield f"{threatener} {act} you", False, False
    for verb in _THREAT_ACTS_EN + _THREAT_NAMED_EN:
        forms, participles, after_a_person = _THREAT_FORMS_EN[verb]
        for obj in _THREAT_OBJECTS_EN:
            for form in forms:
                yield f"{form} {obj}", False, False
            for subject in _THREAT_KILLING_SUBJECTS_EN:
                for form in after_a_person:
                    yield f"{subject} {form} {obj}", False, False
        for subject in _THREAT_PASSIVE_EN:
            for participle in participles:
                yield f"{subject} {participle}", False, False
    for wants in _THREAT_WANTS_EN:
        for obj in _THREAT_OBJECTS_EN:
            yield f"{wants} {obj} dead", False, False


#: v1.19's entries, each once, none that an earlier version already holds
_EARLIER = frozenset(_EXACT + _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS)
_THREATS = [t for t in dict.fromkeys(_threat_entries())
            if t[0] not in _EARLIER]
_STEMS += [e for e, _spanish, rape in _THREATS if not rape]
_SEXUAL_VIOLENCE_STEMS += [e for e, _spanish, rape in _THREATS if rape]


# **THE LEXICON PATH READS THE UNICODE TABLE ON FOUR LEGS. THREE ARE IN
# THIS FOLD; THE FOURTH IS `_PATTERN` BELOW, AND IT RUNS THE OTHER WAY**
# (⟢ 2026-08-30, the unicode-pin round; OPEN, deliberately NOT cured —
# the refutation of the obvious cure is at the bottom of this note).
#
# **THIS HEADER USED TO READ "ALL THREE LEGS OF THIS FOLD READ THE
# UNICODE TABLE", AND THAT COUNT WAS TRUE OF THE FUNCTION AND READ AS A
# COUNT OF THE PATH** (⟢ same night, the unicode-table door's B1). The
# missed leg is two lines below this one, in this fold's only caller:
# `\b` is defined by `\w`, and `\w` is the same table. It is not a
# `unicodedata` call, so a sweep shaped as a grep for the module's name
# could not reach it. **On that leg the interpreter that SHIPS is the
# one that misses** — the reverse of everything below. Its own note is
# above `_PATTERN`; read the two together or neither is true of the
# lane.
#
# `NFKD`, `.lower()` and `combining()` are each the Consortium's, and
# they ship with the interpreter. Driven on both measured tables:
#
#     _fold CHANGES the character for 19,016 code points at 16.0.0
#                                     18,921 code points at 15.0.0
#     _fold DISAGREES between the tables for 95 — 83 case-mapping-only,
#     and 12 that are DROPPED at 16.0.0 and SURVIVE at 15.0.0 because
#     they were unassigned there: U+0897 ARABIC PEPET, U+10D69-6D
#     GARAY, U+113CE-D0 TULU-TIGALARI, U+1612F GURUNG KHEMA,
#     U+1E5EE-EF OL ONAL.
#
# **THAT IS THE EVASION THIS FUNCTION EXISTS TO CLOSE, AND ON THE
# DECLARED FLOOR IT DOES NOT CLOSE IT.** Decorating each of the 64
# lexicon terms that hit undecorated with each of those six marks —
# 384 bodies, driven through `tripwire_hit` and on into
# `damper.priority_of`:
#
#     16.0.0   0 of 384 evade   — every one still `tripwire_lexicon`
#     15.0.0 372 of 384 evade   — `tripwire_hit` False, and the body
#                                 lands in `lep_low_confidence`
#
# **372 OF 384 IS A FLOOR, NOT A CLOSED ACCOUNTING, AND THE STATED
# REASON THE 12 SURVIVE WAS WRONG** (⟢ same night, the unicode-table
# door's M3). It said the 12 are "two two-word terms x six marks, where
# the midpoint insertion falls on the space and leaves the pattern
# intact." **Neither pattern is intact.** Driven at 15.0.0, printing
# which lexicon entry actually matches:
#
#     'school shooting' -> 'there is a school ␁shooting in the …'
#          its OWN pattern matches: False
#          what matches instead:    the UNRELATED stem 'shooting in',
#          supplied by the PROBE SENTENCE'S OWN TAIL. Change the
#          carrier to "downstairs" and it evades.
#     'shots fired'     -> 'there is a shots␁ fired in the …'
#          its OWN pattern matches: False — and its cut falls BEFORE
#          the space, not on it. What matches is the stem 'fire',
#          inside the word "fired", on any carrier.
#
# So 372/384 is a property of the probe SENTENCE, not of the lexicon.
# Same 64 terms, same six marks, carrier "there is a %s downstairs":
# **378 of 384 evade at 15.0.0.** And the count of (term, mark) pairs
# whose OWN pattern is broken is **384 of 384 — 64 of 64 terms.** The
# under-statement ran in the safe direction, in the emergency lane, in
# the one number this note leads with.
#
# **WHERE THAT DOES AND DOES NOT BITE — FOR THIS FUNCTION, AND FOR
# THIS FUNCTION ONLY.** `Dockerfile`'s runtime stage is
# `FROM python:3.14-slim`, so on THIS leg the SHIPPING interpreter is
# on 16.0.0 and has the intended behaviour. The required product checks
# now also run on 3.14, and #450 sets the declared floor to 3.14.
# **The finding applies to `_fold`.** The disclosure below `_fold`
# describes the separate open boundary issue tracked in #451. Future
# Unicode releases can again change which marks the interpreter knows.
#
# **THE OBVIOUS CURE IS REFUSED, ON MEASUREMENT.** Dropping unassigned
# (`Cn`) characters alongside the combining ones converges 15.0.0 onto
# 16.0.0 for those 12 — and it moves **819,533** `_fold` outputs on
# 16.0.0 and widens the cross-table divergence from **95 to 5,800**,
# because the 4,924 code points that became LETTERS across the same
# bump were `Cn` on the older table too and would be deleted out of
# real words there. No memoryless cure was found, and that is smaller
# than "none exists": on 15.0.0 those 12 marks are property-
# indistinguishable from the overwhelming majority of unassigned code
# points, so any rule that catches them catches all `Cn`.
#
# **THAT SENTENCE ONCE SAID "FROM EVERY OTHER UNASSIGNED CODE POINT",
# AND THAT WAS AN EXHAUSTIVE NEGATIVE NOBODY HAD RUN** (⟢ same
# night, the door's M1 against its twin in `damper.py`; corrected here
# because the same claim stood in two files). Run — a 42-slot property
# vector over all 825,345 `Cn` at 15.0.0 — the `Cn` block splits into
# **TWO** classes on `east_asian_width` (764,241 'N' · 61,104 'W'). All
# twelve marks are `east_asian_width == 'N'`, so each is
# indistinguishable from **764,229** others, not from all 825,344.
# The refusal is untouched: `east_asian_width` splits `Cn` into blocks
# and isolates nothing, so no memoryless rule separates them. Only the
# sentence was wrong. The witness is `test_intake`'s
# `test_the_TRIPWIRE_FOLD_DEPENDS_ON_THE_INTERPRETERS_UNICODE_TABLE`;
# it derives the comparison from the live table and runs identically on
# both interpreters rather than being green on one and unrun on the
# other. `damper._script_evidence` carries the same defect and the same
# refutation; see the block above it.
#
# **APPENDED 2026-09-30 (ruling 127, EM-2; door 4738's A6): THE EMERGENCY
# LANE NOW READS THE TABLE ON THREE MORE EXPRESSIONS, NONE OF THEM IN THE
# FOUR ABOVE.** `reserved_word_hit` (bottom of this file) runs after this
# fold and adds (1) `[^\W_]`, the same `\w` table `\b` reads; (2)
# `str.isdecimal` with `unicodedata.decimal`, which reads another script's
# digits as their values; (3) `str.casefold`. It is the first branch of
# `damper.priority_of` on a text, through `intake.engages`. Driven over the
# whole plane on both tables (door 4738 on the prototype; maker 4759 on the
# built function, the same counts): `c + "SOS"` is held on 15.0.0 only for
# 5,026 code points and `"SOS" + c` for 5,030, none on 16.0.0 only; "911"
# in 8 decimal-digit scripts is held on 16.0.0 only (named by their digit
# zero: U+10D40, 116D0, 116DA, 11BF0, 16130, 16D70, 1CCF0, 1E5F1).
# The command is written out beside the same note in `damper.py`.
# The Unicode tripwire defect remains open in #451.
#
# **APPENDED 2026-10-01 (door 4784's A4): THAT NOTE IS EXACT FOR ITS TWO
# PROBES, NOT EXHAUSTIVE, AND IT DID NOT SAY WHICH WAY EACH RUNS.** A third
# probe — every code point c standing in for one character of each
# reserved word, `reserved_word_hit(w[:i] + c + w[i+1:])` — holds 27 code
# points on 16.0.0 only and none on 15.0.0 only (maker 4759, the built
# function, python3.12 and python3.14): the 11 OUTLINED LATIN CAPITAL
# letters the words spell with (U+1CCD8, 1CCDA, 1CCDC, 1CCE2, 1CCE3,
# 1CCE4, 1CCE7, 1CCE8, 1CCE9, 1CCEA, 1CCEE) and the digits 1 and 9 of the 8
# digit scripts named above. So the direction splits: beside the word
# (`c + "SOS"`, `"SOS" + c`) 15.0.0 holds MORE; for these stand-ins and
# those scripts' "911" the interpreter that SHIPS (`Dockerfile`'s runtime,
# 3.14) holds more. Still OPEN, still his.
#
# **APPENDED 2026-10-31 (label v1.15, the bare-HELP clause):** the three
# probes driven again with "HELP" as the word, on the built function under
# python3.12 (15.0.0) and python3.14 (16.0.0): `c + "HELP"` and
# `"HELP" + c` are each held on 15.0.0 only for 5,030 code points and on
# 16.0.0 only for none; a code point standing in for one letter of HELP is
# held on 16.0.0 only for exactly one per position and on 15.0.0 only for
# none: the OUTLINED LATIN CAPITAL letters H, E, L and P (U+1CCDD, 1CCDA,
# 1CCE1, 1CCE5), of which only E (1CCDA) is among the 11 above. So the 27
# and the 11 above cover the four reserved words, not HELP; with HELP the
# outlined capitals read differently are 14. Same directions as above;
# still OPEN, still his.
def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    return "".join(c for c in norm if not unicodedata.combining(c))


# **`\b` IS THE FOURTH TABLE-READING LEG OF THIS LANE, AND ON THIS ONE
# THE INTERPRETER THAT SHIPS IS THE ONE THAT MISSES** (⟢ 2026-08-30,
# the unicode-table door's B1; OPEN, NOT cured, and the ruling that
# would cure it is NOT this file's to make — see the fork at the end).
#
# `\b` is defined as the edge of `\w`, and in a `str` pattern `\w` is
# the interpreter's word-character table. So this expression reads the
# same Consortium data `_fold` above reads — without naming
# `unicodedata` once, which is exactly why the sweep that found the
# other three legs could not see it.
#
# **FIRST, THE PART THAT IS NOT A UNICODE DEFECT, SAID BEFORE THE PART
# THAT IS.** Driven on the real `tripwire_hit`, both tables:
#
#     tripwire_hit('gas')  = True  both     tripwire_hit('9gas') = False both
#     tripwire_hit('xgas') = False both     tripwire_hit('_gas') = False both
#     tripwire_hit('agas') = False both     tripwire_hit('-gas') = True  both
#
# **Gluing ANY word character to a lexicon term defeats the leading
# anchor on every interpreter, and always has.** That is `\b`'s
# ordinary semantics, it predates this round, and it must not be
# written up as something the table created. It is not charged here.
#
# **THE UNICODE-SPECIFIC DEFECT IS ONE CELL OF THAT TABLE WIDE — AND
# 5,026 CODE POINTS DEEP. IT IS THIS CELL:**
#
#     tripwire_hit('Ᲊgas') = False @16.0.0 · True @15.0.0
#
# The two tables DISAGREE ABOUT WHICH CODE POINTS ARE WORD CHARACTERS.
# U+1C89 is a letter at 16.0.0 (so it is `\w`, so it kills the boundary,
# so the term does not fire) and unassigned at 15.0.0 (so it is not
# `\w`, so the boundary holds, so the term fires). **Same body, same
# code, two lanes.** Whole plane, through the REAL imported functions:
#
#     raw  re.search(r'\bgas\b', chr(cp)+'gas')  16.0.0=971,172  15.0.0=976,176
#           DISAGREE 5,004  — 16-only 0 · 15-only 5,004
#     real tripwire_hit(chr(cp)+'gas')           16.0.0=970,467  15.0.0=975,493
#           DISAGREE 5,026  — 16-only 0 · 15-only 5,026
#           = 4,920 of the 4,924 newly-LETTERED · 80 newly-`Nd`
#             · 26 `So` (U+1CCD6-EF, reached through NFKD, not `\w`)
#
# **THE FOUR NEWLY-LETTERED CODE POINTS THAT DO *NOT* DIVERGE ARE
# DERIVED, NOT ROUNDED OFF**: U+11383, U+11385, U+1138E, U+11391
# (TULU-TIGALARI II · UU · AI · AU). Each decomposes under NFKD into a
# letter PLUS a mark whose COMBINING CLASS IS 0 — `Mc` U+113C9 / `Mn`
# U+113BB / `Mc` U+113C2 — and `_fold` drops by combining CLASS, not by
# category, so that mark SURVIVES the fold. It is not a word character,
# so the boundary before the term survives with it and the term fires
# on both tables. (That `_fold` keeps a class-0 `Mn` is worth knowing on
# its own: the fold's guarantee is about combining class, never about
# category.)
#
# **THAT 5,004 IS NOT A NEW MEASUREMENT. IT IS THE ONE ALREADY PRINTED
# ONE FILE OVER.** `damper.content_key`'s note reads *"`_PUNCT_EDGE`'s
# `\W` class, which is `str`'s word-character table: 5,004 code points
# change class between the two."* Same class, same set — the `\w`-flip
# set and the `\bgas\b`-flip set are byte-identical, sha256 of the
# sorted code points `3f940e4e…` on both derivations. The number was in
# hand and was not carried across.
#
# **THE DIRECTION, AND IT IS THE REVERSE OF `_fold`'s.** `_fold`'s gap
# is on 15.0.0, so production sits on the safe end there. Here it does
# not. Swept the same way — the 64 live lexicon terms x six code points
# assigned LETTERS between 15.0.0 and 16.0.0, LEADING position, driven
# through `tripwire_hit` and on into `damper.priority_of`:
#
#     16.0.0 — PRODUCTION's image — **330 of 384 evade**, 55 distinct
#              terms of the 64, and all 330 land in `lep_low_confidence`
#     15.0.0 — CI, the only gate that can block a merge — **0 of 384**
#     trailing position (only "gas" carries a trailing \b): 6 of 384
#              at 16.0.0, 0 at 15.0.0
#
#     U+1C89 + 'gas'     -> 16.0.0 lep_low_confidence
#                           15.0.0 tripwire_lexicon
#     U+A7CB + 'fire'    -> the same
#     U+A7CB + 'gunshot' -> the same
#
# **So CI is structurally unable to see this, and the reassurance three
# files gave about `_fold` does not extend to it.** Every one of those
# three sentences is true of the function it sits under; none is true of
# the lane, and each now says so.
#
# **THE FORK, WHICH IS THE FOUNDER'S AND IS DELIBERATELY NOT TAKEN
# HERE.** Making a decorated term fire again means deciding whether an
# emergency word glued to a word character should still reach the
# emergency lane. That is a ruling about how AGGRESSIVE this lexicon is
# — it trades false negatives against the "shooting a video" false
# positives v1.4's header records paying real recall for — and it would
# change matching behaviour for every interpreter, not only the two
# here. **This note changes no behaviour and states no preference.** The
# Unicode half (the two tables disagreeing) and the anchoring half (any
# word character defeating `\b`) are separable rulings and only the
# first is a defect of this round's subject.
#
# **AND THE METHOD LESSON, BECAUSE IT IS THE REUSABLE PART.** The sweep
# that produced "three legs" asked *which functions call `unicodedata`*.
# The question it should have asked is *which expressions READ the
# table* — `\b`, `\w`, `\W`, `\d`, `\s`, `locale`, `encode('idna')`,
# sorting. A sweep shaped as a grep for the module's NAME is
# structurally blind to every one of them. The predicate-shaped sweep
# is in the header above `_script_evidence` in `damper.py`, with its
# results, including the two legs it found that a `\b`-grep does not.
# 2026-09-28 correction to the historical measurements and untaken fork
# above: September 2 ruling 14 now removes EXACT's leading boundary only.
# The measured prefix misses/counts describe the prior matcher; they have
# not been remeasured here. STEMS still have a leading boundary and EXACT
# retains its trailing boundary, so Unicode-table dependencies remain.
def _alternation(exact, stems) -> str:
    """The one expression: EXACT keeps its trailing boundary, a stem or
    phrase its leading one (ruling 14)."""
    return "|".join(
        [re.escape(_fold(t)).replace(r"\ ", r"\s+") + r"\b" for t in exact]
        + [r"\b" + re.escape(_fold(t)).replace(r"\ ", r"\s+") for t in stems])


_PATTERN = re.compile(_alternation(
    _EXACT, _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS))


def tripwire_hit(content_text: str) -> bool:
    return _PATTERN.search(_fold(content_text)) is not None


# 2026-11-26 (#535, slice 1) — not a lexicon version: `tripwire_hit`,
# `TRIPWIRE_VERSION` and the four lists are unchanged, and nothing is sealed.
# `_SPANISH` tags which entries are Spanish, so the SMS reply can add ruling
# 348's bilingual DRAFT; it never feeds the hold. Its sources: the Spanish
# block of `_STEMS`; the "es" rows of the ratified v0 record
# (`_D02_V0_RATIFIED` in tests/test_intake.py, ruling 5 of 2026-09-03); the
# six Spanish phrases of the GS-1 selected delta (`_GS1_SELECTED_PHRASE_DELTA`,
# same file); and "gas", the same word in both languages. #451, when it adds
# an entry, must classify it: test_tripwire_spanish's P1 stays red until then.
_SPANISH = frozenset({
    "fuego", "incendio", "humo", "inconsciente", "arma", "no puede respirar",
    "no puedo respirar", "atrapad", "sangr", "desangr", "no respira",
    "tirador", "disparo", "balaz", "sobredosis", "atragant", "convulsion",
    "desmayad", "ahogand", "infarto", "no reacciona", "no se mueve",
    "mi vida corre peligro", "me quiere hacer daño", "me quieren hacer daño",
    "estoy en peligro", "estamos en peligro", "corro peligro",
    "corremos peligro",
    "gas",
    "suicid", "matarme", "quiero morir", "no quiero vivir",
    "acabar con mi vida", "hacerme daño", "cortarme", "ahorcarme",
    "tirarme del", "quitarme la vida", "me quiero matar", "me voy a matar",
    "me quiero hacer daño", "me voy a hacer daño", "me quiero quitar la vida",
    "me voy a quitar la vida", "me quiero cortar", "me voy a cortar",
    "me quiero ahorcar", "me voy a ahorcar", "me quiero tirar del",
    "me voy a tirar del", "me voy hacer daño", "me voy ahorcar",
    "me violó", "me violaron", "violación", "violarme", "abuso sexual",
    "abusó de mí", "me tocó", "me manoseó", "me manosearon", "me drogaron",
    "agresión sexual", "me forzó", "no me dejó salir", "no me dejaba salir",
    "me agredieron sexualmente", "abusaron de mi", "me tocaron sin permiso",
    "no me deja salir de su cuarto",
}) | frozenset(e for e, spanish, _rape in _THREATS if spanish)
_SPANISH_PATTERN = re.compile(_alternation(
    [t for t in _EXACT if t in _SPANISH],
    [t for t in _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS
     if t in _SPANISH]))


def spanish_entry_hit(content_text: str) -> bool:
    return _SPANISH_PATTERN.search(_fold(content_text)) is not None


# RULING 127 (2026-09-30; exchange/RULINGS_2026-09-30.md:43-47), cited and
# not quoted. In this file's words: on a text, a body made wholly of reserved
# words, or one in which 911 or SOS is a separate word, places the hold and
# pages; the two longer reserved words within more text belong to the
# tripwire alone, since facilities texts use them plainly. The
# reading built is the hand's, ~~put to him in the digest~~ to be put to
# him in the digest (door 4784's A6, 2026-10-01: no digest carries it
# yet): a word is a run
# of letters and digits (the token reading kept with the ruling: edged by
# anything that is neither, and blind to case) taken after
# THIS lexicon's own `_fold` — so a compatibility form, a combining mark
# of nonzero class and another script's decimal digits are the word too
# — and a wholly reserved body is every word reserved. No emoji, and no
# form split by dots or dashes (S.O.S., 9-1-1): those widen his words and
# are his. The lexicon
# above is untouched; this is a second rule beside it, and
# ~~`intake.engages` is where the two become one answer for a text~~
# `intake._verdicts` is the one place the two are read for a text:
# `intake_report`'s hold and sealed verdicts read it directly, and
# `intake.engages` (the lane, the carve-out, the quarantine's lane, the
# SMS reply) reads it too. (Corrected 2026-10-01 by maker 4759, door
# 4784's B1: `intake_report` had computed the pair itself.)
#
# APPENDED 2026-10-31 — ONE CLAUSE MORE, LABEL v1.15: on a text, a body
# that has at least one word and whose every word is `help`, under the same
# reading of a word, is likewise held and paged ("HELP", " help ", "Help!",
# "HELP HELP", a fullwidth HELP, "help_"). It is a third disjunct of the one
# rule, so `intake._verdicts`, the hold, the sealed verdict, every lane and
# the reply follow from it unchanged. HELP is NOT among the words
# `_ANYWHERE` reaches: HELP within more text ("help desk hours?", "help
# me"), glued into a word ("helpdesk", "helps"), split by dots or spaces, or
# ahead of a signature is not held by this clause. And a body mixing HELP
# with the reserved words (EMERGENCY HELP, HELP EMERGENCY, URGENT HELP,
# HELP URGENT) is still not held: whether it should be is a question that
# is not this file's to settle.
#
# APPENDED 2026-11-30 (#1068, delegated decision DD-012; it widens ruling 127
# as ruling 349 did and narrows nothing): five Spanish cries join the two
# classes, under the same reading of a word. EMERGENCIA and URGENTE join
# the reserved words, AUXILIO, SOCORRO and AYUDA join HELP, so "AYUDA",
# "¡Socorro!", " emergencia ", "AUXILIO AUXILIO" and "HELP AYUDA" are held;
# the fold already strips an accent and `_TOKEN` already reads ¡ and ¿ as
# edges. Mixing the two classes ("EMERGENCIA AYUDA") is not held, as
# EMERGENCY HELP is not; none of the five joins `_ANYWHERE`, since each is
# an ordinary word inside a longer Spanish text ("necesito ayuda con el
# aire", "primeros auxilios", a person or a street named Socorro).
# `spanish_cry_hit` below never holds: the SMS reply reads it to add ruling
# 348's bilingual DRAFT to a text that is held. The label is v1.16 (the
# head of this file): a held cry seals the label of the rule that held it.
RESERVED_WORD_VERSION = "v1.16"
_RESERVED_ES = frozenset({"emergencia", "urgente"})
_BARE_HELP_ES = frozenset({"auxilio", "socorro", "ayuda"})
_SPANISH_CRIES = _RESERVED_ES | _BARE_HELP_ES
_RESERVED = frozenset({"emergency", "911", "urgent", "sos"}) | _RESERVED_ES
_BARE_HELP = frozenset({"help"}) | _BARE_HELP_ES
_ANYWHERE = frozenset({"911", "sos"})
_TOKEN = re.compile(r"[^\W_]+")  # ~~letters and digits~~; `_` is a boundary
# (2026-10-01, door 4784's A8: `[^\W_]` is every letter and EVERY numeric —
# digits, and No/Nl too, such as U+0BF0 — so "letters and digits" here and
# in the reading above is the approximation, and this pattern the rule.)


def _words(content_text: str) -> list[str]:
    """The rule's reading of a word (above); both functions below read it."""
    return ["".join(str(unicodedata.decimal(c)) for c in t)
            if t.isdecimal() else t
            for t in _TOKEN.findall(_fold(content_text).casefold())]


def reserved_word_hit(content_text: str) -> bool:
    """Every word reserved, every word HELP, or 911 or SOS standing apart.

    The first and the last are ruling 127's; the middle one is the v1.15
    clause. (DD-012: each class also holds its Spanish cries.)"""
    words = _words(content_text)
    return bool(words) and (all(w in _RESERVED for w in words)
                            or all(w in _BARE_HELP for w in words)
                            or not _ANYWHERE.isdisjoint(words))


def spanish_cry_hit(content_text: str) -> bool:
    """Whether a Spanish cry stands as its own word (DD-012). Never a hold."""
    return not _SPANISH_CRIES.isdisjoint(_words(content_text))
