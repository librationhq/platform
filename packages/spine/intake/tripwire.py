# The §5.1a versioned keyword tripwire — runs BEFORE U1 with NO model
# dependency (D-026 leg ii). Multilingual by law (BS-26): the 2:14 AM
# reporter is disproportionately LEP night-shift staff. Recall-biased:
# a false positive routes toward the emergency screen and understanding
# continues — the cheap direction. The lexicon is one input, not the whole
# floor (SEC-4): the surface's affirmative control is pass 2's leg, and the
# lexicon grows from missed-emergency eval cases as an adversarial corpus.
import re
import unicodedata

TRIPWIRE_VERSION = "v1"

# English + Spanish seed, from §5.1a's own examples. Word stems so that
# "trapped"/"atrapada"/"atrapado" match; matching is case- and accent-fold.
_TERMS = [
    "fire", "smoke", "gas leak", "trapped", "unconscious", "weapon",
    "bleeding", "explosion", "can't breathe", "cannot breathe",
    "fuego", "incendio", "humo", "fuga de gas", "atrapad", "inconsciente",
    "arma", "sangrando", "no puede respirar", "no puedo respirar",
]


def _fold(text: str) -> str:
    norm = unicodedata.normalize("NFKD", text.lower())
    return "".join(c for c in norm if not unicodedata.combining(c))


_PATTERN = re.compile(
    "|".join(r"\b" + re.escape(_fold(t)) for t in _TERMS))


def tripwire_hit(content_text: str) -> bool:
    return _PATTERN.search(_fold(content_text)) is not None
