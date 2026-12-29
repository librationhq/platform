# The §5.1a versioned keyword tripwire — runs BEFORE U1 with NO model
# dependency (D-026 leg ii). Multilingual by law (BS-26): the 2:14 AM
# reporter is disproportionately LEP night-shift staff. Recall-biased:
# a false positive routes toward the emergency screen and understanding
# continues — the cheap direction. The lexicon is one input, not the whole
# floor (SEC-4): the surface's affirmative control is pass 2's leg, and the
# lexicon grows from missed-emergency eval cases as an adversarial corpus.
from __future__ import annotations

import re
from types import MappingProxyType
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
# v1.20 (2026-12-01) — a lexicon version: a text that says someone is doing,
# will do or has done violence to its sender is held by a RULE, not by a list
# of sentences (#1068, the fifth change). The rule (the foot of this file,
# its word lists declared once there) holds a text when an act of violence,
# in any inflection, has the sender as the one it is done to; `tripwire_hit`
# is this expression OR that rule, nothing else, and `spanish_entry_hit` a
# Spanish entry OR a Spanish clause of the rule. The danger block of
# `_STEMS` gains 29 entries that name no act: someone wants the sender dead
# ("me quiere muert", "me quieren ver muert", "wants me dead" and their kin,
# 22), "threatened my life", "death threat", "amenaza de muerte", "amenazas
# de muerte", "says i'm dead", "says im dead", "dice que estoy muert". v1.19
# is skipped: it labelled a generated set of 2,710 entries that did not land.
# Nothing main held is let go: the 248 entries are unchanged and still hold.
# v1.21 (2026-12-29) — a lexicon version (issue 1421), and a narrow one: the
# sender shot or stabbed NOW is held as the one shot before is ("I'm shot",
# "im stabbed", "estoy baleada" beside v1.20's "I was shot"). The rule gains
# one more way to hold a text and loses none, and the entries are unchanged,
# so nothing v1.20 held is let go. "Hurt", "hit", "we" and "be" are not read
# ("I'm hurt they cancelled", "we're shot down by the board", "will we be hit
# by the storm?"), and "cant breathe" without its apostrophe is still not an
# entry (a stuffy room, the link of a petition): many people write such
# sentences at once, none is a cry, and a real one would wait behind them.
TRIPWIRE_VERSION = "v1.21"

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
    # v1.20 · #1068: someone wants the sender dead, or her life is
    # threatened, in words that name no act (the rule below reads the acts).
    "me quiere muert", "me quieren muert", "me quería muert",
    "me querían muert", "me quiere ver muert", "me quieren ver muert",
    "me quería ver muert", "me querían ver muert",
    "nos quiere muert", "nos quieren muert", "nos quería muert",
    "nos querían muert", "nos quiere ver muert", "nos quieren ver muert",
    "nos quería ver muert", "nos querían ver muert",
    "wants me dead", "want me dead", "wanted me dead",
    "wants us dead", "want us dead", "wanted us dead",
    "threatened my life", "death threat", "amenaza de muerte",
    "amenazas de muerte", "says i'm dead", "says im dead",
    "dice que estoy muert",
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
def _require_exact_str(value: object, *, field: str = "content_text") -> str:
    """Refuse `str` subclasses and non-strings (#3262) so overridden `.lower()`,
    `.translate()`, or `.casefold()` methods can never disagree with C
    `PyUnicode` buffer readers (`json.dumps`, `content_commitment`, psycopg3)."""
    if type(value) is not str:
        raise ValueError(f"{field} must be an exact str")
    return value


def _fold(text: str) -> str:
    _require_exact_str(text)
    norm = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    if norm.isascii():
        return norm
    comb = [ord(c) for c in set(norm) if c >= "\x80" and unicodedata.combining(c)]
    if not comb:
        return norm
    return norm.translate(dict.fromkeys(comb, None))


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

# Issue #2293: Unicode hyphens/dashes (all Unicode 16.0 `Pd` Dash_Punctuation
# code points not already mapped to `-` by NFKD, plus `U+00AD` SOFT HYPHEN and
# `U+2212` MINUS SIGN) fold statically to ASCII `-` for lexicon matching only,
# never inside `_fold()` — `_fold()` also feeds `_THREAT_PUNCT` (`—`, `–`),
# where folding em/en dashes to ASCII `-` would turn `-` into a clause barrier
# in `_threat_words`, and `_PATTERN.pattern` is pinned by
# `test_tripwire_spanish.py::test_P3`. Kept static (never runtime
# `unicodedata.category(c) == "Pd"`) so Python 3.12 and 3.14 agree on `U+10D6E`.
_LEXICON_DASHES = str.maketrans({
    "\u00ad": "-",      # SOFT HYPHEN
    "\u058a": "-",      # ARMENIAN HYPHEN
    "\u05be": "-",      # HEBREW PUNCTUATION MAQAF
    "\u1400": "-",      # CANADIAN SYLLABICS HYPHEN
    "\u1806": "-",      # MONGOLIAN TODO SOFT HYPHEN
    "\u2010": "-",      # HYPHEN
    "\u2011": "-",      # NON-BREAKING HYPHEN (also NFKD -> U+2010)
    "\u2012": "-",      # FIGURE DASH
    "\u2013": "-",      # EN DASH (also NFKD target of U+FE32)
    "\u2014": "-",      # EM DASH (also NFKD target of U+FE31, U+FE58)
    "\u2015": "-",      # HORIZONTAL BAR
    "\u2212": "-",      # MINUS SIGN
    "\u2e17": "-",      # DOUBLE OBLIQUE HYPHEN
    "\u2e1a": "-",      # HYPHEN WITH DIAERESIS
    "\u2e3a": "-",      # TWO-EM DASH
    "\u2e3b": "-",      # THREE-EM DASH
    "\u2e40": "-",      # DOUBLE HYPHEN
    "\u2e5d": "-",      # OBLIQUE HYPHEN
    "\u301c": "-",      # WAVE DASH
    "\u3030": "-",      # WAVY DASH
    "\u30a0": "-",      # KATAKANA-HIRAGANA DOUBLE HYPHEN
    "\U00010d6e": "-",  # GARAY HYPHEN
    "\U00010ead": "-",  # YEZIDI HYPHENATION MARK
})


# WIRE_GATE_CHECKLIST 4e: non-Cf invisible/default-ignorable characters
# (Hangul fillers, combining grapheme joiner, Khmer invisible vowels,
# Mongolian free variation selectors) stripped alongside Unicode Cf format
# characters and variation selectors (U+FE00..U+FE0F, U+E0100..U+E01EF).
# Every code point here is assigned in both Unicode 15.0 (Python 3.12) and
# Unicode 16.0 (Python 3.14), and unassigned (Cn) code points are never
# dropped. Kept outside `_fold()` so `_THREAT_PUNCT` clause barriers,
# `_PATTERN.pattern`, `test_intake`'s FLOOR Cn pin, and Ruling 127's
# reserved-word token fold remain untouched.
_EXTRA_INVISIBLE = frozenset({
    "\u034f",      # COMBINING GRAPHEME JOINER
    "\u115f",      # HANGUL CHOSEONG FILLER
    "\u1160",      # HANGUL JUNGSEONG FILLER (also NFKD target of U+3164, U+FFA0)
    "\u17b4",      # KHMER VOWEL INHERENT AQ
    "\u17b5",      # KHMER VOWEL INHERENT AA
    "\u180b",      # MONGOLIAN FREE VARIATION SELECTOR ONE
    "\u180c",      # MONGOLIAN FREE VARIATION SELECTOR TWO
    "\u180d",      # MONGOLIAN FREE VARIATION SELECTOR THREE
    "\u180f",      # MONGOLIAN FREE VARIATION SELECTOR FOUR
    "\u3164",      # HANGUL FILLER
    "\uffa0",      # HALFWIDTH HANGUL FILLER
    "\U00013441",  # EGYPTIAN HIEROGLYPH FULL BLANK (#2962)
    "\U00013442",  # EGYPTIAN HIEROGLYPH HALF BLANK (#2962)
    "\U0001d159",  # MUSICAL SYMBOL NULL NOTEHEAD (#2962)
})


def _is_invisible(c: str) -> bool:
    """True for Unicode Cf format characters, Co Private Use Area code points
    (#2962), combining/enclosing/spacing marks (Mn, Me — #2853; Mc — #2962),
    variation selectors, and default-ignorable/blank fillers
    (WIRE_GATE_CHECKLIST 4e, #2962)."""
    o = ord(c)
    return (unicodedata.category(c) in ("Cf", "Co", "Mn", "Me", "Mc")
            or c in _EXTRA_INVISIBLE
            or 0xFE00 <= o <= 0xFE0F
            or 0xE0100 <= o <= 0xE01EF)


_LEXICON_DASH_KEYS = frozenset(_LEXICON_DASHES.keys())


def _drop_format(text: str) -> str:
    """Every Unicode format character (Cf), Private Use Area code point (Co —
    #2962), combining/enclosing/spacing mark (Mn, Me — #2853; Mc — #2962),
    and invisible filler/selector removed (issue 1068, WIRE_GATE_CHECKLIST 4e,
    #2962)."""
    _require_exact_str(text)
    if text.isascii():
        return text
    drop = [ord(c) for c in set(text) if c >= "\x80" and _is_invisible(c)]
    if not drop:
        return text
    return text.translate(dict.fromkeys(drop, None))


def _fold_and_drop(text: str) -> tuple[str, str, bool, bool]:
    """Fold `text` and strip invisible/format characters in one shared pass,
    returning `(folded, dropped, has_shy, has_dash)` so `tripwire_hit` and
    `spanish_entry_hit` never run NFKD or format stripping twice (#3212)."""
    _require_exact_str(text)
    norm = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    if norm.isascii():
        return norm, norm, False, False
    chars = set(norm)
    comb = [ord(c) for c in chars if c >= "\x80" and unicodedata.combining(c)]
    if comb:
        folded = norm.translate(dict.fromkeys(comb, None))
        fchars = chars - {chr(o) for o in comb}
    else:
        folded = norm
        fchars = chars
    inv = [ord(c) for c in fchars if c >= "\x80" and _is_invisible(c)]
    if not inv:
        dropped = folded
    elif inv == [0xAD]:
        dropped = folded.replace("\u00ad", "")
    else:
        dropped = folded.translate(dict.fromkeys(inv, None))
    has_shy = "\u00ad" in fchars
    has_dash = any(ord(c) in _LEXICON_DASH_KEYS for c in fchars)
    return folded, dropped, has_shy, has_dash


def _fold_lexicon(text: str) -> str:
    """Fold text for lexicon matching (`_PATTERN` / `_SPANISH_PATTERN`),
    stripping invisible/format characters (WIRE_GATE_CHECKLIST 4e) and
    normalizing Unicode hyphens and dashes to ASCII `-` without altering
    `_fold()`'s `_THREAT_PUNCT` clause barriers or Ruling 127's token fold."""
    return _drop_format(_fold(text)).translate(_LEXICON_DASHES)


# Issue #3180: `_` is a word separator in `_TOKEN` (`[^\W_]+`) and `-` directly
# between word characters joins multi-word emergency phrases (`active-shooter`,
# `heart-attack`, `not-breathing`, `sexual-assault`, `death-threat`,
# `kill-myself`) while keeping spaced dashes (`self — harm`) untouched.
_LEXICON_INNER_HYPHEN = re.compile(r"(?<=[^\W_])-+(?=[^\W_])")

# Issue #3179: runs of >= 3 identical letters in panicked typing (`gassss`,
# `can'ttt`, `killll`, `estoyyy`, `no puedooo`) collapse to 1 or 2 letters,
# matching `_threats()`'s stretch threshold without collapsing normal double
# letters (`gass`, `class`, `pass`).
_LEXICON_STRETCH_RUN = re.compile(r"([^\W\d_])\1{2,}")
_LEXICON_ASCII_STRETCH_RUN = re.compile(r"([a-z])\1{2,}")
_LEXICON_DOUBLE_PAIR = re.compile(r"([^\W\d_])\1")
_LEXICON_ANY_RUN = re.compile(r"([^\W\d_])\1+")
_LEXICON_ASCII_ANY_RUN = re.compile(r"([a-z])\1+")
_LEXICON_WORD_TOKEN = re.compile(r"[^\W_]+(?:'[^\W_]+)?")
_HAS_ASCII_LOWER = re.compile(r"[a-z]")
# Longest folded lexicon entry is 29 chars ("no me deja salir de su cuarto");
# a 96-char radius around changed spans covers every multi-word entry with room
# for extra whitespace while keeping sparse 200 KiB fallbacks tiny.
_LEXICON_WINDOW_RADIUS = 96


def _trie_alternation(terms: list[str]) -> str:
    """Compile a list of folded open-tail lexicon terms into a prefix-factored
    regex alternation (preserving `\\s+` for spaces) so scanning long non-ASCII
    NFKD expansions rejects non-matching characters in O(1) instead of testing
    240+ flat branches per word boundary (#3212)."""
    root: dict[str | None, dict] = {}
    for term in sorted(set(terms)):
        node = root
        for ch in term:
            node = node.setdefault(ch, {})
        node[None] = {}

    def render(node: dict[str | None, dict]) -> str:
        has_end = None in node
        children = sorted((k, v) for k, v in node.items() if k is not None)
        if not children:
            return ""
        parts = []
        for ch, sub in children:
            piece = r"\s+" if ch == " " else re.escape(ch)
            while None not in sub and len(sub) == 1:
                next_ch, next_sub = next(iter(sub.items()))
                piece += r"\s+" if next_ch == " " else re.escape(next_ch)
                sub = next_sub
            parts.append(piece + render(sub))
        body = parts[0] if len(parts) == 1 else "(?:" + "|".join(parts) + ")"
        return "(?:" + body + ")?" if has_end else body

    return render(root)


class _FastLexicon:
    """Drop-in `.search(text)` accelerator equivalent to `_alternation(exact, stems)`.

    Splits exact trailing-boundary terms (`gas\\b`) from leading-boundary stems
    compiled as a prefix trie (`\\b(?:...)`). `_PATTERN` and `_SPANISH_PATTERN`
    remain untouched for pinned pattern assertions (#3212)."""

    def __init__(self, exact: list[str], stems: list[str]) -> None:
        self._exact = (
            re.compile("|".join(
                re.escape(_fold(t)).replace(r"\ ", r"\s+") + r"\b" for t in exact
            ))
            if exact else None
        )
        self._stems = (
            re.compile(r"\b" + _trie_alternation([_fold(t) for t in stems]))
            if stems else None
        )

    def search(self, text: str):
        if self._exact is not None:
            m = self._exact.search(text)
            if m is not None:
                return m
        if self._stems is not None:
            return self._stems.search(text)
        return None


