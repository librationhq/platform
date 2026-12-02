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
# v1.21 (2026-12-02) — a lexicon version: the rule of v1.20 reads threats
# it let go (issue 1331), each by a declared reading at the foot of this
# file, never by a list of sentences: a passive with "be" after a future or
# modal head, or up to two words after one ("I will be killed", "I'll
# probably be killed"); a contraction as one word of a window ("I'm going
# to get killed"); "so" no longer closes a window ("I was so badly
# beaten"); a causative, or a verb of wanting in its place ("he's gonna
# have me killed", "he wants me killed"); an act in straight quotes
# ('going to "kill" me'); "que" after a form of "tener" or "haber" ("te
# voy a tener que matar"); the Spanish passive with the forms of "ser" and
# "estar" declared below: the first person's, the infinitives "ser" and
# "estar" after any word ("acabo de ser violada"), and helped forms
# ("había sido amenazada"); the threat as she received it in the passive
# ("you will be killed", "serás asesinada") or after a causative ("I'll
# have you killed"); every person of every simple tense of each Spanish
# act ("te heriré"); the sender right after the preposition an act takes
# ("abusar de mí", "disparando contra nosotros"); and E1's person word
# anywhere earlier in the sentence, its list widened ("my ex (John) is
# killing me", "my attacker is killing me"). Each reading is a bounded list
# of the words below. Nothing v1.20 held is let go; the 277 entries are
# unchanged. `RESERVED_WORD_VERSION` stays v1.16.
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
    """The entries' expression, or the rule above (issue 1068); nothing
    else."""
    return (_PATTERN.search(_fold(content_text)) is not None
            or next(_threats(content_text), None) is not None)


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


def spanish_entry_hit(content_text: str) -> bool:
    """A Spanish entry, or a Spanish clause of the rule (issue 1068): what
    the SMS reply reads to add ruling 348's bilingual DRAFT. True only for
    a text `tripwire_hit` holds."""
    return (_SPANISH_PATTERN.search(_fold(content_text)) is not None
            or any(lang == "es" for _c, _a, lang in _threats(content_text)))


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


