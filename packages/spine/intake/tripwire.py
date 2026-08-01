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
TRIPWIRE_VERSION = "v1.5"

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
]


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    return "".join(c for c in norm if not unicodedata.combining(c))


_PATTERN = re.compile(
    "|".join([r"\b" + re.escape(_fold(t)) + r"\b" for t in _EXACT]
             + [r"\b" + re.escape(_fold(t)) for t in _STEMS]))


def tripwire_hit(content_text: str) -> bool:
    return _PATTERN.search(_fold(content_text)) is not None