def _build_lexicon_stretch_tables():
    open_entries = _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS
    all_entries = _EXACT + open_entries
    all_words = frozenset(
        w for entry in all_entries for w in _LEXICON_WORD_TOKEN.findall(_fold(entry))
    )
    double_words = frozenset(
        w for w in all_words if _LEXICON_DOUBLE_PAIR.search(w)
    )
    # Double-letter lexicon words whose 1-letter collapse is ALSO a lexicon
    # word (`off`/`of`, `too`/`to`, `imma`/`ima`), so phrases combining one of
    # them with another stretched double-letter stem (e.g. `handful offf
    # pilllls`, `whole bottttle offf pilllls`) also try the 1-letter reading.
    ambiguous_doubles = frozenset(
        w for w in double_words
        if _LEXICON_DOUBLE_PAIR.sub(r"\1", w) in all_words
    )
    unambiguous_doubles = double_words - ambiguous_doubles
    # Final double-letter words of open-tail entries (`attack`, `assault`,
    # `shooter`, `shooting`, `reacciona`, `roofie`, etc.) where inflected tails
    # (`atttacks`, `assssaulting`, `shooooters`, `reacccionan`) still match
    # `_PATTERN`.
    tail_double_prefixes = tuple(sorted({
        words[-1]
        for entry in open_entries
        for words in (_LEXICON_WORD_TOKEN.findall(_fold(entry)),)
        if words and _LEXICON_DOUBLE_PAIR.search(words[-1]) and len(words[-1]) >= 4
    }))
    double_by_skeleton = MappingProxyType({
        _LEXICON_ANY_RUN.sub(r"\1", w): w for w in sorted(double_words)
    })
    tail_by_skeleton = tuple(sorted(
        ((_LEXICON_ANY_RUN.sub(r"\1", w), w) for w in tail_double_prefixes),
        key=lambda item: len(item[0]),
        reverse=True,
    ))
    tail_by_p2_mut: dict[str, list[tuple[str, str]]] = {}
    for tail_skel, tail_word in tail_by_skeleton:
        tail_by_p2_mut.setdefault(tail_skel[:2], []).append((tail_skel, tail_word))
    tail_by_p2 = MappingProxyType({k: tuple(v) for k, v in tail_by_p2_mut.items()})
    tail_skeletons = {s for s, _w in tail_by_skeleton}
    exact_skeletons = set(double_by_skeleton) - tail_skeletons
    parts = (
        [r"\b" + re.escape(s) for s in sorted(tail_skeletons, key=len, reverse=True)]
        + [r"\b" + re.escape(s) + r"\b"
           for s in sorted(exact_skeletons, key=len, reverse=True)]
    )
    def _skel(entry: str) -> str:
        return _LEXICON_ANY_RUN.sub(
            r"\1",
            _fold(entry).translate(_LEXICON_DASHES).replace(" ", "").replace("-", "").replace("_", ""),
        )

    exact_skels = {_skel(entry) for entry in _EXACT}
    stem_skels = {_skel(entry) for entry in open_entries}
    spaceless_skels = sorted(exact_skels | stem_skels)
    exact_only_skels = frozenset(exact_skels - stem_skels)
    return (
        all_words,
        double_words,
        ambiguous_doubles,
        unambiguous_doubles,
        tail_double_prefixes,
        double_by_skeleton,
        tail_by_skeleton,
        tail_by_p2,
        re.compile("|".join(parts)),
        re.compile(_trie_alternation(spaceless_skels)),
        exact_only_skels,
    )


(
    _LEXICON_ALL_WORDS,
    _LEXICON_DOUBLE_WORDS,
    _LEXICON_AMBIGUOUS_DOUBLES,
    _LEXICON_UNAMBIGUOUS_DOUBLES,
    _LEXICON_DOUBLE_TAIL_PREFIXES,
    _LEXICON_DOUBLE_BY_SKELETON,
    _LEXICON_DOUBLE_TAIL_BY_SKELETON,
    _LEXICON_DOUBLE_TAIL_BY_P2,
    _LEXICON_DOUBLE_SKELETON_RE,
    _LEXICON_SPACELESS_SKEL_RE,
    _LEXICON_EXACT_ONLY_SKELS,
) = _build_lexicon_stretch_tables()


def _normalize_separators(text: str) -> str:
    """Treat `_` as a word separator (matching `_TOKEN`) and `-+` directly
    between word characters as a phrase separator without altering spaced
    dashes (`self — harm`) or `_PATTERN.pattern` (#3180). Every hyphenated
    lexicon stem (`self-harm`, `non-consensual`) already has a space-separated
    twin (`self harm`, `non consensual`), so one pass covers both."""
    if "_" in text:
        text = text.replace("_", " ")
    if "-" in text:
        text = _LEXICON_INNER_HYPHEN.sub(" ", text)
    return text


def _merged_windows(text: str, spans, radius: int = _LEXICON_WINDOW_RADIUS) -> list[str]:
    """Return merged slices of `text` covering each `(start, end)` span with
    `radius` context on both sides, expanded to non-word boundaries so no word
    is split across a window edge. Strictly O(N): raw intervals merge first and
    word-boundary expansion clamps at previous coverage so every character of
    `text` is inspected at most once."""
    n = len(text)
    raw: list[list[int]] = []
    for start, end in spans:
        lo = max(0, start - radius)
        hi = min(n, end + radius)
        if raw and lo <= raw[-1][1]:
            if hi > raw[-1][1]:
                raw[-1][1] = hi
        else:
            raw.append([lo, hi])
    expanded: list[list[int]] = []
    for lo, hi in raw:
        prev_hi = expanded[-1][1] if expanded else 0
        if hi <= prev_hi:
            continue
        if lo > prev_hi:
            while lo > prev_hi and (
                text[lo - 1].isalnum()
                or (
                    text[lo - 1] == "'"
                    and lo - 2 >= prev_hi
                    and text[lo - 2].isalnum()
                    and lo < n
                    and text[lo].isalnum()
                )
            ):
                lo -= 1
        while hi < n and (
            text[hi].isalnum()
            or (
                text[hi] == "'"
                and hi > lo
                and text[hi - 1].isalnum()
                and hi + 1 < n
                and text[hi + 1].isalnum()
            )
        ):
            hi += 1
        if expanded and lo <= prev_hi:
            if hi > prev_hi:
                expanded[-1][1] = hi
        else:
            expanded.append([lo, hi])
    return [text[lo:hi] for lo, hi in expanded]


def _match_double_prefix_end(word: str, target: str) -> int | None:
    """Walk `word` and `target` in lockstep by consecutive-character runs.

    Returns the end index in `word` after matching all runs of `target`
    (requiring every double-letter run in `target` to appear with length >= 2
    in `word`), or `None` if `word` cannot collapse to `target` (#3265)."""
    i, n = 0, len(word)
    j, m = 0, len(target)
    while j < m:
        if i >= n:
            return None
        ch = target[j]
        if word[i] != ch:
            return None
        t_start = j
        while j < m and target[j] == ch:
            j += 1
        t_len = j - t_start
        w_start = i
        while i < n and word[i] == ch:
            i += 1
        w_len = i - w_start
        if t_len >= 2 and w_len < 2:
            return None
    return i


_WORD_CHAR = re.compile(r"\w")


def _is_word_char(ch: str) -> bool:
    """Match Python regex `\\w` semantics for a single character with an ASCII
    fast path (#3720)."""
    if ch.isascii():
        return ch.isalnum() or ch == "_"
    return _WORD_CHAR.match(ch) is not None


def _strip_trailing_stretch_runs(text: str) -> str | None:
    """Strip maximal `[a-z]` runs of length >= 3 ending at a `\\b` boundary in
    strictly O(len(text)) with zero regex backtracking (#3720). Returns `None`
    when `text` contains no trailing stretch run."""
    n = len(text)
    out: list[str] | None = None
    last = 0
    for m in _LEXICON_ASCII_STRETCH_RUN.finditer(text):
        end = m.end()
        if end < n and _is_word_char(text[end]):
            continue
        if out is None:
            out = []
        out.append(text[last:m.start()])
        last = end
    if out is None:
        return None
    out.append(text[last:])
    return "".join(out)


def _collapse_token_for_double(word: str, double_words=_LEXICON_DOUBLE_WORDS) -> str:
    """Collapse runs of >= 3 identical letters in a single stretched token to
    1 or 2 letters in O(len(word)) via precomputed 1-letter-skeleton tables,
    choosing a 2-letter collapse when a candidate matches a double-letter
    lexicon word or an open-tail double-letter prefix (including after dropping
    a trailing 3+ slip-key run `word[:k]`, e.g. `killllzzz` -> `kill`)
    regardless of how many characters in the panicked token were stretched
    (#3179, #3265, #3720)."""
    if _LEXICON_STRETCH_RUN.search(word) is None:
        return word
    end = len(word)
    k = end - 1
    while k > 0 and word[k - 1] == word[end - 1]:
        k -= 1
    full_skel = _LEXICON_ANY_RUN.sub(r"\1", word)
    if end - k >= 3 and k > 0:
        no_tail_skel = full_skel[:-1] if word[end - 1].isalpha() else _LEXICON_ANY_RUN.sub(r"\1", word[:k])
        candidates = ((word, full_skel), (word[:k], no_tail_skel))
    else:
        candidates = ((word, full_skel),)
    for base, skel in candidates:
        target = _LEXICON_DOUBLE_BY_SKELETON.get(skel)
        if (
            target is not None
            and target in double_words
            and _match_double_prefix_end(base, target) == len(base)
        ):
            return target
        tail_list = _LEXICON_DOUBLE_TAIL_BY_P2.get(skel[:2]) if len(skel) >= 2 else None
        if tail_list is None:
            continue
        for tail_skel, tail_word in tail_list:
            if tail_word in double_words and skel.startswith(tail_skel):
                end_pos = _match_double_prefix_end(base, tail_word)
                if end_pos is not None:
                    return tail_word + _LEXICON_STRETCH_RUN.sub(r"\1", base[end_pos:])
    return _LEXICON_STRETCH_RUN.sub(r"\1", word)


_ASCII_ALNUM_TAIL = re.compile(r"[a-zA-Z0-9]+")


def _collapse_stretched_double_window(
    window: str,
    double_words=_LEXICON_DOUBLE_WORDS,
) -> tuple[str, list[tuple[int, int]]]:
    """Strictly O(n) single-pass normalizer over only the tokens in `window`
    that contain a 3+ letter run, using a per-call cache (zero cross-call
    state). Also returns spans of tokens that resolved to an ambiguous double
    word (`off`/`of`, `too`/`to`, `imma`/`ima`)."""
    n = len(window)
    is_ascii = window.isascii()
    out: list[str] = []
    ambiguous_spans: list[tuple[int, int]] = []
    memo: dict[str, str] = {}
    last = 0
    for m in _LEXICON_STRETCH_RUN.finditer(window):
        if m.start() < last:
            continue
        start = m.start()
        while start > last and window[start - 1].isalnum():
            start -= 1
        end = m.end()
        if is_ascii:
            if end < n and window[end].isalnum():
                tm = _ASCII_ALNUM_TAIL.match(window, end)
                if tm is not None:
                    end = tm.end()
        else:
            while end < n and window[end].isalnum():
                end += 1
        out.append(window[last:start])
        token = window[start:end]
        collapsed = memo.get(token)
        if collapsed is None:
            collapsed = _collapse_token_for_double(token, double_words)
            memo[token] = collapsed
        if collapsed in _LEXICON_AMBIGUOUS_DOUBLES:
            ambiguous_spans.append((start, end))
        out.append(collapsed)
        last = end
        if last == n:
            break
    if last == 0:
        return window, ambiguous_spans
    out.append(window[last:])
    return "".join(out), ambiguous_spans


def _lexicon_search_stretched(
    pattern,
    text: str,
    *,
    stretch_re: re.Pattern = _LEXICON_STRETCH_RUN,
) -> bool:
    """Match `pattern` against `text` after collapsing runs of >= 3 identical
    letters on merged local windows around stretched spans (#3179)."""
    first = stretch_re.search(text)
    if first is None:
        return False
    spans = [(first.start(), first.end())]
    for m in stretch_re.finditer(text, first.end()):
        spans.append((m.start(), m.end()))
    for win in _merged_windows(text, spans):
        one = stretch_re.sub(r"\1", win)
        if pattern.search(one) is not None:
            return True
        has_double_skel = (
            _LEXICON_DOUBLE_SKELETON_RE.search(_LEXICON_DOUBLE_PAIR.sub(r"\1", one))
            is not None
        )
        if not has_double_skel:
            stripped = _strip_trailing_stretch_runs(win)
            if stripped is not None:
                no_tail = stretch_re.sub(r"\1", stripped)
                has_double_skel = (
                    _LEXICON_DOUBLE_SKELETON_RE.search(
                        _LEXICON_DOUBLE_PAIR.sub(r"\1", no_tail)
                    )
                    is not None
                )
        if has_double_skel:
            double_aware, ambig_spans = _collapse_stretched_double_window(win)
            if double_aware != one and pattern.search(double_aware) is not None:
                return True
            if ambig_spans:
                for sub_win in _merged_windows(win, ambig_spans):
                    unambig, _ = _collapse_stretched_double_window(
                        sub_win, _LEXICON_UNAMBIGUOUS_DOUBLES
                    )
                    if (unambig != sub_win
                            and unambig != _LEXICON_STRETCH_RUN.sub(r"\1", sub_win)
                            and pattern.search(unambig) is not None):
                        return True
    return False


def _drop_format_keep_shy(text: str) -> str:
    """Drop invisible/format characters except U+00AD SOFT HYPHEN so local
    windows around soft hyphens cannot be pushed apart by stacked invisibles."""
    if text.isascii():
        return text
    drop = [
        ord(c) for c in set(text)
        if c >= "\x80" and c != "\u00ad" and _is_invisible(c)
    ]
    if not drop:
        return text
    return text.translate(dict.fromkeys(drop, None))


_SHY_RUN = re.compile(r"\u00ad+")
_SHY_TOKEN = re.compile(r"(?:[^\W_]|\u00ad)+(?:'(?:[^\W_]|\u00ad)+)*")
_SHY_WORD_TOKEN = re.compile(r"(?:[^\W_]|\u00ad)+")
_SHY_SPACELESS_STRIP = re.compile(r"[\u00ad\s\-_]+")
_SHY_CORE_WS_RUN = re.compile(r"\s+")
_SHY_CORE_DASH_RUN = re.compile(r"-+")
_SHY_CORE_USCORE_RUN = re.compile(r"_+")
_MAX_SHY_DP_PARTS = 64
_MAX_SHY_DP_STEPS = 16_384
_MAX_SHY_MIXED_SCANS = 1024
_SHY_CHUNK_BUDGET = 128
_SHY_CHUNK_DP_STEPS = 4096
_SHY_CHUNK_STEP = 1024
_SHY_CHUNK_OVERLAP = 256
_SHY_MAX_TOKEN_SLICE_PARTS = 16
_SHY_MAX_SINGLE_SPLITS = 8