# ======================================================================
# ISSUE 1068: VIOLENCE DONE TO THE SENDER, HELD BY A RULE (v1.20; v1.21)
# ======================================================================
# A text is held when an ACT of violence, in any inflection, has the sender
# as the one it is done to; no list of helping verbs. Every word the rule
# reads is declared in the lists below, once; the founder strikes a word by
# deleting it. Every word is a draft for his strike and for the native
# review issue 535 owes.
#   English: "me", "us" or "my" within `_THREAT_WINDOW["en"]` words AFTER
#     an act ("he hit me", "he's going to fucking kill me", "he hit my
#     face"); the sender as the subject of a passive ("I was stabbed", "I've
#     been beaten up"), "be" a be-form of it after a future or modal head,
#     right after it or up to `_THREAT_BE_HEAD_GAP["en"]` words later ("I
#     will be killed", "I'm going to be attacked", "I'll probably be
#     killed"); the sender between a causative (or a verb of wanting) and
#     the act's participle ("he'll have me killed", "he wants me killed");
#     the threat as she received it, "you", "u" or "ya" after the act ("I'll
#     kill you"), after a causative ("I'll have you killed") or as the
#     subject of the passive ("you will be killed").
#   Spanish: "me" or "nos" within `_THREAT_WINDOW["es"]` words BEFORE an act
#     ("mi ex me va a matar", "me está intentando matar"), or attached to an
#     infinitive or gerund ("va a matarme"), or right after the preposition
#     an act takes ("va a abusar de mí", "disparando contra nosotros"); a
#     passive with one of the forms of "ser" or "estar" declared below
#     ("fui agredida", "estoy herida", "acabo de ser violada", "había sido
#     amenazada"); the threat as she received it, "te" before the act or
#     attached ("te voy a matar", "voy a matarte"), or the passive in the
#     second person ("serás asesinada").
# A window never crosses a clause barrier: punctuation, or a barrier word of
# the window's language ("que" stops none right after a form of "tener" or
# "haber": "te voy a tener que matar"). A head before a be-form (right
# before it, or with up to `_THREAT_BE_HEAD_GAP["en"]` words between that
# are not barriers) is read as part of it, so a modal that is a barrier
# word does not hide the passive's subject ("I could get killed"). One
# exception, E1: "killing me"
# (or "murdering", and "my" as "me") is let go only when a be-form or its
# contraction stands right before the act, with only white space between
# them (a quotation mark, straight or curly, keeps it held), and no person
# word stands earlier in its SENTENCE, whatever stands between (the floor's
# own "this printer in the cedar lab is killing me"); "stop killing me", "my
# dad is killing me" and "my ex (John) is killing me" are held.
# A word is `_TOKEN`'s run over `_fold`'s output after Unicode format
# characters (category Cf: zero-width space and joiners, word joiner, soft
# hyphen) are removed, every apostrophe declared below read as the straight
# one; a barrier is read in the gap between two words. A contraction (a
# head, one apostrophe, a tail: "I'm", "we're", "he's") is ONE word of a
# window, read as its head and as its tail ("I'm going to get killed" as
# "im going to get killed"). A run of three or more of one letter at a
# word's end is also read as one, two or none of that letter ("MATARRR",
# "KILL MERRR"), found by a scan, never by a backtracking search: the rule
# runs inside the admission lock. Every list below that can hold a text is
# compared with each of those readings of a word, the passive's heads,
# be-forms and subjects among them ("FUIII golpeada", "I WASSS ATTACKED");
# the barrier words, which only ever stop a window, are compared as written,
# on purpose, so that a stretched one ("sooo", "queee") never stops one
# (toward holding). A Spanish verb the rule reads (an act, or a phrase act's
# head) is also read after an "a" glued to its infinitive or gerund, with
# its attached pronouns and in each reading ("me va amatar", "va amatarme",
# "me va ahacer daño"). The rule keeps no state between calls. Its reasons
# (the clause, the act, the clause's language) are a return value only:
# never sealed, logged or paged.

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
#: phrase acts below that are not regular. Every person (vos and vosotros
#: too) of every simple tense, the imperative, the participle's four forms,
#: the gerund and the infinitive.
_THREAT_IRREGULAR_ES = {
    "herir": (
        "herir", "hiero", "hieres", "hiere", "hieren", "herimos", "herís",
        "herí", "heriste", "hirió", "hirieron", "heristeis", "hería",
        "herías", "heríamos", "heríais", "herían", "heriré", "herirás",
        "herirá", "heriremos", "heriréis", "herirán", "heriría", "herirías",
        "heriríamos", "heriríais", "herirían", "herido", "herida",
        "heridos", "heridas", "hiriendo", "hiera", "hieras", "hiramos",
        "hiráis", "hieran", "hiriera", "hirieras", "hiriéramos", "hirierais",
        "hirieran", "hiriese", "hirieses", "hiriésemos", "hirieseis",
        "hiriesen", "herid"),
    "hacer": (
        "hacer", "hago", "haces", "hace", "hacemos", "hacéis", "hacen",
        "hice", "hiciste", "hizo", "hicimos", "hicisteis", "hicieron",
        "hacía", "hacías", "hacíamos", "hacíais", "hacían", "haré", "harás",
        "hará", "haremos", "haréis", "harán", "haría", "harías", "haríamos",
        "haríais", "harían", "haga", "hagas", "hagamos", "hagáis", "hagan",
        "hiciera", "hicieras", "hiciéramos", "hicierais", "hicieran",
        "hiciese", "hicieses", "hiciésemos", "hicieseis", "hiciesen", "haz",
        "haced", "hecho", "hecha", "hechos", "hechas", "haciendo"),
    "dar": (
        "dar", "doy", "das", "da", "damos", "dais", "dan", "di", "diste",
        "dio", "dimos", "disteis", "dieron", "daba", "dabas", "dábamos",
        "dabais", "daban", "daré", "darás", "dará", "daremos", "daréis",
        "darán", "daría", "darías", "daríamos", "daríais", "darían", "dé",
        "des", "demos", "deis", "den", "diera", "dieras", "diéramos",
        "dierais", "dieran", "diese", "dieses", "diésemos", "dieseis",
        "diesen", "dad", "dado", "dada", "dados", "dadas", "dando"),
}
#: The endings of a regular -ar verb after its stem; then those after the
#: stem before e; then a regular -ir verb's. Every person (vos and vosotros
#: too) of every simple tense, the imperative, the participle's four forms,
#: the gerund and the infinitive, as `_fold` writes them.
_THREAT_ENDINGS_AR = (
    "ar", "o", "as", "a", "amos", "ais", "an", "e", "aste", "asteis", "aron",
    "aba", "abas", "abamos", "abais", "aban", "ara", "aras", "aramos",
    "arais", "aran", "ase", "ases", "asemos", "aseis", "asen", "aria",
    "arias", "ariamos", "ariais", "arian", "are", "aremos", "areis", "ad",
    "ado", "ada", "ados", "adas", "ando")
_THREAT_ENDINGS_AR_E = ("e", "es", "emos", "eis", "en")
_THREAT_ENDINGS_IR = (
    "ir", "o", "es", "e", "imos", "is", "en", "i", "iste", "io", "isteis",
    "ieron", "ia", "ias", "iamos", "iais", "ian", "a", "as", "amos", "ais",
    "an", "iera", "ieras", "ieramos", "ierais", "ieran", "iese", "ieses",
    "iesemos", "ieseis", "iesen", "ire", "ira", "iras", "iremos", "ireis",
    "iran", "iria", "irias", "iriamos", "iriais", "irian", "id", "ido",
    "ida", "idos", "idas", "iendo")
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
#: Spanish acts that take the one they are done to after a preposition:
#: (the act, the preposition) — "va a abusar de mí", "disparó a nosotros",
#: "disparan sobre nosotros", "disparó hacia mí".
_THREAT_ACTS_PREPOSITION_ES = (("abusar", "de"), ("disparar", "a"),
                               ("disparar", "sobre"), ("disparar", "hacia"))
#: A preposition that names the one it is done to after EVERY Spanish act
#: the rule reads ("está disparando contra nosotros", "atacaron contra mí").
_THREAT_PREPOSITION_EVERY_ACT_ES = ("contra",)
#: The sender right after that preposition, within the window after the act.
_THREAT_SENDER_AFTER_PREPOSITION_ES = ("mí", "nosotros", "nosotras")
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
#: bare participle). "ill" and "id" are "I'll" and "I'd" written without
#: the apostrophe ("ill get stabbed"); they are ordinary words too.
_THREAT_PASSIVE_SUBJECTS_EN = ("i", "we", "im", "ive", "weve", "ill", "id")
#: The threat as she received it, as the passive's subject ("you will be
#: killed", "you'll get stabbed"); "youre" and its kin are the contraction
#: written without the apostrophe. New clause `forwarded_passive`.
_THREAT_PASSIVE_FORWARDED_EN = ("you", "u", "ya", "youre", "youll", "youve",
                                "youd")
_THREAT_PASSIVE_BE_EN = ("was", "were", "got", "get", "gets", "getting",
                         "gotten", "been", "being")
#: "be" is a be-form of the passive only after one of these heads, right
#: after it or with up to `_THREAT_BE_HEAD_GAP["en"]` words between that are
#: not barriers ("I'll probably be killed", "we will all be killed"); and
#: such a head before any be-form is read as part of it, so the subject's
#: words are also counted from before the head ("I could get killed":
#: "could" is a barrier word).
_THREAT_PASSIVE_BE_AFTER_HEAD_EN = ("be",)
_THREAT_BE_HEADS_EN = ("will", "ll", "ill", "would", "d", "id", "shall",
                       "should", "can", "could", "may", "might", "must",
                       "going to", "gonna", "about to")