def _collapse_shy_parts(
    parts: list[str],
    part_lo: int | None = None,
    part_hi: int | None = None,
) -> tuple[list[str], int | None, int | None]:
    """Collapse runs of >= 3 consecutive soft-hyphen-separated parts composed
    solely of the same ASCII lowercase letter `c` (or >= 2 such parts following
    a part ending in `c`, e.g. `w` + `a\\u00ad`*65 or `he\\u00adki\\u00ad` +
    `l\\u00adll\\u00ad`*33) into a part ending in `c * 3` so stretch collapsing
    preserves both `c` and `cc` readings without blowing `_MAX_SHY_DP_PARTS` or
    single-split limits (#3720)."""
    n = len(parts)
    if n < 3:
        return parts, part_lo, part_hi
    out: list[str] = []
    new_lo = part_lo
    new_hi = part_hi
    i = 0
    while i < n:
        p = parts[i]
        if p:
            c = p[0]
            if "a" <= c <= "z" and (len(p) == 1 or p == c * len(p)):
                j = i + 1
                while j < n:
                    pj = parts[j]
                    if pj and pj[0] == c and (len(pj) == 1 or pj == c * len(pj)):
                        j += 1
                    else:
                        break
                run_len = j - i
                prev_same = bool(out) and out[-1].endswith(c)
                if run_len >= 3 or (prev_same and run_len >= 2):
                    out.append(c * 3)
                    target_idx = len(out) - 1
                    if part_lo is not None and i <= part_lo < j:
                        new_lo = target_idx
                    if part_hi is not None and i <= part_hi < j:
                        new_hi = target_idx
                    i = j
                    continue
        target_idx = len(out)
        out.append(p)
        if part_lo is not None and i == part_lo:
            new_lo = target_idx
        if part_hi is not None and i == part_hi:
            new_hi = target_idx
        i += 1
    return out, new_lo, new_hi


def _collapse_shy_letter_runs(text: str) -> str:
    if "\u00ad" not in text:
        return text

    def _repl(m: re.Match) -> str:
        tok = m.group()
        if "\u00ad" not in tok:
            return tok
        parts = tok.split("\u00ad")
        if len(parts) < 3:
            return tok
        collapsed, _, _ = _collapse_shy_parts(parts)
        if len(collapsed) == len(parts):
            return tok
        return "\u00ad".join(collapsed)

    return _SHY_TOKEN.sub(_repl, text)


def _normalize_shy_core_key(core: str) -> str:
    if "\u00ad\u00ad" in core:
        core = _SHY_RUN.sub("\u00ad", core)
    if core.isascii():
        if _LEXICON_ASCII_ANY_RUN.search(core) is not None:
            core = _LEXICON_ASCII_ANY_RUN.sub(r"\1", core)
    elif _LEXICON_ANY_RUN.search(core) is not None:
        core = _LEXICON_ANY_RUN.sub(r"\1", core)
    if "  " in core or "\t" in core or "\n" in core or "\r" in core:
        core = _SHY_CORE_WS_RUN.sub(" ", core)
    if "--" in core:
        core = _SHY_CORE_DASH_RUN.sub("-", core)
    if "__" in core:
        core = _SHY_CORE_USCORE_RUN.sub("_", core)
    return core


def _is_lexicon_shy_word(word: str) -> bool:
    if word in _LEXICON_ALL_WORDS:
        return True
    if _LEXICON_ASCII_STRETCH_RUN.search(word) is not None:
        if _LEXICON_STRETCH_RUN.sub(r"\1", word) in _LEXICON_ALL_WORDS:
            return True
        skel = _LEXICON_ANY_RUN.sub(r"\1", word)
        if skel in _LEXICON_DOUBLE_BY_SKELETON:
            return True
    return False


def _segment_shy_token(token: str, dp_budget: list[int], is_word=_is_lexicon_shy_word) -> str:
    """Segment a single soft-hyphenated token into known words in O(m^2)
    bounded by BOTH per-token `_MAX_SHY_DP_PARTS` and a per-call cross-token
    `dp_budget` (`_MAX_SHY_DP_STEPS`) so mixed intra+inter-word U+00AD across
    2, 3, or more words resolves without exponential or cross-token CPU
    amplification (#3720)."""
    parts = token.split("\u00ad")
    m = len(parts)
    if m < 2 or m > _MAX_SHY_DP_PARTS:
        return "".join(parts)
    steps = m * (m + 1) // 2
    if dp_budget[0] < steps:
        dp_budget[0] = 0
        return "".join(parts)
    dp_budget[0] -= steps
    # dp[i] = (known_chars_covered, negative_word_count, prev_index)
    # Maximizing known_chars_covered first, then minimizing split count.
    dp: list[tuple[int, int, int]] = [(-1, 0, -1)] * (m + 1)
    dp[0] = (0, 0, -1)
    for i in range(m):
        base_cov, base_neg_words, _ = dp[i]
        acc = ""
        for j in range(i + 1, m + 1):
            acc += parts[j - 1]
            cov = base_cov + (len(acc) if is_word(acc) else 0)
            cand = (cov, base_neg_words - 1, i)
            if cand[:2] > dp[j][:2]:
                dp[j] = cand
    if dp[m][0] == 0:
        return "".join(parts)
    words: list[str] = []
    idx = m
    while idx > 0:
        prev = dp[idx][2]
        words.append("".join(parts[prev:idx]))
        idx = prev
    words.reverse()
    return " ".join(words)


def _shy_windows(folded: str) -> list[str]:
    """Extract merged local windows around all U+00AD soft hyphens in `folded`,
    jumping across dense runs via `rfind` to stay fast on 1 MiB adversarial
    soft-hyphen floods (#3720)."""
    kept = _drop_format_keep_shy(folded)
    n = len(kept)
    shy_spans: list[tuple[int, int]] = []
    merge_gap = 2 * _LEXICON_WINDOW_RADIUS
    pos = kept.find("\u00ad")
    while pos != -1:
        span_start = pos
        span_end = pos + 1
        while span_end < n:
            nxt = kept.rfind("\u00ad", span_end, min(n, span_end + merge_gap + 1))
            if nxt == -1:
                break
            span_end = nxt + 1
        shy_spans.append((span_start, span_end))
        pos = kept.find("\u00ad", span_end + merge_gap + 1)
    return _merged_windows(kept, shy_spans)


_ASCII_SHY_STRIP_TRANS = str.maketrans("", "", " \t\n\r\f\v\x1c\x1d\x1e\x1f-_")


def _compact_shy(text: str, *, translate_dashes: bool = True) -> str:
    src = text.replace("\u00ad", "") if "\u00ad" in text else text
    if src.isascii():
        return _LEXICON_ASCII_ANY_RUN.sub(r"\1", src.translate(_ASCII_SHY_STRIP_TRANS))
    if translate_dashes:
        src = src.translate(_LEXICON_DASHES)
    return _LEXICON_ANY_RUN.sub(r"\1", _SHY_SPACELESS_STRIP.sub("", src))


def _compact_shy_with_map(
    text: str, *, translate_dashes: bool = True
) -> tuple[str, list[int], list[int]]:
    src = text.translate(_LEXICON_DASHES) if translate_dashes else text
    chars: list[str] = []
    starts: list[int] = []
    ends: list[int] = []
    prev_alpha = ""
    for idx, ch in enumerate(src):
        if ch == "\u00ad" or ch == "-" or ch == "_" or ch.isspace():
            continue
        if ch == prev_alpha and ch.isalpha():
            ends[-1] = idx + 1
            continue
        chars.append(ch)
        starts.append(idx)
        ends.append(idx + 1)
        prev_alpha = ch if ch.isalpha() else ""
    return "".join(chars), starts, ends


def _is_non_shy_sep(ch: str) -> bool:
    return ch != "\u00ad" and not _is_word_char(ch)


def _shy_adjacent_ok(norm_win: str, shy_pos: int, direction: int, pred) -> bool:
    wn = len(norm_win)
    parts: list[str] = []
    idx = shy_pos + direction
    for _ in range(4):
        if direction < 0:
            end = idx + 1
            while idx >= 0 and _is_word_char(norm_win[idx]):
                idx -= 1
            start = idx + 1
            if start < end:
                parts.append(norm_win[start:end])
                if pred("".join(reversed(parts))):
                    return True
            if idx < 0 or norm_win[idx] != "\u00ad":
                break
            idx -= 1
        else:
            start = idx
            while idx < wn and _is_word_char(norm_win[idx]):
                idx += 1
            if start < idx:
                parts.append(norm_win[start:idx])
                if pred("".join(parts)):
                    return True
            if idx >= wn or norm_win[idx] != "\u00ad":
                break
            idx += 1
    return False


def _snap_collapsed_left(
    norm_win: str, abs_lo: int, first_end: int, *, shy_prev_ok=None
) -> int | None:
    if abs_lo == 0 or not _is_word_char(norm_win[abs_lo - 1]):
        return abs_lo
    lead_ch = norm_win[abs_lo]
    for p_idx in range(first_end - 1, abs_lo, -1):
        if norm_win[p_idx] == lead_ch and _is_non_shy_sep(norm_win[p_idx - 1]):
            return p_idx
    if shy_prev_ok is not None:
        for p_idx in range(first_end - 1, abs_lo, -1):
            if norm_win[p_idx] == lead_ch and norm_win[p_idx - 1] == "\u00ad":
                if _shy_adjacent_ok(norm_win, p_idx - 1, -1, shy_prev_ok):
                    return p_idx
    return None


def _snap_collapsed_right(
    norm_win: str,
    last_start: int,
    abs_hi: int,
    wn: int,
    *,
    allow_shy: bool = False,
) -> int | None:
    if abs_hi >= wn or not _is_word_char(norm_win[abs_hi]):
        return abs_hi
    tail_ch = norm_win[last_start]
    for p_idx in range(abs_hi - 1, last_start, -1):
        if norm_win[p_idx - 1] == tail_ch and _is_non_shy_sep(norm_win[p_idx]):
            return p_idx
    if allow_shy:
        for p_idx in range(abs_hi - 1, last_start, -1):
            if norm_win[p_idx - 1] == tail_ch and norm_win[p_idx] == "\u00ad":
                return p_idx
    return None


def _snap_match_right(
    pattern: re.Pattern,
    compact: str,
    cm_start: int,
    cm_end: int,
    starts: list[int],
    ends: list[int],
    chunk_start: int,
    norm_win: str,
    wn: int,
    *,
    allow_shy: bool = False,
) -> tuple[int, int] | None:
    """Return `(cm_end, abs_hi)` snapped to a right word boundary (or inside a
    collapsed boundary-letter run), shrinking greedy `pattern` matches that
    overshot a separator (e.g. `matar rapido` matching `matara`)."""
    abs_hi = chunk_start + ends[cm_end - 1]
    snapped_hi = _snap_collapsed_right(
        norm_win, chunk_start + starts[cm_end - 1], abs_hi, wn, allow_shy=allow_shy
    )
    if snapped_hi is not None:
        return cm_end, snapped_hi
    for end_k in range(cm_end - 1, cm_start, -1):
        k_hi = chunk_start + ends[end_k - 1]
        sk = _snap_collapsed_right(
            norm_win, chunk_start + starts[end_k - 1], k_hi, wn, allow_shy=allow_shy
        )
        if (
            sk is not None
            and (sk != k_hi or k_hi >= wn or norm_win[k_hi] != "\u00ad")
            and pattern.fullmatch(compact, cm_start, end_k) is not None
        ):
            return end_k, sk
    return None


def _safe_slice_bounds(text: str, lo: int, hi: int) -> tuple[int, int]:
    """Expand `(lo, hi)` away from word interiors so slicing never creates a
    synthetic `\\b` boundary (bounded to 64 chars per edge, #3720)."""
    n = len(text)
    lo_limit = max(0, lo - 64)
    while lo > lo_limit and _is_word_char(text[lo - 1]):
        lo -= 1
    hi_limit = min(n, hi + 64)
    while hi < hi_limit and _is_word_char(text[hi]):
        hi += 1
    if lo > 0 and _is_word_char(text[lo - 1]):
        while lo < hi and _is_word_char(text[lo]):
            lo += 1
    if hi < n and _is_word_char(text[hi]):
        while hi > lo and _is_word_char(text[hi - 1]):
            hi -= 1
    return lo, hi


def _iter_shy_chunks(norm_win: str):
    n = len(norm_win)
    size = _SHY_CHUNK_STEP + _SHY_CHUNK_OVERLAP
    if n <= size:
        yield 0, norm_win
        return
    start = 0
    while start < n:
        end = min(n, start + size)
        lo, hi = _safe_slice_bounds(norm_win, start, end)
        if lo < hi:
            yield lo, norm_win[lo:hi]
        if end == n:
            break
        start += _SHY_CHUNK_STEP


def _segment_shy_text_bounded(
    text: str,
    dp_budget: list[int],
    is_word,
    focus_lo: int | None = None,
    focus_hi: int | None = None,
    *,
    focus_only: bool = False,
) -> str:
    """Segment soft-hyphenated tokens in `text`; if a token exceeds the part
    limit and a focus span is supplied, segment only the bounded part slice
    around the focus span so glued junk prefixes cannot blind a real emergency
    (#3720). When `focus_only=True`, skip DP on unrelated filler tokens."""
    slice_limit = (2 * _SHY_MAX_TOKEN_SLICE_PARTS) if focus_only else _MAX_SHY_DP_PARTS
    out: list[str] = []
    last = 0
    for m in _SHY_TOKEN.finditer(text):
        tok = m.group()
        if "\u00ad" not in tok:
            continue
        out.append(text[last:m.start()])
        parts = tok.split("\u00ad")
        in_focus = (
            focus_lo is not None
            and focus_hi is not None
            and m.start() < focus_hi
            and m.end() > focus_lo
        )
        part_lo: int | None = None
        part_hi: int | None = None
        if len(parts) > slice_limit and in_focus:
            rel_lo = max(0, focus_lo - m.start())
            rel_hi = min(len(tok), max(rel_lo + 1, focus_hi - m.start()))
            part_lo = tok.count("\u00ad", 0, rel_lo)
            part_hi = tok.count("\u00ad", 0, rel_hi - 1)
        if len(parts) >= 3:
            parts, part_lo, part_hi = _collapse_shy_parts(parts, part_lo, part_hi)
        if focus_only and not in_focus:
            if is_word("".join(parts)):
                out.append("".join(parts))
            elif len(parts) > _SHY_MAX_TOKEN_SLICE_PARTS:
                if focus_lo is not None and m.end() <= focus_lo:
                    sub_lo = len(parts) - _SHY_MAX_TOKEN_SLICE_PARTS
                    prefix = "".join(parts[:sub_lo])
                    seg = _segment_shy_token(
                        "\u00ad".join(parts[sub_lo:]), dp_budget, is_word
                    )
                    out.append(prefix + " " + seg if prefix else seg)
                elif focus_hi is not None and m.start() >= focus_hi:
                    sub_hi = _SHY_MAX_TOKEN_SLICE_PARTS
                    seg = _segment_shy_token(
                        "\u00ad".join(parts[:sub_hi]), dp_budget, is_word
                    )
                    suffix = "".join(parts[sub_hi:])
                    out.append(seg + " " + suffix if suffix else seg)
                else:
                    out.append("".join(parts))
            else:
                out.append(_segment_shy_token("\u00ad".join(parts), dp_budget, is_word))
        elif (
            len(parts) > slice_limit
            and part_lo is not None
            and part_hi is not None
        ):
            sub_lo = max(0, part_lo - _SHY_MAX_TOKEN_SLICE_PARTS)
            sub_hi = min(len(parts), part_hi + 1 + _SHY_MAX_TOKEN_SLICE_PARTS)
            sub_tok = "\u00ad".join(parts[sub_lo:sub_hi])
            seg = _segment_shy_token(sub_tok, dp_budget, is_word)
            prefix = "".join(parts[:sub_lo]) + (" " if sub_lo > 0 else "")
            suffix = (" " if sub_hi < len(parts) else "") + "".join(parts[sub_hi:])
            out.append(prefix + seg + suffix)
        else:
            out.append(_segment_shy_token("\u00ad".join(parts), dp_budget, is_word))
        last = m.end()
    if last == 0:
        return text
    out.append(text[last:])
    return "".join(out)