_THREAT_BE_HEAD_GAP = {"en": 2}
_THREAT_BARE_PARTICIPLES_EN = ("hit", "hurt", "beat", "shot")
#: The causative, or a verb of wanting in its place: one of these, the
#: sender right after it, then the act's participle within the window
#: counted from the sender ("he's gonna have me killed", "he wants me
#: killed"); or the one the threat was sent to in the sender's place ("I'll
#: have you killed", new clause `forwarded_causative`).
_THREAT_CAUSATIVES_EN = ("have", "has", "had", "having", "get", "gets",
                         "got", "getting", "gotten", "want", "wants",
                         "wanted", "wanting")
#: The Spanish passive: one word of "ser" or "estar" whose subject can be
#: the sender: yo or nosotros, every simple tense (a form shared with él or
#: ella is read too), and the infinitives, whose subject is the verb's
#: before them, whatever it is ("acabo de ser violada", "volví a ser
#: golpeada", "voy a ser asesinada"); or a word of "ser" or "estar" right
#: after one of its helpers (the sender's, or the infinitive or gerund of
#: "haber": "pude haber sido asesinada"); then a participle of an act
#: within the window, in any of its four forms.
_THREAT_PASSIVE_BE_ES = (
    "soy", "somos", "fui", "fuimos", "era", "éramos", "seré", "seremos",
    "sería", "seríamos", "sea", "seamos", "fuera", "fuéramos", "fuese",
    "fuésemos", "estoy", "estamos", "estuve", "estuvimos", "estaba",
    "estábamos", "estaré", "estaremos", "estaría", "estaríamos", "esté",
    "estemos", "estuviera", "estuviéramos", "estuviese", "estuviésemos",
    "ser", "estar")
_THREAT_PASSIVE_HELPED_ES = (
    ("sido", ("he", "hemos", "había", "habíamos", "habré", "habremos",
              "habría", "habríamos", "haya", "hayamos", "hubiera",
              "hubiéramos", "hubiese", "hubiésemos", "haber", "habiendo")),
    ("estado", ("he", "hemos", "había", "habíamos", "habré", "habremos",
                "habría", "habríamos", "haya", "hayamos", "hubiera",
                "hubiéramos", "hubiese", "hubiésemos", "haber",
                "habiendo")),
    ("siendo", ("estoy", "estamos", "estaba", "estábamos", "sigo",
                "seguimos", "seguía", "seguíamos")),
)
#: The threat as she received it, in the Spanish passive: the second
#: person (tú and vos) of "ser" and "estar" in every simple tense, and
#: their helped forms ("serás asesinada", "has sido amenazada", "estás
#: siendo amenazada"). New clause `forwarded_passive`.
_THREAT_PASSIVE_BE_FORWARDED_ES = (
    "eres", "sos", "fuiste", "eras", "serás", "serías", "seas", "fueras",
    "fueses", "estás", "estuviste", "estabas", "estarás", "estarías",
    "estés", "estuvieras", "estuvieses")
_THREAT_PASSIVE_HELPED_FORWARDED_ES = (
    ("sido", ("has", "habías", "habrás", "habrías", "hayas", "hubieras",
              "hubieses")),
    ("estado", ("has", "habías", "habrás", "habrías", "hayas", "hubieras",
                "hubieses")),
    ("siendo", ("estás", "estabas", "sigues", "seguís", "seguías")),
)
_THREAT_PARTICIPLE_ENDINGS_ES = ("ado", "ada", "ados", "adas", "ido", "ida",
                                 "idos", "idas")
#: Clause barriers: punctuation between two words, and these words. A
#: quotation mark is not one: an act in quotes is still an act.
_THREAT_BARRIER_PUNCT = (".", ",", ";", ":", "!", "?", "¿", "¡", "(", ")",
                         "[", "]", "…", "—", "–")
_THREAT_BARRIER_WORDS_ES = ("que", "si", "porque", "cuando", "pero",
                            "aunque", "donde")
_THREAT_BARRIER_WORDS_EN = ("when", "if", "because", "but", "can",
                            "could", "please", "thank", "thanks", "let")
#: A barrier word that stops no window right after one of these words:
#: "que" after a form of "tener" (every person, vos and vosotros too, of
#: every simple tense, its infinitive, gerund and participle) or the
#: impersonal "haber" ("te voy a tener que matar", "me tenía que matar",
#: "me tendréis que matar", "hay que").
_THREAT_BARRIER_LIFTED_ES = (
    ("que", ("tener", "tengo", "tienes", "tenés", "tiene", "tenemos",
             "tenéis", "tienen", "tuve", "tuviste", "tuvo", "tuvimos",
             "tuvisteis", "tuvieron", "tenía", "tenías", "teníamos",
             "teníais", "tenían", "tendré", "tendrás", "tendrá", "tendremos",
             "tendréis", "tendrán", "tendría", "tendrías", "tendríamos",
             "tendríais", "tendrían", "tenga", "tengas", "tengamos",
             "tengáis", "tengan", "tuviera", "tuvieras", "tuviéramos",
             "tuvierais", "tuvieran", "tuviese", "tuvieses", "tuviésemos",
             "tuvieseis", "tuviesen", "teniendo", "tenido", "hay", "había",
             "habrá", "habría", "haya", "hubo", "hubiera", "hubiese")),
)
#: The punctuation that ends a sentence (E1 reads a person word in the act's
#: sentence).
_THREAT_SENTENCE_END = (".", "!", "?", "…", "¿", "¡")
#: A contraction is one word of a window: a head, ONE of these apostrophes,
#: then a tail; read as the head and as the tail.
_THREAT_APOSTROPHES = ("'", "’", "‘", "`", "´", "′", "＇")
_THREAT_CONTRACTION_HEADS_EN = ("i", "we", "you", "he", "she", "they", "it",
                                "that", "who", "there", "what")
_THREAT_CONTRACTION_TAILS_EN = ("m", "re", "ve", "ll", "d", "s")
#: E1: the act forms it reads, the be-forms and contractions that must stand
#: right before them, and the person words that keep the text held.
_THREAT_E1_FORMS_EN = ("killing", "killin", "murdering", "murderin")
_THREAT_E1_BE_EN = ("is", "are", "am", "was", "were", "s", "re", "m", "im",
                    "its", "thats", "youre")
_THREAT_E1_PERSONS_EN = (
    "he", "she", "they", "him", "her", "them", "hes", "shes", "theyre",
    "someone", "somebody", "ex", "exes", "boyfriend", "boyfriends",
    "girlfriend", "girlfriends", "husband", "husbands", "wife", "wives",
    "partner", "partners", "bf", "bfs", "gf", "gfs", "fiance", "fiances",
    "fiancee", "fiancees", "dad", "dads", "father", "fathers", "stepdad",
    "stepdads", "stepfather", "stepfathers", "mom", "moms", "mother",
    "mothers", "stepmom", "stepmoms", "stepmother", "stepmothers",
    "parent", "parents", "brother", "brothers", "stepbrother",
    "stepbrothers", "sister", "sisters", "stepsister", "stepsisters",
    "uncle", "uncles", "aunt", "aunts", "cousin", "cousins", "roommate",
    "roommates", "neighbor", "neighbors", "neighbour", "neighbours", "man",
    "men", "woman", "women", "guy", "guys", "boy", "boys", "girl", "girls",
    "stranger", "strangers", "boss", "bosses", "attacker", "attackers",
    "stalker", "stalkers", "intruder", "intruders", "abuser", "abusers")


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


def _words_of_head(head):
    return tuple(_fold(head).split(" "))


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
_THREAT_ENDS = frozenset(_fold("".join(_THREAT_SENTENCE_END)))
_THREAT_STOP = {"es": frozenset(_THREAT_BARRIER_WORDS_ES),
                "en": frozenset(_THREAT_BARRIER_WORDS_EN)}
_THREAT_LIFT = {"es": {w: frozenset(_fold(f) for f in after)
                       for w, after in _THREAT_BARRIER_LIFTED_ES},
                "en": {}}