def _mixed_shy_window_batch(
    raw_win: str,
    *,
    is_word=_is_lexicon_shy_word,
    skel_re: re.Pattern = _LEXICON_SPACELESS_SKEL_RE,
    cue_compact_re: re.Pattern | None = None,
    cue_word_re: re.Pattern | None = None,
    normalize_lexicon: bool = True,
) -> str | None:
    """Build ONE bounded `" ; "`-delimited batch string of mixed intra+inter-word
    soft-hyphen candidates for `raw_win` using spaceless-skeleton prefiltering
    and per-chunk budgets so junk prefixes never starve a later emergency and
    1 MiB soft-hyphen floods stay strictly bounded (#3720)."""
    if "\u00ad" not in raw_win:
        return None
    norm_win = _SHY_RUN.sub("\u00ad", raw_win) if "\u00ad\u00ad" in raw_win else raw_win
    compact_all = _compact_shy(norm_win, translate_dashes=normalize_lexicon)
    if skel_re.search(compact_all) is None:
        return None
    if cue_compact_re is not None and cue_compact_re.search(compact_all) is None:
        if cue_word_re is None or cue_word_re.search(norm_win) is None:
            return None
    parts: list[str] = []
    seen: set[str] = set()
    seen_cores: set[tuple[str, str, str, int]] = set()
    radius = _LEXICON_WINDOW_RADIUS

    def _emit(raw_cand: str, budget: list[int]) -> None:
        if budget[0] <= 0:
            return
        cand = (
            _normalize_separators(raw_cand.translate(_LEXICON_DASHES))
            if normalize_lexicon
            else raw_cand
        )
        if cand not in seen:
            seen.add(cand)
            parts.append(cand)
            budget[0] -= 1

    wn = len(norm_win)
    for chunk_start, chunk in _iter_shy_chunks(norm_win):
        budget = [_SHY_CHUNK_BUDGET]
        dp_budget = [_SHY_CHUNK_DP_STEPS]
        if chunk is not norm_win:
            chunk_compact = _compact_shy(chunk, translate_dashes=normalize_lexicon)
            if skel_re.search(chunk_compact) is None:
                continue
            if cue_compact_re is not None and cue_compact_re.search(chunk_compact) is None:
                if cue_word_re is None or cue_word_re.search(chunk) is None:
                    continue
        compact, starts, ends = _compact_shy_with_map(
            chunk, translate_dashes=normalize_lexicon
        )
        cn = len(chunk)
        search_pos = 0
        while budget[0] > 0:
            cm = skel_re.search(compact, search_pos)
            if cm is None:
                break
            search_pos = cm.start() + 1
            span_lo = starts[cm.start()]
            span_hi = ends[cm.end() - 1]
            abs_lo = chunk_start + span_lo
            abs_hi = chunk_start + span_hi
            snapped_lo = _snap_collapsed_left(
                norm_win, abs_lo, chunk_start + ends[cm.start()]
            )
            if snapped_lo is None:
                continue
            abs_lo = snapped_lo
            span_lo = abs_lo - chunk_start
            if abs_hi < wn and _is_word_char(norm_win[abs_hi]):
                snapped = _snap_match_right(
                    skel_re, compact, cm.start(), cm.end(), starts, ends, chunk_start, norm_win, wn
                )
                if snapped is not None:
                    _end_k, abs_hi = snapped
                    span_hi = abs_hi - chunk_start
                elif not (
                    abs_hi + 2 < wn
                    and norm_win[abs_hi] == norm_win[abs_hi + 1] == norm_win[abs_hi + 2]
                ) and (
                    cm.group() in _LEXICON_EXACT_ONLY_SKELS
                    or "\u00ad" in norm_win[chunk_start + starts[cm.end() - 1] : abs_hi]
                ):
                    continue
            if "\u00ad" not in chunk[max(0, span_lo - 1) : min(cn, span_hi + 1)]:
                continue
            lead_space = " " if (span_lo > 0 and chunk[span_lo - 1] == "\u00ad") else ""
            trail_space = " " if (span_hi < cn and chunk[span_hi] == "\u00ad") else ""
            core = _collapse_shy_letter_runs(chunk[span_lo:span_hi])
            if core.isascii():
                repeat_class = (
                    2
                    if _LEXICON_ASCII_STRETCH_RUN.search(core) is not None
                    else (1 if _LEXICON_ASCII_ANY_RUN.search(core) is not None else 0)
                )
            else:
                repeat_class = (
                    2
                    if _LEXICON_STRETCH_RUN.search(core) is not None
                    else (1 if _LEXICON_ANY_RUN.search(core) is not None else 0)
                )
            core_key = (
                lead_space,
                _normalize_shy_core_key(core),
                trail_space,
                repeat_class,
            )
            if core_key in seen_cores:
                continue
            seen_cores.add(core_key)
            ctx_lo, ctx_hi = _safe_slice_bounds(
                chunk, max(0, span_lo - radius), min(cn, span_hi + radius)
            )
            left_end = span_lo - 1 if lead_space else span_lo
            right_start = span_hi + 1 if trail_space else span_hi
            left = chunk[ctx_lo:left_end].replace("\u00ad", "") + lead_space
            right = trail_space + chunk[right_start:ctx_hi].replace("\u00ad", "")
            if "\u00ad" in core:
                if dp_budget[0] > 0:
                    _emit(
                        left + _segment_shy_text_bounded(core, dp_budget, is_word) + right,
                        budget,
                    )
                if lead_space or trail_space:
                    _emit(left + core.replace("\u00ad", "") + right, budget)
                pos = core.find("\u00ad")
                splits = 0
                while pos != -1 and splits < _SHY_MAX_SINGLE_SPLITS and budget[0] > 0:
                    _emit(
                        left
                        + core[:pos].replace("\u00ad", "")
                        + " "
                        + core[pos + 1:].replace("\u00ad", "")
                        + right,
                        budget,
                    )
                    splits += 1
                    pos = core.find("\u00ad", pos + 1)
            else:
                _emit(left + core + right, budget)
    if not parts:
        return None
    return " ; ".join(parts)


def _lexicon_match_folded(
    pattern: re.Pattern,
    folded: str,
    dropped: str,
    has_shy: bool,
    has_dash: bool,
    *,
    shy_windows: list[str] | None = None,
) -> bool:
    fast = _FAST_LEXICON.get(pattern)
    matcher = fast if fast is not None else pattern
    stretch_re = _LEXICON_ASCII_STRETCH_RUN if fast is not None else _LEXICON_STRETCH_RUN
    cleaned = dropped.translate(_LEXICON_DASHES) if has_dash else dropped
    primary = _normalize_separators(cleaned)
    if matcher.search(primary) is not None:
        return True
    if _lexicon_search_stretched(matcher, primary, stretch_re=stretch_re):
        return True
    if has_shy:
        windows = shy_windows if shy_windows is not None else _shy_windows(folded)
        for raw_win in windows:
            hy_dashed = raw_win.replace("\u00ad", "-")
            if not hy_dashed.isascii():
                hy_dashed = hy_dashed.translate(_LEXICON_DASHES)
            hy_win = _normalize_separators(hy_dashed)
            mixed = _mixed_shy_window_batch(raw_win)
            if mixed is not None:
                hy_win = hy_win + " ; " + mixed
            if matcher.search(hy_win) is not None:
                return True
            if _lexicon_search_stretched(matcher, hy_win, stretch_re=stretch_re):
                return True
    return False


def _threat_hit_in(text: str, lang_filter: str | None) -> bool:
    if lang_filter is None:
        return next(_threats_from_dropped(text), None) is not None
    return any(lang == lang_filter for _c, _a, lang in _threats_from_dropped(text))


def _shy_enclitic_tail_check(
    chunk: str,
    compact: str,
    starts: list[int],
    ends: list[int],
    cm_end: int,
    chunk_start: int,
    norm_win: str,
    wn: int,
) -> tuple[str, int] | bool | None:
    """Match 1 or 2 Spanish enclitics on `compact` starting at `cm_end`
    without crossing any non-U+00AD separator (` `, `-`, `_`, whitespace), then
    validate the right word boundary (or >= 3-char trailing stretch run) on
    `norm_win` (#3720). Returns `(tail, abs_end)` on match, `False` if an
    enclitic matched but failed its right boundary, or `None` if no enclitic
    started at `cm_end`."""
    c_len = len(compact)
    if cm_end >= c_len:
        return None
    tail_end_c = cm_end
    prev_end = ends[cm_end - 1]
    limit = min(c_len, cm_end + 6)
    while tail_end_c < limit:
        nxt_start = starts[tail_end_c]
        if nxt_start != prev_end and chunk[prev_end:nxt_start] != "\u00ad":
            break
        nxt_end = ends[tail_end_c]
        prev_end = nxt_end
        tail_end_c += 1
        ch0 = chunk[nxt_start]
        if any(c != ch0 and c != "\u00ad" for c in chunk[nxt_start:nxt_end]):
            break
    if tail_end_c == cm_end:
        return None
    em = _RULE_SHY_ENCLITIC_TAIL_RE.match(compact, cm_end, tail_end_c)
    if em is None:
        return None
    abs_e_end = chunk_start + ends[em.end() - 1]
    snapped_e = _snap_collapsed_right(
        norm_win, chunk_start + starts[em.end() - 1], abs_e_end, wn
    )
    if snapped_e is not None:
        return em.group(), snapped_e
    if (
        abs_e_end + 2 < wn
        and norm_win[abs_e_end] == norm_win[abs_e_end + 1] == norm_win[abs_e_end + 2]
    ):
        return em.group(), abs_e_end
    return False


def _shy_enclitic_tail_end(
    chunk: str,
    compact: str,
    starts: list[int],
    ends: list[int],
    cm_end: int,
    chunk_start: int,
    norm_win: str,
    wn: int,
) -> tuple[str, int] | None:
    res = _shy_enclitic_tail_check(
        chunk, compact, starts, ends, cm_end, chunk_start, norm_win, wn
    )
    return res if isinstance(res, tuple) else None


def _shy_threat_right_boundary_ok(
    chunk: str,
    span_hi: int,
    cn: int,
    *,
    compact: str | None = None,
    cm_end: int | None = None,
    chunk_start: int = 0,
    starts: list[int] | None = None,
    ends: list[int] | None = None,
    src_chunk: str | None = None,
) -> bool:
    if span_hi >= cn or not _is_word_char(chunk[span_hi]):
        return True
    if (
        span_hi + 2 < cn
        and chunk[span_hi] == chunk[span_hi + 1] == chunk[span_hi + 2]
    ):
        return True
    if compact is not None and cm_end is not None and ends is not None:
        c_src = src_chunk if src_chunk is not None else chunk
        c_starts = starts
        if c_starts is None:
            _c, c_starts, _e = _compact_shy_with_map(c_src, translate_dashes=False)
        return (
            _shy_enclitic_tail_end(
                c_src, compact, c_starts, ends, cm_end, chunk_start, chunk, cn
            )
            is not None
        )
    em = _RULE_SHY_ENCLITIC_TAIL_RE.match(chunk, span_hi)
    if em is not None:
        e_end = em.end()
        if e_end >= cn or not _is_word_char(chunk[e_end]):
            return True
        if (
            e_end + 2 < cn
            and chunk[e_end] == chunk[e_end + 1] == chunk[e_end + 2]
        ):
            return True
    return False


def _threat_dedupe_key(cand: str) -> str:
    """Build a semantics-preserving dedupe key for `_threats_with_shy` by
    replacing non-rule/non-cue/non-barrier filler tokens with `_` and barrier
    punctuation gaps with `|` while preserving token order, word distance, and
    clause barriers. Never passed to `_threat_hit_in` (#3720)."""
    parts: list[str] = []
    last = 0
    for m in _TOKEN.finditer(cand):
        if last > 0 and not _THREAT_PUNCT.isdisjoint(cand[last:m.start()]):
            parts.append("|")
        w = m.group()
        if w in _RULE_SHY_DEDUPE_WORDS or (
            "a" <= w[0] <= "z"
            and (
                _is_threat_shy_atom(w)
                or (
                    _LEXICON_ASCII_STRETCH_RUN.search(w) is not None
                    and _is_threat_shy_word(w)
                )
            )
        ):
            parts.append(w)
        else:
            parts.append("_")
        last = m.end()
    return " ".join(parts)


def _threat_ctx_key(ctx: str) -> str | None:
    """Dedupe key for `_threats_with_shy` DP contexts: replaces non-shy
    filler tokens with `_` and barrier punctuation gaps with `|`, keeping all
    `\\u00ad`-bearing and rule/cue/barrier tokens verbatim. Returns `None` if
    any token still exceeds `_MAX_SHY_DP_PARTS` after run collapsing (#3720)."""
    parts: list[str] = []
    last = 0
    for m in _SHY_WORD_TOKEN.finditer(ctx):
        if last > 0 and not _THREAT_PUNCT.isdisjoint(ctx[last:m.start()]):
            parts.append("|")
        tok = m.group()
        if "\u00ad" in tok:
            if tok.count("\u00ad") >= _MAX_SHY_DP_PARTS:
                collapsed, _, _ = _collapse_shy_parts(tok.split("\u00ad"))
                if len(collapsed) > _MAX_SHY_DP_PARTS:
                    return None
                tok = "\u00ad".join(collapsed)
            parts.append(tok)
        elif tok in _RULE_SHY_DEDUPE_WORDS or (
            "a" <= tok[0] <= "z"
            and (
                _is_threat_shy_atom(tok)
                or (
                    _LEXICON_ASCII_STRETCH_RUN.search(tok) is not None
                    and _is_threat_shy_word(tok)
                )
            )
        ):
            parts.append(tok)
        else:
            parts.append("_")
        last = m.end()
    return " ".join(parts)