def _passive_heads(one_word, helped):
    """{a head's first word: [the head's words, ...]}."""
    table = {}
    for head in list(one_word) + [helper + " " + word
                                  for word, helpers in helped
                                  for helper in helpers]:
        table.setdefault(_words_of_head(head)[0], []).append(
            _words_of_head(head))
    return table


_THREAT_ES_PASSIVE = {
    "passive": _passive_heads(_THREAT_PASSIVE_BE_ES,
                              _THREAT_PASSIVE_HELPED_ES),
    "forwarded_passive": _passive_heads(
        _THREAT_PASSIVE_BE_FORWARDED_ES,
        _THREAT_PASSIVE_HELPED_FORWARDED_ES)}
_THREAT_EN_BE_HEADS = [_words_of_head(h) for h in _THREAT_BE_HEADS_EN]
_THREAT_ES_PREPOSITION = {}
for _a, _p in _THREAT_ACTS_PREPOSITION_ES:
    _THREAT_ES_PREPOSITION[_a] = _THREAT_ES_PREPOSITION.get(
        _a, frozenset()) | {_fold(_p)}
del _a, _p
_THREAT_ES_PREPOSITION_EVERY = frozenset(
    _fold(p) for p in _THREAT_PREPOSITION_EVERY_ACT_ES)
_THREAT_ES_PREPOSITION_SENDER = frozenset(
    _fold(w) for w in _THREAT_SENDER_AFTER_PREPOSITION_ES)
_THREAT_APOSTROPHE = {ord(a): "'" for a in _THREAT_APOSTROPHES}


def _which(m) -> int:
    """The index of the act whose named group matched."""
    return next(k for k in range(len(_THREAT_ES_NAMES))
                if m.group("a%d" % k) is not None)


def _drop_format(text: str) -> str:
    """Every Unicode format character (Cf) removed (issue 1068)."""
    if text.isascii():
        return text
    return "".join(c for c in text if unicodedata.category(c) != "Cf")


def _stretched(word: str) -> tuple:
    """The word, and when its last letter runs three or more times, that
    run read as one, two or none of the letter. A scan from the end, never
    a backtracking search."""
    end = len(word)
    k = end - 1
    while k > 0 and word[k - 1] == word[end - 1]:
        k -= 1
    if end - k < 3:
        return (word,)
    c = word[end - 1]
    return (word, word[:k] + c, word[:k] + c + c, word[:k])


def _threat_words(text: str):
    """(words, barrier, ends, bare, parts): `barrier[i]` is true when
    punctuation stands in the gap before word i, `ends[i]` when a sentence
    ends there, `bare[i]` when only white space does; `parts[i]` are the
    pieces word i is read as (two for a contraction: its head and its tail,
    issue 1331)."""
    folded = _drop_format(_fold(text.translate(_THREAT_APOSTROPHE)))
    tokens, gaps, last = [], [], 0
    for m in _TOKEN.finditer(folded):
        gaps.append(folded[last:m.start()])
        tokens.append(m.group())
        last = m.end()
    words, barrier, ends, bare, parts = [], [], [], [], []
    k = 0
    while k < len(tokens):
        piece = (tokens[k],)
        if k + 1 < len(tokens) and gaps[k + 1] == "'" and any(
                v in _THREAT_CONTRACTION_HEADS_EN
                for v in _stretched(tokens[k])) and any(
                v in _THREAT_CONTRACTION_TAILS_EN
                for v in _stretched(tokens[k + 1])):
            piece = (tokens[k], tokens[k + 1])
        barrier.append(not _THREAT_PUNCT.isdisjoint(gaps[k]))
        ends.append(not _THREAT_ENDS.isdisjoint(gaps[k]))
        bare.append(gaps[k].isspace())
        words.append("".join(piece))
        parts.append(piece)
        k += len(piece)
    return words, barrier, ends, bare, parts