def _is_cue_word_form(word: str, cue_words: frozenset[str]) -> bool:
    if not word or not ("a" <= word[0] <= "z"):
        return False
    if word in cue_words:
        return True
    if _LEXICON_ASCII_STRETCH_RUN.search(word) is not None:
        return _LEXICON_ASCII_STRETCH_RUN.sub(r"\1", word) in cue_words
    return False


def _build_cue_prefix_table(
    cue_words: frozenset[str],
) -> tuple[frozenset[str], frozenset[str], frozenset[str]]:
    any_words: set[str] = set()
    prefixes: set[str] = set()
    starts: set[str] = set()
    for w in cue_words:
        col = _LEXICON_ASCII_ANY_RUN.sub(r"\1", w)
        any_words.add(col)
        starts.add(col[0])
        for k in range(1, len(col) + 1):
            prefixes.add(col[:k])
    return frozenset(starts), frozenset(prefixes), frozenset(any_words)


def _slice_has_threat_cue(
    parts: list[str],
    cue_words: frozenset[str],
    cue_starts: frozenset[str],
    cue_prefixes: frozenset[str],
    cue_any: frozenset[str],
) -> bool:
    pn = len(parts)
    for i in range(pn):
        p0 = parts[i]
        if not p0 or p0[0] not in cue_starts:
            continue
        acc = ""
        col = ""
        last_ch = ""
        for j in range(i, pn):
            p = parts[j]
            if not p:
                continue
            acc += p
            if len(p) == 1:
                if p != last_ch:
                    col += p
                    last_ch = p
            else:
                for ch in p:
                    if ch != last_ch:
                        col += ch
                        last_ch = ch
            if col not in cue_prefixes:
                break
            if col in cue_any and _is_cue_word_form(acc, cue_words):
                return True
            if len(acc) > 16:
                break
    return False


def _ctx_has_threat_cue(
    ctx: str,
    focus_lo: int,
    focus_hi: int,
    cue_words: frozenset[str],
    es_tail: str | None = None,
) -> bool:
    """Require a real word-bounded (or U+00AD-bounded) cue token in `ctx`
    before charging `_threats_with_shy` budget, rejecting interior substrings
    such as `he` in `the` and `te` in `mate` at zero budget cost (#3720)."""
    if es_tail is not None and any(
        es_tail.startswith(p) or (es_tail.startswith("se") and es_tail[2:] == p)
        for p in _RULE_SHY_ES_CUE_PRONOUNS
    ):
        return True
    cue_meta = _CUE_PREFIX_TABLES.get(cue_words)
    if cue_meta is None:
        cue_meta = _build_cue_prefix_table(cue_words)
    cue_starts, cue_prefixes, cue_any = cue_meta
    for m in _SHY_WORD_TOKEN.finditer(ctx):
        tok = m.group()
        if "\u00ad" not in tok:
            if _is_cue_word_form(tok, cue_words):
                return True
            continue
        flat = tok.replace("\u00ad", "")
        if _is_cue_word_form(flat, cue_words):
            return True
        in_focus = m.start() < focus_hi and m.end() > focus_lo
        parts = tok.split("\u00ad")
        if in_focus:
            part_lo: int | None = None
            part_hi: int | None = None
            if len(parts) > _MAX_SHY_DP_PARTS:
                rel_lo = max(0, focus_lo - m.start())
                rel_hi = min(len(tok), max(rel_lo + 1, focus_hi - m.start()))
                part_lo = tok.count("\u00ad", 0, rel_lo)
                part_hi = tok.count("\u00ad", 0, rel_hi - 1)
            if len(parts) >= 3:
                parts, part_lo, part_hi = _collapse_shy_parts(parts, part_lo, part_hi)
            if len(parts) > _MAX_SHY_DP_PARTS and part_lo is not None and part_hi is not None:
                parts = parts[
                    max(0, part_lo - _SHY_MAX_TOKEN_SLICE_PARTS)
                    : min(len(parts), part_hi + 1 + _SHY_MAX_TOKEN_SLICE_PARTS)
                ]
            if _slice_has_threat_cue(parts, cue_words, cue_starts, cue_prefixes, cue_any):
                return True
        else:
            if len(parts) >= 3:
                parts, _, _ = _collapse_shy_parts(parts)
            slices = (
                (parts,)
                if len(parts) <= _SHY_MAX_TOKEN_SLICE_PARTS
                else (
                    parts[:_SHY_MAX_TOKEN_SLICE_PARTS],
                    parts[-_SHY_MAX_TOKEN_SLICE_PARTS:],
                )
            )
            for s in slices:
                if _slice_has_threat_cue(s, cue_words, cue_starts, cue_prefixes, cue_any):
                    return True
    return False


def _threats_with_shy(
    folded: str,
    *,
    lang_filter: str | None = None,
    shy_windows: list[str] | None = None,
) -> bool:
    """Check soft-hyphen split and mixed intra+inter-word candidates against
    `_threats_from_dropped` when U+00AD is present (e.g. `he\\u00adkilled\\u00adme`,
    `he\\u00adki\\u00adllllzzz\\u00adme`), prefiltering chunks by threat-act
    skeleton and word-bounded sender/passive cue with per-chunk budgets so
    noise prefixes never blind a later threat and 1 MiB floods stay strictly
    bounded (#3720)."""
    windows = shy_windows if shy_windows is not None else _shy_windows(folded)
    act_re = _RULE_SHY_ES_ACT_SKEL_RE if lang_filter == "es" else _RULE_SHY_ACT_SKEL_RE
    cue_compact_re = (
        _RULE_SHY_ES_CUE_COMPACT_RE if lang_filter == "es" else _RULE_SHY_CUE_COMPACT_RE
    )
    cue_word_re = None if lang_filter == "es" else _RULE_SHY_CUE_WORD_RE
    cue_words = _RULE_SHY_ES_CUE_WORDS if lang_filter == "es" else _RULE_SHY_CUE_WORDS
    radius = _LEXICON_WINDOW_RADIUS
    seen_cands: set[str] = set()
    seen_dp_ctx: set[str] = set()
    for raw_win in windows:
        norm_win = _SHY_RUN.sub("\u00ad", raw_win) if "\u00ad\u00ad" in raw_win else raw_win
        compact_all = _compact_shy(norm_win, translate_dashes=False)
        if act_re.search(compact_all) is None:
            continue
        if cue_compact_re.search(compact_all) is None:
            if cue_word_re is None or cue_word_re.search(norm_win) is None:
                continue
        wn = len(norm_win)
        for chunk_start, chunk in _iter_shy_chunks(norm_win):
            scan_budget = [_SHY_CHUNK_BUDGET]
            dp_budget = [_SHY_CHUNK_DP_STEPS]
            if chunk is not norm_win:
                chunk_compact = _compact_shy(chunk, translate_dashes=False)
                if act_re.search(chunk_compact) is None:
                    continue
                if cue_compact_re.search(chunk_compact) is None:
                    if cue_word_re is None or cue_word_re.search(chunk) is None:
                        continue
            compact, starts, ends = _compact_shy_with_map(chunk, translate_dashes=False)
            cn = len(chunk)
            search_pos = 0
            while scan_budget[0] > 0:
                cm = act_re.search(compact, search_pos)
                if cm is None:
                    break
                search_pos = cm.start() + 1
                span_lo = starts[cm.start()]
                span_hi = ends[cm.end() - 1]
                abs_lo = chunk_start + span_lo
                abs_hi = chunk_start + span_hi
                snapped_lo = _snap_collapsed_left(
                    norm_win,
                    abs_lo,
                    chunk_start + ends[cm.start()],
                    shy_prev_ok=_is_threat_shy_or_es_a,
                )
                if snapped_lo is None:
                    continue
                abs_lo = snapped_lo
                span_lo = abs_lo - chunk_start
                cm_end = cm.end()
                is_es_act = (
                    lang_filter == "es"
                    or _RULE_SHY_ES_ACT_SKEL_RE.fullmatch(compact, cm.start(), cm_end)
                    is not None
                )
                left_glued_cue = (
                    abs_lo > 0
                    and norm_win[abs_lo - 1] == "\u00ad"
                    and _shy_adjacent_ok(
                        norm_win,
                        abs_lo - 1,
                        -1,
                        _is_threat_shy_or_es_a if is_es_act else _is_threat_shy_word,
                    )
                )
                es_tail: str | None = None
                if abs_hi < wn and _is_word_char(norm_win[abs_hi]):
                    snapped = _snap_match_right(
                        act_re,
                        compact,
                        cm.start(),
                        cm_end,
                        starts,
                        ends,
                        chunk_start,
                        norm_win,
                        wn,
                        allow_shy=left_glued_cue,
                    )
                    if snapped is not None:
                        cm_end, abs_hi = snapped
                        span_hi = abs_hi - chunk_start
                        new_is_es_act = (
                            lang_filter == "es"
                            or _RULE_SHY_ES_ACT_SKEL_RE.fullmatch(compact, cm.start(), cm_end)
                            is not None
                        )
                        if new_is_es_act != is_es_act:
                            is_es_act = new_is_es_act
                            left_glued_cue = (
                                abs_lo > 0
                                and norm_win[abs_lo - 1] == "\u00ad"
                                and _shy_adjacent_ok(
                                    norm_win,
                                    abs_lo - 1,
                                    -1,
                                    _is_threat_shy_or_es_a if is_es_act else _is_threat_shy_word,
                                )
                            )
                    elif not (
                        abs_hi + 2 < wn
                        and norm_win[abs_hi] == norm_win[abs_hi + 1] == norm_win[abs_hi + 2]
                    ):
                        if not is_es_act:
                            continue
                        tail_res = _shy_enclitic_tail_end(
                            chunk, compact, starts, ends, cm_end, chunk_start, norm_win, wn
                        )
                        if tail_res is None:
                            continue
                        es_tail = tail_res[0]
                if es_tail is None and abs_hi < wn and norm_win[abs_hi] == "\u00ad":
                    if is_es_act:
                        tail_res = _shy_enclitic_tail_check(
                            chunk, compact, starts, ends, cm_end, chunk_start, norm_win, wn
                        )
                        if tail_res is False:
                            continue
                        if isinstance(tail_res, tuple):
                            es_tail = tail_res[0]
                    if (
                        es_tail is None
                        and not left_glued_cue
                        and not _shy_adjacent_ok(norm_win, abs_hi, 1, _is_threat_shy_word)
                    ):
                        continue
                ctx_lo, ctx_hi = _safe_slice_bounds(
                    chunk, max(0, span_lo - radius), min(cn, span_hi + radius)
                )
                ctx = chunk[ctx_lo:ctx_hi]
                if "\u00ad" not in ctx:
                    continue
                focus_lo = span_lo - ctx_lo
                focus_hi = span_hi - ctx_lo
                if not _ctx_has_threat_cue(ctx, focus_lo, focus_hi, cue_words, es_tail):
                    continue
                ctx_key = _threat_ctx_key(ctx)
                if ctx_key is not None:
                    if ctx_key in seen_dp_ctx:
                        continue
                    seen_dp_ctx.add(ctx_key)
                cands: list[str] = []
                if dp_budget[0] > 0:
                    cands.append(
                        _segment_shy_text_bounded(
                            ctx,
                            dp_budget,
                            _is_threat_shy_word,
                            focus_lo=focus_lo,
                            focus_hi=focus_hi,
                            focus_only=True,
                        )
                    )
                else:
                    cands.append(ctx.replace("\u00ad", " "))
                for cand in cands:
                    cand_key = _threat_dedupe_key(cand)
                    if cand_key in seen_cands:
                        continue
                    seen_cands.add(cand_key)
                    if _threat_hit_in(cand, lang_filter):
                        return True
                    scan_budget[0] -= 1
                    if scan_budget[0] <= 0:
                        break
    return False


def _lexicon_match(pattern: re.Pattern, text: str) -> bool:
    """Match `pattern` against `text` after lexicon folding.

    When U+00AD SOFT HYPHEN is present, check both the stripped reading (so
    `s\\u00admoke` matches `smoke`, WIRE_GATE_CHECKLIST 4e) and local windows
    of the hyphen reading (so `self\\u00adharm` still matches `self-harm`,
    #2293) without re-scanning unrelated prose.
    """
    folded, dropped, has_shy, has_dash = _fold_and_drop(text)
    return _lexicon_match_folded(pattern, folded, dropped, has_shy, has_dash)


def tripwire_hit(content_text: str) -> bool:
    """The entries' expression, or the rule above (issue 1068); nothing
    else."""
    folded, dropped, has_shy, has_dash = _fold_and_drop(content_text)
    windows = _shy_windows(folded) if has_shy else None
    return (
        _lexicon_match_folded(
            _PATTERN, folded, dropped, has_shy, has_dash, shy_windows=windows
        )
        or next(_threats_from_dropped(dropped), None) is not None
        or next(_threats_now(folded), None) is not None
        or (has_shy and _threats_with_shy(folded, shy_windows=windows))
    )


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
    "me quiere muert", "me quieren muert", "me quería muert",
    "me querían muert", "me quiere ver muert", "me quieren ver muert",
    "me quería ver muert", "me querían ver muert",
    "nos quiere muert", "nos quieren muert", "nos quería muert",
    "nos querían muert", "nos quiere ver muert", "nos quieren ver muert",
    "nos quería ver muert", "nos querían ver muert",
    "amenaza de muerte", "amenazas de muerte", "dice que estoy muert",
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
})
_SPANISH_PATTERN = re.compile(_alternation(
    [t for t in _EXACT if t in _SPANISH],
    [t for t in _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS
     if t in _SPANISH]))
_FAST_LEXICON = {
    _PATTERN: _FastLexicon(
        _EXACT, _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS
    ),
    _SPANISH_PATTERN: _FastLexicon(
        [t for t in _EXACT if t in _SPANISH],
        [t for t in _STEMS + _SELF_HARM_STEMS + _SEXUAL_VIOLENCE_STEMS
         if t in _SPANISH],
    ),
}


def spanish_entry_hit(content_text: str) -> bool:
    """A Spanish entry, or a Spanish clause of the rule (issue 1068): what
    the SMS reply reads to add ruling 348's bilingual DRAFT. True only for
    a text `tripwire_hit` holds."""
    folded, dropped, has_shy, has_dash = _fold_and_drop(content_text)
    return (
        _lexicon_match_folded(_SPANISH_PATTERN, folded, dropped, has_shy, has_dash)
        or any(lang == "es" for _c, _a, lang in _threats_from_dropped(dropped))
        or any(lang == "es" for _c, _a, lang in _threats_now(folded))
        or (has_shy and _threats_with_shy(folded, lang_filter="es"))
    )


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
    _require_exact_str(content_text)
    return ["".join(str(unicodedata.decimal(c)) for c in t)
            if t.isdecimal() else t
            for t in _TOKEN.findall(_fold(content_text).casefold())]


def reserved_word_hit(content_text: str) -> bool:
    """Every word reserved, every word HELP, or 911 or SOS standing apart.

    The first and the last are ruling 127's; the middle one is the v1.15
    clause. (DD-012: each class also holds its Spanish cries.)"""
    _require_exact_str(content_text)
    words = _words(content_text)
    return bool(words) and (all(w in _RESERVED for w in words)
                            or all(w in _BARE_HELP for w in words)
                            or not _ANYWHERE.isdisjoint(words))


def spanish_cry_hit(content_text: str) -> bool:
    """Whether a Spanish cry stands as its own word (DD-012). Never a hold."""
    _require_exact_str(content_text)
    return not _SPANISH_CRIES.isdisjoint(_words(content_text))


# ======================================================================
# ISSUE 1068: VIOLENCE DONE TO THE SENDER, HELD BY A RULE (v1.20)
# ======================================================================
# A text is held when an ACT of violence, in any inflection, has the sender
# as the one it is done to; no list of helping verbs. Every word the rule
# reads is declared in the lists below, once; the founder strikes a word by
# deleting it. Every word is a draft for his strike and for the native
# review issue 535 owes.
#   English: "me", "us" or "my" within `_THREAT_WINDOW["en"]` words AFTER
#     an act ("he hit me", "he's going to fucking kill me", "he hit my
#     face"); the sender as the subject of a passive ("I was stabbed", "I've
#     been beaten up"); the threat as she received it, "you", "u" or "ya"
#     after the act ("I'll kill you").
#   Spanish: "me" or "nos" within `_THREAT_WINDOW["es"]` words BEFORE an act
#     ("mi ex me va a matar", "me está intentando matar"), or attached to an
#     infinitive or gerund ("va a matarme"); a passive ("fui agredida", "he
#     sido amenazada"); the threat as she received it, "te" before the act
#     or attached ("te voy a matar", "voy a matarte").
# A window never crosses a clause barrier: punctuation, or a barrier word of
# the window's language. One exception, E1: "killing me" (or "murdering",
# and "my" as "me") is let go only when a be-form or its contraction stands
# right before the act and no person word stands earlier in its clause
# (the floor's own "this printer in the cedar lab is killing me"); "stop
# killing me" and "my dad is killing me" are held.
# A word is `_TOKEN`'s run over `_fold`'s output after Unicode format
# characters (category Cf: zero-width space and joiners, word joiner, soft
# hyphen) are removed; a barrier is read in the gap between two words. A run
# of three or more of one letter at a word's end is also read as one, two
# or none of that letter ("MATARRR", "KILL MERRR"), found by a scan, never
# by a backtracking search: the rule runs inside the admission lock. Every
# list below that can hold a text is compared with each of those readings
# of a word, the passive's heads, be-forms and subjects among them ("FUIII
# golpeada", "I WASSS ATTACKED"); the barrier words, which only ever stop a
# window, are compared as written, on purpose, so that a stretched one
# ("sooo", "queee") never stops one (toward holding). A Spanish verb the
# rule reads (an act, or a phrase act's head) is also read after an "a"
# glued to its infinitive or gerund, with its attached pronouns and in each
# reading ("me va amatar", "va amatarme", "me va ahacer daño"). The rule
# keeps no state between calls. Its reasons (the clause, the act, the
# clause's language) are a return value only: never sealed, logged or paged.

#: Spanish acts of one word, regular in -ar or -ir: the infinitive (as it is
#: written) and the stem its -e endings take (the spelling change before e:
#: "ataque", "pegue", "amenace").
_THREAT_ACTS_ES = {
    "matar": "mat",
    "asesinar": "asesin",
    "agredir": "agred",
    "golpear": "golpe",
    "pegar": "pegu",
    "apuñalar": "apuñal",
    "acuchillar": "acuchill",
    "disparar": "dispar",
    "balear": "bale",
    "ahorcar": "ahorqu",
    "estrangular": "estrangul",
    "atacar": "ataqu",
    "violar": "viol",
    "amenazar": "amenac",
    "lastimar": "lastim",
    "empujar": "empuj",
    "abofetear": "abofete",
    "cachetear": "cachete",
    "arrastrar": "arrastr",
    "jalonear": "jalone",
    "patear": "pate",
    "maltratar": "maltrat",
    "abusar": "abus",
}
#: Spanish acts whose forms are written out: herir, and the heads of the
#: phrase acts below that are not regular.
_THREAT_IRREGULAR_ES = {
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
        "harías", "harían", "haga", "hagas", "hagan", "hiciera", "hicieran",
        "hecho", "haciendo", "haz"),
    "dar": (
        "dar", "doy", "das", "da", "damos", "dan", "di", "diste", "dio",
        "dimos", "dieron", "daba", "dabas", "daban", "daré", "darás", "dará",
        "daremos", "darán", "daría", "darían", "dé", "des", "den", "diera",
        "dieran", "dado", "dando"),
}
#: The endings of a regular -ar verb after its stem; then those after the
#: stem before e; then a regular -ir verb's.
_THREAT_ENDINGS_AR = (
    "ar", "o", "as", "a", "amos", "ais", "an", "e", "aste", "asteis", "aron",
    "aba", "abas", "abamos", "abais", "aban", "ara", "aras", "aramos", "aran",
    "ase", "ases", "asen", "aria", "arias", "ariamos", "arian", "are",
    "aremos", "ado", "ada", "ados", "adas", "ando")
_THREAT_ENDINGS_AR_E = ("e", "es", "emos", "eis", "en")
_THREAT_ENDINGS_IR = (
    "ir", "o", "es", "e", "imos", "is", "en", "i", "iste", "io", "isteis",
    "ieron", "ia", "ias", "iamos", "ian", "a", "as", "amos", "an", "iera",
    "ieras", "ieran", "iese", "ire", "ira", "iremos", "iran", "iria", "irias",
    "irian", "ido", "ida", "idos", "idas", "iendo")
#: Spanish acts of more than one word: (the act's name, its head verb, the
#: words one of which must follow the head within
#: `_THREAT_PHRASE_REACH["es"]` words, a plural "s" allowed).
_THREAT_PHRASES_ES = (
    ("hacer daño", "hacer", ("daño",)),
    ("dar una paliza", "dar", ("paliza",)),
    ("quitar la vida", "quitar", ("vida",)),
    ("dar una cachetada", "dar", ("cachetada",)),
    ("dar una bofetada", "dar", ("bofetada",)),
    ("partir la cara", "partir", ("cara",)),
    ("agarrar del cuello / del pelo", "agarrar", ("cuello", "pelo")),
    ("dar una patada", "dar", ("patada",)),
    ("dar un puñetazo", "dar", ("puñetazo",)),
    ("dar un golpe", "dar", ("golpe",)),
)
#: English acts: each act's forms, written out.
_THREAT_ACTS_EN = {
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
    "attack": ("attack", "attacks", "attacked", "attacking", "attackin"),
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
    "abuse": ("abuse", "abuses", "abused", "abusing", "abusin"),
}
#: English acts of more than one word: (the act's name, its head's forms,
#: the words one of which must follow the head within
#: `_THREAT_PHRASE_REACH["en"]` words).
_THREAT_PHRASES_EN = (
    ("grab … by the neck / throat / hair",
     ("grab", "grabs", "grabbed", "grabbing", "grabbin"),
     ("neck", "throat", "hair")),
)
#: English acts whose sender stands after a fixed run of words: (the act's
#: name, the act it begins with, each word of the run as its choices); the
#: window opens after the run's last word ("he beat the shit out of me").
_THREAT_RUNS_EN = (
    ("beat the shit / hell / crap out of", "beat",
     (("the",), ("shit", "hell", "crap"), ("out",), ("of",))),
)
#: How many words a window reads, and how far a phrase act's word may stand.
_THREAT_WINDOW = {"en": 3, "es": 5}
_THREAT_PHRASE_REACH = {"en": 4, "es": 3}
#: The sender, and the one a forwarded threat was sent to.
_THREAT_SENDER_EN = ("me", "us", "my")
_THREAT_FORWARDED_EN = ("you", "u", "ya")
_THREAT_SENDER_ES = ("me", "nos")
_THREAT_FORWARDED_ES = ("te",)
#: The pronouns attached to a Spanish verb, at most two; the first one names
#: who it is done to. Attached, they count only on these endings.
_THREAT_ENCLITICS_ES = ("me", "te", "nos", "se", "lo", "la", "le", "los",
                        "las", "les")
_THREAT_ATTACHING_ENDINGS_ES = ("ar", "er", "ir", "ando", "iendo")
#: The passive: English subjects up to three words before a be-form, then
#: the act's participle within the window (a form ending in -ed or -en, or a
#: bare participle); Spanish heads, then a participle within the window.
_THREAT_PASSIVE_SUBJECTS_EN = ("i", "we", "im", "ive", "weve")
_THREAT_PASSIVE_BE_EN = ("was", "were", "got", "get", "gets", "getting",
                         "gotten", "been", "being")
_THREAT_BARE_PARTICIPLES_EN = ("hit", "hurt", "beat", "shot")
_THREAT_PASSIVE_HEADS_ES = ("fui", "fuimos", "he sido", "hemos sido",
                            "estoy siendo", "estamos siendo")
_THREAT_PARTICIPLE_ENDINGS_ES = ("ado", "ada", "ados", "adas", "ido", "ida",
                                 "idos", "idas")
#: v1.21 (#1421): the same passive NOW, for the sender alone. One of these
#: heads ("I'm" is the words i, m), then the participle as the very NEXT word:
#: "I'm shot", "estoy baleada". Nothing may stand between them ("we're ok
#: nobody got shot"), and "we", "hurt", "hit", "herida" and "be" are left out
#: on purpose (the note on v1.21 at the head of this file). A head of the last
#: list says that it is not so. Its first word only ever lets a text go, so it
#: is compared as written, like a barrier word (#2851): "nowww estoy baleado"
#: and a screamed "nooo estoy baleado" are held. `_threats_now` alone reads
#: these five lists.
_THREAT_NOW_HEADS_EN = ("i m", "im", "i am")
_THREAT_NOW_FORMS_EN = ("shot", "stabbed")
_THREAT_NOW_HEADS_ES = ("estoy",)
_THREAT_NOW_ACTS_ES = ("balear", "apuñalar")
_THREAT_NOW_NOT_ES = ("no estoy", "ni estoy")
#: Clause barriers: punctuation between two words, and these words.
_THREAT_BARRIER_PUNCT = (".", ",", ";", ":", "!", "?", "¿", "¡", "(", ")",
                         "[", "]", '"', "…", "—", "–")
_THREAT_BARRIER_WORDS_ES = ("que", "si", "porque", "cuando", "pero",
                            "aunque", "donde")
_THREAT_BARRIER_WORDS_EN = ("when", "if", "because", "but", "so", "can",
                            "could", "please", "thank", "thanks", "let")
#: E1: the act forms it reads, the be-forms and contractions that must stand
#: right before them, and the person words that keep the text held.
_THREAT_E1_FORMS_EN = ("killing", "killin", "murdering", "murderin")
_THREAT_E1_BE_EN = ("is", "are", "was", "were", "s", "re",
                    "its", "thats", "youre", "hes", "shes", "theyre")
_THREAT_E1_PERSONS_EN = (
    "i", "he", "she", "they", "him", "her", "them", "hes", "shes", "theyre",
    "someone", "somebody", "ex", "boyfriend", "girlfriend", "husband",
    "wife", "partner", "bf", "gf", "fiance", "fiancee", "dad", "father",
    "stepdad", "stepfather", "mom", "mother", "stepmom", "stepmother",
    "brother", "sister", "uncle", "cousin", "roommate", "neighbor",
    "neighbour", "man", "men", "guy", "guys", "stranger", "boss")


# Below: only what is built once from the lists above, never a word of its
# own. A form is read after `_fold`, so an accent or "ñ" written in a list
# matches the text with or without it.
def _threat_regex(acts):
    """One named group per act: (act, pattern of its folded forms)."""
    return "|".join("(?P<a%d>%s)" % (k, p) for k, (_n, p) in enumerate(acts))


def _regular_es(infinitive, stem_e):
    stem, kind = _fold(infinitive[:-2]), infinitive[-2:]
    endings = _THREAT_ENDINGS_IR if kind == "ir" else _THREAT_ENDINGS_AR
    forms = [stem + e for e in endings]
    if kind == "ar":
        forms += [_fold(stem_e) + e for e in _THREAT_ENDINGS_AR_E]
    return forms


def _forms_es(verb):
    if verb in _THREAT_IRREGULAR_ES:
        return [_fold(f) for f in _THREAT_IRREGULAR_ES[verb]]
    return _regular_es(verb, _THREAT_ACTS_ES.get(verb, verb[:-2]))


def _alternatives(forms):
    return "|".join(re.escape(f) for f in sorted(set(forms), key=len,
                                                   reverse=True))


def _imperative_stems_es() -> frozenset[str]:
    """Folded Spanish affirmative imperative stems (tú / usted / ustedes)
    derived from the declared Spanish act and phrase-head verbs (#3181)."""
    stems: set[str] = set()
    irregular_imp = {
        "herir": ("hiere", "hiera", "hieran"),
        "hacer": ("haz", "haga", "hagan"),
        "dar": ("da", "de", "den"),
    }
    verbs = list(_THREAT_ACTS_ES) + list(_THREAT_IRREGULAR_ES) + [
        head for _name, head, _words in _THREAT_PHRASES_ES
    ]
    for verb in dict.fromkeys(verbs):
        if verb in irregular_imp:
            stems.update(_fold(f) for f in irregular_imp[verb])
        elif verb.endswith("ar"):
            stem = _fold(verb[:-2])
            stem_e = _fold(_THREAT_ACTS_ES.get(verb, verb[:-2]))
            stems.update((stem + "a", stem_e + "e", stem_e + "en"))
        elif verb.endswith("ir"):
            stem = _fold(verb[:-2])
            stems.update((stem + "e", stem + "a", stem + "an"))
    return frozenset(stems)


_ES_IMPERATIVE_STEMS = _imperative_stems_es()
# English false-positive collisions where an imperative stem + `te` spells an
# ordinary English word (#3181: "violate" = viola+te, "disparate" = dispara+te).
_ES_ENCLITIC_EXCLUSIONS = frozenset({"violate", "disparate"})
_THREAT_ES_NAMES = list(_THREAT_ACTS_ES) + [
    v for v in _THREAT_IRREGULAR_ES if v not in {h for _n, h, _w in
                                                 _THREAT_PHRASES_ES}]
_THREAT_CLITICS = "(?P<tail>(?:%s){0,2})" % "|".join(_THREAT_ENCLITICS_ES)
_THREAT_ES_ONE = re.compile("(?:%s)%s" % (_threat_regex(
    [(v, _alternatives(_forms_es(v))) for v in _THREAT_ES_NAMES]),
    _THREAT_CLITICS))