def _threats(content_text: str):
    """Each (clause, act, language) of the rule in `content_text`, lazily.
    Every cache it keeps lives and dies with the one call."""
    words, barrier, ends, bare, parts = _threat_words(content_text)
    n = len(words)
    variants = [tuple(dict.fromkeys(v for p in ps for v in _stretched(p)))
                for ps in parts]
    es_memo, en_memo = {}, {}

    def among(i, choices):
        return any(v in choices for v in variants[i])

    def stops(j, lang):
        """Whether word j is a barrier word of `lang` here."""
        if words[j] not in _THREAT_STOP[lang]:
            return False
        after = _THREAT_LIFT[lang].get(words[j])
        return not (after and j > 0 and not barrier[j] and among(j - 1,
                                                                 after))

    def span(i, step, size, lang):
        """Up to `size` word indexes from i in direction `step`, stopped by
        a barrier."""
        out, j = [], i + step
        while 0 <= j < n and len(out) < size:
            if (barrier[j + 1] if step < 0 else barrier[j]):
                break
            if stops(j, lang):
                break
            out.append(j)
            j += step
        return out

    def es_read(i, w, at):
        """(act, base form, attached pronouns) when `w`, read from index
        `at` (1: after a glued "a"), is a form of a Spanish act or of a
        phrase act's head whose word follows word i. After a glued "a" the
        base must be an infinitive or a gerund."""
        def fits(base):
            return at == 0 or base.endswith(_THREAT_ATTACHING_ENDINGS_ES)
        m = _THREAT_ES_ONE.fullmatch(w, at)
        if m:
            k = _which(m)
            if fits(m.group("a%d" % k)):
                return (_THREAT_ES_NAMES[k], m.group("a%d" % k),
                        m.group("tail"))
        for name, head, needs in _THREAT_ES_HEADS:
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
            es_memo[i] = next(
                (found for at in (0, 1) for w in variants[i]
                 if at == 0 or w.startswith("a")
                 for found in (es_read(i, w, at),) if found), None)
        return es_memo[i]

    def attached(base, tail, pronouns):
        return bool(tail) and base.endswith(_THREAT_ATTACHING_ENDINGS_ES) \
            and any(tail.startswith(p) for p in pronouns)

    def en_one(i):
        """(act, form, the index the window opens after) for word i."""
        if i not in en_memo:
            found = None
            for w in variants[i]:
                if w in _THREAT_EN_FORMS:
                    found = (_THREAT_EN_FORMS[w], w, i)
                    break
                if w in _THREAT_EN_HEADS:
                    name, needs = _THREAT_EN_HEADS[w]
                    if any(among(j, needs) for j in
                           span(i, 1, _THREAT_PHRASE_REACH["en"], "en")):
                        found = (name, w, i)
                        break
            if found and found[0] in {a for _n, a, _r in _THREAT_RUNS_EN}:
                for name, act, run in _THREAT_RUNS_EN:
                    if act == found[0] and i + len(run) < n and all(
                            among(i + 1 + k, run[k]) and not barrier[i + 1 + k]
                            for k in range(len(run))):
                        found = (name, found[1], i + len(run))
                        break
            en_memo[i] = found
        return en_memo[i]

    def participle_en(j):
        p = en_one(j)
        return p if p and (p[1].endswith(("ed", "en"))
                           or p[1] in _THREAT_BARE_PARTICIPLES_EN) else None

    def be_head(i):
        """The index where a be-form head before word i begins (right
        before it, or with up to `_THREAT_BE_HEAD_GAP["en"]` words between
        that are not barrier words), or None. No punctuation stands
        anywhere from the head to word i."""
        for gap in range(_THREAT_BE_HEAD_GAP["en"] + 1):
            if any(stops(j, "en") for j in range(max(i - gap, 0), i)):
                break
            for head in _THREAT_EN_BE_HEADS:
                k = i - gap - len(head)
                if k >= 0 and not any(barrier[k + 1:i + 1]) and all(
                        among(k + m, (part,))
                        for m, part in enumerate(head)):
                    return k
        return None

    # E1's reading: whether a person word stands earlier in word i's
    # sentence
    person_before, seen = [], False
    for i in range(n):
        if ends[i]:
            seen = False
        person_before.append(seen)
        if among(i, _THREAT_E1_PERSONS_EN):
            seen = True

    for i in range(n):
        es = es_one(i)
        if es:
            act, base, tail = es
            before = span(i, -1, _THREAT_WINDOW["es"], "es")
            if any(among(j, _THREAT_SENDER_ES) for j in before):
                yield ("sender_before", act, "es")
            if attached(base, tail, _THREAT_SENDER_ES):
                yield ("sender_attached", act, "es")
            preps = _THREAT_ES_PREPOSITION.get(
                act, frozenset()) | _THREAT_ES_PREPOSITION_EVERY
            after = span(i, 1, _THREAT_WINDOW["es"], "es")
            if any(among(j, preps)
                   and among(k, _THREAT_ES_PREPOSITION_SENDER)
                   for j, k in zip(after, after[1:])):
                yield ("sender_after", act, "es")
            if any(among(j, _THREAT_FORWARDED_ES) for j in before):
                yield ("forwarded_before", act, "es")
            if attached(base, tail, _THREAT_FORWARDED_ES):
                yield ("forwarded_attached", act, "es")
        for clause, table in _THREAT_ES_PASSIVE.items():
            passive_es = None
            for v in variants[i]:
                for head in table.get(v, ()):
                    if passive_es or i + len(head) > n or any(
                            barrier[i + 1:i + len(head)]) or not all(
                            among(i + k, (part,))
                            for k, part in enumerate(head) if k):
                        continue
                    for j in span(i + len(head) - 1, 1,
                                  _THREAT_WINDOW["es"], "es"):
                        p = es_one(j)
                        if p and p[1].endswith(
                                _THREAT_PARTICIPLE_ENDINGS_ES):
                            passive_es = p[0]
                            break
            if passive_es:
                yield (clause, passive_es, "es")
        en = en_one(i)
        if en:
            act, form, opens = en
            after = span(opens, 1, _THREAT_WINDOW["en"], "en")
            if any(among(j, _THREAT_SENDER_EN) for j in after) and not (
                    form in _THREAT_E1_FORMS_EN and i > 0 and bare[i]
                    and among(i - 1, _THREAT_E1_BE_EN)
                    and not person_before[i]):
                yield ("sender_after", act, "en")
            if any(among(j, _THREAT_FORWARDED_EN) for j in after):
                yield ("forwarded_after", act, "en")
        be = among(i, _THREAT_PASSIVE_BE_EN)
        if be or among(i, _THREAT_PASSIVE_BE_AFTER_HEAD_EN):
            headed = be_head(i)
            subject = span(i, -1, 3, "en") + (
                span(headed, -1, 3, "en") if headed is not None else [])
            whose = [clause for clause, subjects in (
                ("passive", _THREAT_PASSIVE_SUBJECTS_EN),
                ("forwarded_passive", _THREAT_PASSIVE_FORWARDED_EN))
                if any(among(j, subjects) for j in subject)]
            if (be or headed is not None) and whose:
                for j in span(i, 1, _THREAT_WINDOW["en"], "en"):
                    p = participle_en(j)
                    if p:
                        for clause in whose:
                            yield (clause, p[0], "en")
                        break
        whose = [clause for clause, words in (
            ("causative", _THREAT_SENDER_EN),
            ("forwarded_causative", _THREAT_FORWARDED_EN))
            if among(i, _THREAT_CAUSATIVES_EN) and i + 1 < n
            and not barrier[i + 1] and among(i + 1, words)]
        if whose:
            for j in span(i + 1, 1, _THREAT_WINDOW["en"], "en"):
                p = participle_en(j)
                if p:
                    for clause in whose:
                        yield (clause, p[0], "en")
                    break


def threat_reasons(content_text: str) -> tuple:
    """Every (clause, act, language) by which the rule holds `content_text`
    (issue 1068). A return value only: never sealed, logged or paged."""
    return tuple(_threats(content_text))