_THREAT_ES_HEADS = [(name, re.compile("(?P<a0>%s)%s" % (
    _alternatives(_forms_es(head)), _THREAT_CLITICS)),
    frozenset(_fold(w) for w in words))
    for name, head, words in _THREAT_PHRASES_ES]
_THREAT_EN_FORMS = {_fold(f): act for act, forms in _THREAT_ACTS_EN.items()
                    for f in forms}
_THREAT_EN_HEADS = {_fold(f): (name, frozenset(words))
                    for name, forms, words in _THREAT_PHRASES_EN
                    for f in forms}
_THREAT_PUNCT = frozenset(_fold("".join(_THREAT_BARRIER_PUNCT)))
_THREAT_STOP = {"es": frozenset(_THREAT_BARRIER_WORDS_ES),
                "en": frozenset(_THREAT_BARRIER_WORDS_EN)}
_THREAT_ES_PASSIVE = [tuple(h.split(" ")) for h in _THREAT_PASSIVE_HEADS_ES]
# Fast O(1) prefix/set guards for `_threats_from_dropped`: every threat word is
# pure ASCII lowercase `[a-z]` (all Spanish act base forms have length >= 2), so
# non-ASCII or non-matching-prefix tokens skip regex evaluation entirely (#3212).
_RULE_ES_ONE_P2 = frozenset(
    f[:2] for v in _THREAT_ES_NAMES for f in _forms_es(v)
)
_RULE_ES_HEADS_P2 = tuple(
    (name, head, needs, frozenset(f[:2] for f in _forms_es(head_v)))
    for (name, head, needs), (_n2, head_v, _w2) in zip(
        _THREAT_ES_HEADS, _THREAT_PHRASES_ES
    )
)
_RULE_ES_ANY_P2 = _RULE_ES_ONE_P2.union(
    *(p2 for _n, _h, _nd, p2 in _RULE_ES_HEADS_P2)
)
_RULE_ES_PASSIVE_FIRST = frozenset(h[0] for h in _THREAT_ES_PASSIVE)
_RULE_E1_PERSONS_EN = frozenset(_THREAT_E1_PERSONS_EN)
_RULE_E1_FORMS_EN = frozenset(_THREAT_E1_FORMS_EN)
_RULE_E1_BE_EN = frozenset(_THREAT_E1_BE_EN)
_RULE_PASSIVE_BE_EN = frozenset(_THREAT_PASSIVE_BE_EN)
_RULE_PASSIVE_SUBJECTS_EN = frozenset(_THREAT_PASSIVE_SUBJECTS_EN)
_RULE_BARE_PARTICIPLES_EN = frozenset(_THREAT_BARE_PARTICIPLES_EN)
_RULE_SENDER_EN = frozenset(_THREAT_SENDER_EN)
_RULE_FORWARDED_EN = frozenset(_THREAT_FORWARDED_EN)
_RULE_SENDER_ES = frozenset(_THREAT_SENDER_ES)
_RULE_FORWARDED_ES = frozenset(_THREAT_FORWARDED_ES)
_RULE_RUN_ACTS_EN = frozenset(a for _n, a, _r in _THREAT_RUNS_EN)


def _build_threat_double_indexes():
    """Precompute immutable O(1) 1-letter-skeleton lookup tables for double-letter
    threat words and double-letter Spanish attaching/imperative stems (#3265)."""
    words: set[str] = set()
    words.update(_THREAT_EN_FORMS)
    words.update(_THREAT_EN_HEADS)
    for _n, _f, needs in _THREAT_PHRASES_EN:
        words.update(needs)
    words.update(_THREAT_PASSIVE_BE_EN)
    words.update(_THREAT_E1_PERSONS_EN)
    es_verbs = list(_THREAT_ES_NAMES) + [h for _n, h, _w in _THREAT_PHRASES_ES]
    es_prefixes: set[str] = set()
    for v in dict.fromkeys(es_verbs):
        for form in _forms_es(v):
            words.add(form)
            if _LEXICON_DOUBLE_PAIR.search(form) and (
                form.endswith(_THREAT_ATTACHING_ENDINGS_ES)
                or form in _ES_IMPERATIVE_STEMS
            ):
                es_prefixes.add(form)
    for _n, _h, needs in _THREAT_PHRASES_ES:
        for nw in needs:
            f = _fold(nw)
            words.add(f)
            words.add(f + "s")
    by_skeleton = {
        _LEXICON_ANY_RUN.sub(r"\1", w): w
        for w in sorted(words)
        if _LEXICON_DOUBLE_PAIR.search(w)
    }
    prefix_by_p2: dict[str, list[tuple[str, str]]] = {}
    for w in sorted(es_prefixes, key=len, reverse=True):
        s = _LEXICON_ANY_RUN.sub(r"\1", w)
        prefix_by_p2.setdefault(s[:2], []).append((s, w))
    es_prefix_by_p2 = {k: tuple(v) for k, v in prefix_by_p2.items()}
    return (
        MappingProxyType(by_skeleton),
        MappingProxyType(es_prefix_by_p2),
    )


_THREAT_DOUBLE_BY_SKELETON, _THREAT_DOUBLE_ES_PREFIX_BY_P2 = (
    _build_threat_double_indexes()
)


def _build_threat_shy_tables():
    """Derive soft-hyphen segmentation words, act-skeleton prefilters, and
    sender/passive cue regexes directly from the declared threat lists (#3720).
    Every list `_threats_from_dropped` reads belongs here. The `_THREAT_NOW_*`
    lists do not: `_threats_now` reads soft hyphens itself."""
    en_words: set[str] = set()
    en_words.update(_THREAT_EN_FORMS)
    en_words.update(_THREAT_EN_HEADS)
    for _n, _f, needs in _THREAT_PHRASES_EN:
        en_words.update(_fold(w) for w in needs)
    for _n, _a, run in _THREAT_RUNS_EN:
        for choices in run:
            en_words.update(_fold(w) for w in choices)
    en_words.update(_THREAT_SENDER_EN)
    en_words.update(_THREAT_FORWARDED_EN)
    en_words.update(_THREAT_PASSIVE_SUBJECTS_EN)
    en_words.update(_THREAT_PASSIVE_BE_EN)
    en_words.update(_THREAT_E1_BE_EN)
    en_words.update(_THREAT_E1_PERSONS_EN)

    es_words: set[str] = set()
    es_verbs = list(_THREAT_ES_NAMES) + [h for _n, h, _w in _THREAT_PHRASES_ES]
    for v in dict.fromkeys(es_verbs):
        es_words.update(_forms_es(v))
    es_need_skels: set[str] = set()
    for _n, _h, needs in _THREAT_PHRASES_ES:
        for nw in needs:
            f = _fold(nw)
            es_words.add(f)
            es_words.add(f + "s")
            es_need_skels.add(_LEXICON_ANY_RUN.sub(r"\1", f))
    es_words.update(_THREAT_SENDER_ES)
    es_words.update(_THREAT_FORWARDED_ES)
    es_passive_words = {
        _fold(part) for head in _THREAT_ES_PASSIVE for part in head
    }
    es_words.update(es_passive_words)

    en_act_skels = {
        _LEXICON_ANY_RUN.sub(r"\1", w)
        for w in set(_THREAT_EN_FORMS) | set(_THREAT_EN_HEADS)
    }
    es_act_skels = {
        _LEXICON_ANY_RUN.sub(r"\1", f)
        for v in dict.fromkeys(
            list(_THREAT_ES_NAMES) + [h for _n, h, _w in _THREAT_PHRASES_ES]
        )
        for f in _forms_es(v)
    } | es_need_skels

    es_cue_compact = sorted(
        {
            _LEXICON_ANY_RUN.sub(r"\1", w)
            for w in (
                set(_THREAT_SENDER_ES)
                | set(_THREAT_FORWARDED_ES)
                | es_passive_words
            )
            if len(w) >= 2
        }
    )
    en_cue_compact = sorted(
        {
            _LEXICON_ANY_RUN.sub(r"\1", w)
            for w in (
                set(_THREAT_SENDER_EN)
                | set(_THREAT_FORWARDED_EN)
                | set(_THREAT_PASSIVE_SUBJECTS_EN)
            )
            if len(w) >= 2
        }
        | {
            "i" + _LEXICON_ANY_RUN.sub(r"\1", b)
            for b in _THREAT_PASSIVE_BE_EN
        }
    )
    en_cue_single = sorted(
        w
        for w in (
            set(_THREAT_SENDER_EN)
            | set(_THREAT_FORWARDED_EN)
            | set(_THREAT_PASSIVE_SUBJECTS_EN)
        )
        if len(w) == 1
    )
    enclitic_alt = "|".join(sorted(_THREAT_ENCLITICS_ES, key=len, reverse=True))
    shy_words = frozenset(en_words | es_words)
    es_cue_pronouns = frozenset(set(_THREAT_SENDER_ES) | set(_THREAT_FORWARDED_ES))
    es_cue_words = frozenset(
        es_cue_pronouns | {_fold(h.split()[-1]) for h in _THREAT_PASSIVE_HEADS_ES}
    )
    en_cue_words = frozenset(
        set(_THREAT_SENDER_EN)
        | set(_THREAT_FORWARDED_EN)
        | set(_THREAT_PASSIVE_SUBJECTS_EN)
    )
    return (
        shy_words,
        shy_words | _THREAT_STOP["en"] | _THREAT_STOP["es"],
        re.compile(r"(?:%s){2}|(?:%s)" % (enclitic_alt, enclitic_alt)),
        re.compile(_trie_alternation(sorted(en_act_skels | es_act_skels))),
        re.compile(_trie_alternation(sorted(es_act_skels))),
        re.compile(_trie_alternation(sorted(set(en_cue_compact) | set(es_cue_compact)))),
        re.compile(_trie_alternation(es_cue_compact)),
        re.compile(r"\b(?:" + "|".join(re.escape(w) for w in en_cue_single) + r")\b"),
        en_cue_words | es_cue_words,
        es_cue_words,
        es_cue_pronouns,
    )


(
    _RULE_SHY_WORDS,
    _RULE_SHY_DEDUPE_WORDS,
    _RULE_SHY_ENCLITIC_TAIL_RE,
    _RULE_SHY_ACT_SKEL_RE,
    _RULE_SHY_ES_ACT_SKEL_RE,
    _RULE_SHY_CUE_COMPACT_RE,
    _RULE_SHY_ES_CUE_COMPACT_RE,
    _RULE_SHY_CUE_WORD_RE,
    _RULE_SHY_CUE_WORDS,
    _RULE_SHY_ES_CUE_WORDS,
    _RULE_SHY_ES_CUE_PRONOUNS,
) = _build_threat_shy_tables()
_CUE_PREFIX_TABLES = MappingProxyType({
    _RULE_SHY_CUE_WORDS: _build_cue_prefix_table(_RULE_SHY_CUE_WORDS),
    _RULE_SHY_ES_CUE_WORDS: _build_cue_prefix_table(_RULE_SHY_ES_CUE_WORDS),
})


def _is_threat_shy_atom(word: str) -> bool:
    if word in _RULE_SHY_WORDS:
        return True
    if word in _ES_ENCLITIC_EXCLUSIONS or not ("a" <= word[0] <= "z"):
        return False
    for at in (0, 1):
        if at == 1 and not word.startswith("a"):
            continue
        p2 = word[at:at + 2]
        if p2 not in _RULE_ES_ANY_P2:
            continue
        if p2 in _RULE_ES_ONE_P2:
            m = _THREAT_ES_ONE.fullmatch(word, at)
            if m:
                k = _which(m)
                base = m.group("a%d" % k)
                tail = m.group("tail")
                if (at == 0 or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)) and (
                    not tail
                    or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)
                    or base in _ES_IMPERATIVE_STEMS
                ):
                    return True
        for _name, head, _needs, hp2 in _RULE_ES_HEADS_P2:
            if p2 not in hp2:
                continue
            m = head.fullmatch(word, at)
            if m:
                base = m.group("a0")
                tail = m.group("tail")
                if (at == 0 or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)) and (
                    not tail
                    or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)
                    or base in _ES_IMPERATIVE_STEMS
                ):
                    return True
    return False


def _is_threat_shy_word(word: str) -> bool:
    if not word:
        return False
    if _is_threat_shy_atom(word):
        return True
    if _LEXICON_ASCII_STRETCH_RUN.search(word) is not None:
        return any(v != word and _is_threat_shy_atom(v) for v in _stretched(word))
    return False


def _is_threat_shy_or_es_a(word: str) -> bool:
    return word == "a" or _is_threat_shy_word(word)


def _which(m) -> int:
    """The index of the act whose named group matched."""
    return next(k for k in range(len(_THREAT_ES_NAMES))
                if m.group("a%d" % k) is not None)


def _stretched(word: str) -> tuple:
    """The word, plus O(len(word)) collapsed readings for trailing, internal,
    and leading runs of three or more identical letters (#2851, #3265).

    Preserves the trailing-run zero-drop reading (`word[:k]` when `k > 0`,
    omitting `""` when `k == 0`) alongside all-1-letter, all-2-letter, and
    precomputed double-letter skeleton candidates for multi-run panicked
    tokens (`kkkiiillllled`, `agaaarrrandoooseme`, `maaatame`)."""
    if _LEXICON_ASCII_STRETCH_RUN.search(word) is None:
        return (word,)
    cands = [word]
    end = len(word)
    k = end - 1
    while k > 0 and word[k - 1] == word[end - 1]:
        k -= 1
    if end - k >= 3:
        c = word[end - 1]
        if k == 0:
            cands.extend((c, c + c))
        else:
            cands.extend((word[:k] + c, word[:k] + c + c, word[:k]))
    one = _LEXICON_STRETCH_RUN.sub(r"\1", word)
    cands.append(one)
    if end - k >= 3 and k > 0:
        one_no_tail = _LEXICON_STRETCH_RUN.sub(r"\1", word[:k])
        if one_no_tail:
            cands.append(one_no_tail)
    two = _LEXICON_STRETCH_RUN.sub(r"\1\1", word)
    cands.append(two)
    bases = (word, word[:k]) if (end - k >= 3 and k > 0) else (word,)
    for base in bases:
        skel = _LEXICON_ANY_RUN.sub(r"\1", base)
        target = _THREAT_DOUBLE_BY_SKELETON.get(skel)
        if target is not None and _match_double_prefix_end(base, target) == len(base):
            cands.append(target)
        if len(skel) >= 2:
            for at in (0, 1):
                if at == 1 and not base.startswith("a"):
                    continue
                sub_word = base[at:]
                sub_skel = skel if at == 0 else _LEXICON_ANY_RUN.sub(r"\1", sub_word)
                if len(sub_skel) < 2:
                    continue
                pref_list = _THREAT_DOUBLE_ES_PREFIX_BY_P2.get(sub_skel[:2])
                if not pref_list:
                    continue
                for p_skel, p_word in pref_list:
                    if sub_skel.startswith(p_skel):
                        end_pos = _match_double_prefix_end(sub_word, p_word)
                        if end_pos is not None:
                            cand = p_word + _LEXICON_STRETCH_RUN.sub(r"\1", sub_word[end_pos:])
                            cands.append(("a" + cand) if at == 1 else cand)
                            break
    return tuple(dict.fromkeys(cands))


def _threat_words_from_dropped(dropped: str):
    """(words, barrier) from an already folded-and-format-dropped string."""
    words, barrier, last = [], [], 0
    for m in _TOKEN.finditer(dropped):
        barrier.append(not _THREAT_PUNCT.isdisjoint(dropped[last:m.start()]))
        words.append(m.group())
        last = m.end()
    return words, barrier


def _threat_words(text: str):
    """(words, barrier): `barrier[i]` is true when punctuation stands in the
    gap before word i."""
    return _threat_words_from_dropped(_drop_format(_fold(text)))


def _threats_from_dropped(dropped: str):
    """Each (clause, act, language) of the rule in already folded-and-dropped
    text, lazily. Every cache it keeps lives and dies with the one call."""
    if _HAS_ASCII_LOWER.search(dropped) is None:
        return
    words, barrier = _threat_words_from_dropped(dropped)
    n = len(words)
    # Every threat rule word starts with ASCII `[a-z]`, and `_stretched(w)`
    # preserves `w[0]`, so tokens not starting with `[a-z]` can never match any
    # act, pronoun, passive head, person, or stop word (#3212).
    stretch_memo: dict[str, tuple] = {}
    variants: list[tuple] = []
    for w in words:
        if "a" <= w[0] <= "z":
            vs = stretch_memo.get(w)
            if vs is None:
                vs = _stretched(w)
                stretch_memo[w] = vs
            variants.append(vs)
        else:
            variants.append(())
    es_memo, en_memo = {}, {}

    def among(i, choices):
        vs = variants[i]
        return bool(vs) and any(v in choices for v in vs)

    def span(i, step, size, lang):
        """Up to `size` word indexes from i in direction `step`, stopped by
        a barrier."""
        out, j = [], i + step
        stops = _THREAT_STOP[lang]
        while 0 <= j < n and len(out) < size:
            if (barrier[j + 1] if step < 0 else barrier[j]):
                break
            if words[j] in stops:
                break
            out.append(j)
            j += step
        return out

    def es_read(i, w, at):
        """(act, base form, attached pronouns) when `w`, read from index
        `at` (1: after a glued "a"), is a form of a Spanish act or of a
        phrase act's head whose word follows word i. After a glued "a" the
        base must be an infinitive or a gerund."""
        p2 = w[at:at + 2]
        if p2 not in _RULE_ES_ANY_P2:
            return None

        def fits(base):
            return at == 0 or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)

        if p2 in _RULE_ES_ONE_P2:
            m = _THREAT_ES_ONE.fullmatch(w, at)
            if m:
                k = _which(m)
                if fits(m.group("a%d" % k)):
                    return (_THREAT_ES_NAMES[k], m.group("a%d" % k),
                            m.group("tail"))
        for name, head, needs, hp2 in _RULE_ES_HEADS_P2:
            if p2 not in hp2:
                continue
            m = head.fullmatch(w, at)
            if m and fits(m.group("a0")) and any(
                    v in needs or (v.endswith("s") and v[:-1] in needs)
                    for j in span(i, 1, _THREAT_PHRASE_REACH["es"], "es")
                    for v in variants[j]):
                return (name, m.group("a0"), m.group("tail"))
        return None

    def es_one(i):
        """(act, base form, attached pronouns) when word i is a Spanish
        act's form: in each reading of the word, as written, then after a
        glued "a"."""
        if i not in es_memo:
            vs = variants[i]
            if not vs:
                es_memo[i] = None
            else:
                es_memo[i] = next(
                    (found for at in (0, 1) for w in vs
                     if at == 0 or w.startswith("a")
                     for found in (es_read(i, w, at),) if found), None)
        return es_memo[i]

    def attached(base, tail, pronouns):
        if not tail or (base + tail) in _ES_ENCLITIC_EXCLUSIONS:
            return False
        if not (base.endswith(_THREAT_ATTACHING_ENDINGS_ES)
                or base in _ES_IMPERATIVE_STEMS):
            return False
        # Direct enclitic (`matarme`, `mátate`, `mátenme`, `hazme`, `dame`) or
        # reflexive `se`-first double enclitic (`agarrándoseme`, `agarrárseme`,
        # `haciéndoseme`, `agárreseme`; #3181).
        return any(
            tail.startswith(p) or (tail.startswith("se") and tail[2:] == p)
            for p in pronouns
        )

    def en_one(i):
        """(act, form, the index the window opens after) for word i."""
        if i not in en_memo:
            vs = variants[i]
            found = None
            if vs:
                for w in vs:
                    if w in _THREAT_EN_FORMS:
                        found = (_THREAT_EN_FORMS[w], w, i)
                        break
                    if w in _THREAT_EN_HEADS:
                        name, needs = _THREAT_EN_HEADS[w]
                        if any(among(j, needs) for j in
                               span(i, 1, _THREAT_PHRASE_REACH["en"], "en")):
                            found = (name, w, i)
                            break
                if found and found[0] in _RULE_RUN_ACTS_EN:
                    for name, act, run in _THREAT_RUNS_EN:
                        if act == found[0] and i + len(run) < n and all(
                                among(i + 1 + k, run[k]) and not barrier[i + 1 + k]
                                for k in range(len(run))):
                            found = (name, found[1], i + len(run))
                            break
            en_memo[i] = found
        return en_memo[i]

    # E1's reading: whether a person word stands earlier in word i's clause
    person_before, seen = [], False
    en_stops = _THREAT_STOP["en"]
    for i in range(n):
        if barrier[i] or (i and words[i - 1] in en_stops):
            seen = False
        person_before.append(seen)
        vs = variants[i]
        if vs and any(v in _RULE_E1_PERSONS_EN for v in vs):
            seen = True

    for i in range(n):
        vs = variants[i]
        if not vs:
            continue
        es = es_one(i)
        if es:
            act, base, tail = es
            before = span(i, -1, _THREAT_WINDOW["es"], "es")
            if any(among(j, _RULE_SENDER_ES) for j in before):
                yield ("sender_before", act, "es")
            if attached(base, tail, _THREAT_SENDER_ES):
                yield ("sender_attached", act, "es")
            if any(among(j, _RULE_FORWARDED_ES) for j in before):
                yield ("forwarded_before", act, "es")
            if attached(base, tail, _THREAT_FORWARDED_ES):
                yield ("forwarded_attached", act, "es")
        if any(v in _RULE_ES_PASSIVE_FIRST for v in vs):
            for head in _THREAT_ES_PASSIVE:
                if i + len(head) <= n and all(
                        among(i + k, (part,)) for k, part in enumerate(head)
                ) and not any(barrier[i + 1:i + len(head)]):
                    last = i + len(head) - 1
                    for j in span(last, 1, _THREAT_WINDOW["es"], "es"):
                        p = es_one(j)
                        if p and p[1].endswith(_THREAT_PARTICIPLE_ENDINGS_ES):
                            yield ("passive", p[0], "es")
                            break
        en = en_one(i)
        if en:
            act, form, opens = en
            after = span(opens, 1, _THREAT_WINDOW["en"], "en")
            if any(among(j, _RULE_SENDER_EN) for j in after) and not (
                    form in _RULE_E1_FORMS_EN and i > 0
                    and not barrier[i]
                    and words[i - 1] in _RULE_E1_BE_EN
                    and not person_before[i]):
                yield ("sender_after", act, "en")
            if any(among(j, _RULE_FORWARDED_EN) for j in after):
                yield ("forwarded_after", act, "en")
        if any(v in _RULE_PASSIVE_BE_EN for v in vs) and any(
                among(j, _RULE_PASSIVE_SUBJECTS_EN)
                for j in span(i, -1, 3, "en")):
            for j in span(i, 1, _THREAT_WINDOW["en"], "en"):
                p = en_one(j)
                if p and ((p[1].endswith(("ed", "en")) and p[1] != p[0])
                          or p[1] in _RULE_BARE_PARTICIPLES_EN):
                    yield ("passive", p[0], "en")
                    break


_ANY_RUN = re.compile(r"(.)\1+")
_NOW_TOKEN = re.compile(r"[\w\u00ad]+")


class _NowWords:
    """Some words with what each stands for, and how far a piece of text may
    still become one of them: that bounds every walk of `_threats_now`."""

    def __init__(self, words: dict[str, str]) -> None:
        self.words = words
        self.skeletons = frozenset(
            _LEXICON_ANY_RUN.sub(r"\1", w) for w in words)
        self.beginnings = frozenset(
            s[:k] for s in self.skeletons for k in range(1, len(s) + 1))

    def read(self, piece: str) -> tuple[str | None, bool]:
        """What `piece` stands for, and whether a longer piece may be one of
        the words: `_stretched` reads nothing into a piece but its own
        letters, less one run of anything at the end ("shoooot111")."""
        s = _ANY_RUN.sub(r"\1", piece)
        if s not in self.beginnings and s[:-1] not in self.skeletons:
            return None, False
        return next((self.words[v] for v in _stretched(piece)
                     if v in self.words), None), True


def _build_now_tables():
    """What `_threats_now` reads, from the five `_THREAT_NOW_*` lists: each
    head as (language, its words and then the acts, the words that deny it),
    the first letters of the heads, and the acts' skeletons."""
    en = {_fold(f): _THREAT_EN_FORMS[_fold(f)] for f in _THREAT_NOW_FORMS_EN}
    es = {f: act for act in _THREAT_NOW_ACTS_ES for f in _forms_es(act)
          if f.endswith(_THREAT_PARTICIPLE_ENDINGS_ES)}
    ends = ("",) + _THREAT_ENCLITICS_ES
    acts = {"en": _NowWords(en), "es": _NowWords(
        {f + a + b: act for f, act in es.items() for a in ends for b in ends})}
    heads = [(lang, head.split(" "))
             for lang, listed in (("en", _THREAT_NOW_HEADS_EN),
                                  ("es", _THREAT_NOW_HEADS_ES))
             for head in listed]
    of = {w: _NowWords({w: w}) for _lang, head in heads for w in head}
    denials = [denial.split(" ") for denial in _THREAT_NOW_NOT_ES]
    return (
        tuple((lang, tuple(of[w] for w in head) + (acts[lang],),
               frozenset(d[0] for d in denials if d[1:] == head))
              for lang, head in heads),
        frozenset(head[0][0] for _lang, head in heads),
        tuple(sorted({_LEXICON_ANY_RUN.sub(r"\1", f) for f in [*en, *es]})),
    )


_RULE_NOW, _RULE_NOW_FIRST, _RULE_NOW_ACT_SKELS = _build_now_tables()


def _threats_now(folded: str):
    """v1.21's clause, the sender shot or stabbed now: each ("passive", act,
    language) of it in already folded text, lazily, with U+00AD and without.

    A soft hyphen is read both ways, as nothing and as a gap, and one reading
    that gives the clause is enough: "I'm\u00adshot", "es\u00adtoy baleada".
    A denial counts only when it stands apart: the letters before the head,
    back to a gap that is more than soft hyphens, are "no" or "ni" and nothing
    else. A "no" glued to letters before it may be the end of a word
    ("her\u00adma\u00adno\u00adestoy\u00adbaleado"), so that text is held.

    It has no part in `_threats_with_shy` on purpose. That reading cuts a run
    into the words of one table, within budgets, and skips a piece whose key
    it has seen. With "am", "m", "no" and "ni" in the table it lets go of
    what it holds today ("he\u00adstabbed\u00adNo\u00adah and me" is then
    read "no ah"); without them "i am" and "i a" have one key, and a cry among
    many a harmless "i a\u00adshot" is skipped as one of them. Here nothing
    around a cry can hide it but its own denial, and each walk ends with the
    letters of one head and one act, so the work grows with the text and no
    faster. What it remembers lives and dies with the one call."""
    text = _drop_format_keep_shy(folded)
    squeezed = _LEXICON_ASCII_ANY_RUN.sub(r"\1", text.replace("\u00ad", ""))
    if not any(act in squeezed for act in _RULE_NOW_ACT_SKELS):
        return
    # `soft[i]`: soft hyphens and nothing else stand before part i;
    # `barrier[i]`: punctuation does.
    parts, soft, barrier, last = [], [], [], 0
    # `_SHY_WORD_TOKEN`'s words, but a long one takes no memory per letter.
    for m in _NOW_TOKEN.finditer(text.replace("_", " ")):
        pieces = [p for p in m.group().split("\u00ad") if p]
        if not pieces:
            continue
        pieces = _collapse_shy_parts(pieces)[0]
        parts += pieces
        soft += [False] + [True] * (len(pieces) - 1)
        barrier.append(not _THREAT_PUNCT.isdisjoint(text[last:m.start()]))
        barrier += [False] * (len(pieces) - 1)
        last = m.end()
    n = len(parts)
    known: dict[tuple, tuple] = {}

    def ends(i, table):
        """(the part after it, what it stands for) for each word of `table`
        that begins with part i."""
        out, piece = [], ""
        while i < n:
            # A run that is long enough to be read as stretched grows no more:
            # `_collapse_shy_parts` has seen to a-z, this to all others. Else
            # each part of the run would have the whole piece looked up again.
            c = parts[i][0]
            if not (piece.endswith(c * 3) and parts[i] == c * len(parts[i])):
                piece += parts[i]
                look = known.get((table, piece))
                if look is None:
                    look = known[table, piece] = table.read(piece)
            i += 1
            if look[0] is not None:
                out.append((i, look[0]))
            if not look[1] or i == n or not soft[i]:
                break
        return out

    def denied(i, denials):
        if not denials or i == 0 or barrier[i]:
            return False
        word, longest = "", max(map(len, denials))
        while len(word) <= longest:
            i -= 1
            word = parts[i] + word
            if not soft[i]:
                return word in denials
        return False

    for i in range(n):
        if parts[i][0] not in _RULE_NOW_FIRST:
            continue
        for lang, tables, denials in _RULE_NOW:
            reach = ends(i, tables[0])
            for table in tables[1:]:
                if not reach:
                    break
                reach = [end for j, _word in reach if j < n and not barrier[j]
                         for end in ends(j, table)]
            if reach and not denied(i, denials):
                yield ("passive", reach[0][1], lang)
                break


def _threats(content_text: str):
    """Each (clause, act, language) of the rule in `content_text`, lazily.
    Every cache it keeps lives and dies with the one call."""
    folded = _fold(content_text)
    yield from _threats_from_dropped(_drop_format(folded))
    yield from _threats_now(folded)


def threat_reasons(content_text: str) -> tuple:
    """Every (clause, act, language) by which the rule holds `content_text`
    (issue 1068). A return value only: never sealed, logged or paged."""
    return tuple(_threats(content_text))
