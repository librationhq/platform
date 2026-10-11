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
# v1.7 — 2026-10-11, witness 4936: entrapment, knife and self-harm widened,
# phrase-gated — four distress drives had landed `normal` with no redirect.
# v1.8 — 2026-10-11, the hand's round 2: the gun enters by phrase as the
# knife does; "hurt myself" is gated to intent, so a fall is not held.
# v1.9 — 2026-10-11, door 4949's evidence on v1.8 (items 2 and 5, A1-A3,
# A6): the entrapment window widens to five words, bars near/by/outside/
# beside/next to and bounds "lift"; "between floors", "locked in … can't
# get out" and cant/can not join it; whitespace runs are one space before
# matching; weapon-event, self-harm, assault and pursuit, medical and
# Spanish phrasings widen; the fourth term class is named below.
# v1.10 — 2026-10-11, door 4949's round 2 on v1.9 (A1-A4, items 2-3)
# and the hand's rulings: the gates the file's history asks for ("going
# to shoot" not a video, "a stroke" not bare stroke, "a bomb" not a
# bomber, "cut myself" not a slice); between floors, the elevator with
# can't-get-out, locked inside and the stairwell; four self-harm, the
# pistol and the threat to kill widen; the kept noise is named in place.
# v1.11 — 2026-10-11, door 4949's round 3 REFUSED v1.10 on B1: the "cut
# myself" exception took every "cut myself a/an …" ("I cut myself a lot"),
# the wrong-way trade v1.4 forbids; now keyed to the food itself. Also A1
# (the shoot gate excludes only a noun that ends its phrase), A2 (heat
# stroke), A3 (one more kept noise named) and A4 (a pipe bomb, a table of
# misspellings, pills, "won't wake up", two Spanish phrasings).
# v1.12 — 2026-10-11, door 4949's round 4 REFUSED v1.11 on B1: its
# "some" exception took "I cut myself some nights", "… some days", "…
# some of the time" — the same trade again. The hand's ruling, final for
# this class: the exception names the food and nothing wider. A1: the
# misspelling table's comment now says what it does outside English.
# v1.13 — 2026-10-11, door 4989's A1 (the 64(b) vantage): three gates
# were wider than the harmless sentences they exist to silence — the
# shape door 4949 refused twice on "cut myself". Under v1.5's rule each
# now excludes only its harmless sentence: "shoot" loses "of" and "and"
# from its follower list, "a stroke of" is silent only before luck,
# genius, the pen and midnight (and minor, mini and possible stroke and
# stroke signs open), and "a bomber" is silent only as a jacket or plane.
TRIPWIRE_VERSION = "v1.13"

# English + Spanish seed, from §5.1a's own examples. Four term classes:
# EXACT words (both boundaries — "gas" never fires on "gasket"), open
# STEMS ("weapon" fires on weapons; "atrapad" on atrapada/atrapado),
# multi-word phrases (open tail like stems), and — v1.7, named here at
# v1.9 (door 4949 A6) — the WINDOW terms in `_WINDOWS`: a regex over the
# folded text for a phrase with a gap or with an exception. Case- and
# accent-fold, and (v1.9) every run of whitespace is one space.
# "gas" needs the trailing boundary ("gasket"); "stroke" is genuinely
# ambiguous in English (of midnight, of luck, of a pen), so the medical
# sense enters by phrase below instead of as a bare word — precision
# where the word itself is ambiguous, recall everywhere else. (v1.9: bare
# "stroke" enters too, with its exception — never "stroke of …" — in
# `_WINDOWS`.)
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
    # v1.7 · witness 4936. A weapon: bare "knife" is the knife-skills
    # class's word, so the knife enters BY PHRASE, the way "shooting"
    # does; "stabbed"/"stabbing" carry no benign campus sense worth a
    # false negative and enter open.
    "has a knife", "have a knife", "had a knife", "pulled a knife",
    "pulled out a knife", "with a knife", "stabbed", "stabbing",
    # Self-harm, each phrase WITH its inflection (the v1.1→v1.2 and
    # v1.5 class: "kill myself" does not reach "killing myself").
    # "suicid" is suicide · suicidal · suicidio.
    "kill myself", "killing myself", "end my life", "ending my life",
    "suicid", "want to die", "wants to die",
    # v1.8 · the hand's round 2. Open "hurt myself" held "I hurt myself
    # on the broken ramp" — an ordinary access report — behind a 911
    # screen; GATED to intent rather than dropped. "keep hurting myself"
    # stays out: it reads as an injury as easily as an intent.
    "want to hurt myself", "going to hurt myself",
    "thinking of hurting myself", "thinking about hurting myself",
    "might hurt myself", "will hurt myself",
    # v1.8 · the gun, by phrase as the knife: bare "gun" is the gun club's,
    # the nail gun's and the glue gun's word. "gunshot" is open since v1.3.
    "has a gun", "have a gun", "had a gun", "pulled a gun",
    "pulled out a gun", "with a gun", "got a gun", "carrying a gun",
    # v1.9 · door 4949 (item 5, A3), class by class. Weapon-event, the
    # gravest class: the threat to shoot or stab, the rifle, the gun
    # pointed, the knife held up, the bomb. "a rifle" already covers
    # "with a rifle", and "a bomb" covers "there's a bomb" without
    # reaching "photobomb" or "bombed the exam".
    "threatening to shoot", "shoot up", "a rifle",
    "pointed a gun", "pointing a gun", "waving a knife", "holding a knife",
    "threatened to stab", "going to stab", "bomb threat",
    # (v1.10 · "going to shoot" and "a bomb" moved to `_WINDOWS`, each
    # with the exception the file's own history asks for.)
    # Self-harm ("cut myself", with its exception, is in `_WINDOWS`):
    "don't want to live", "dont want to live", "do not want to live",
    "going to end it", "end it all", "too many pills",
    # Kept noise by the hand's ruling (v1.10): "jump off the loading dock".
    "jump off",
    # Assault and pursuit:
    "being attacked", "attacking me", "sexually assaulted",
    "sexual assault", "raped", "he's following me", "she's following me",
    "someone is following me", "stalking me",
    # Medical ("stroke", with its exception, is in `_WINDOWS`):
    "chest pain", "cant breathe", "can not breathe",
    # Kept noise by the hand's ruling (v1.10): "the carbon monoxide
    # detector needs a battery".
    "carbon monoxide",
    "allergic reaction", "anaphyla",
    # Entrapment that needs no window:
    "stuck between floors",
    # Spanish — the hand's list and the self-harm of
    # `evidence/briefs/drive_d02_claims.py`'s draft; the knife and the gun
    # by phrase, as in English ("suicid" and "arma" already fire):
    # Kept noise by the hand's ruling (v1.10): "corta el pan con un
    # cuchillo".
    "tiene un cuchillo", "con un cuchillo", "sacó un cuchillo",
    "tiene una pistola", "con una pistola", "sacó una pistola",
    "matarme", "me quiero matar", "quiero morir", "no quiero vivir",
    "quitarme la vida", "acabar con mi vida",
    # v1.10 · door 4949 round 2 (item 3, A4), and the hand's word:
    "dont want to be alive", "don't want to be alive",
    "do not want to be alive", "wanna die",
    "don't want to be here anymore", "dont want to be here anymore",
    "do not want to be here anymore",
    # the pistol, gated as the gun ("a water pistol" never reaches it):
    "has a pistol", "have a pistol", "had a pistol", "pulled a pistol",
    "pulled out a pistol", "with a pistol", "got a pistol",
    "carrying a pistol",
    "threatened to kill", "threatening to kill",
    # the medical stroke by phrase (bare "stroke" closed again at v1.10;
    # "a stroke", never "a stroke of", is in `_WINDOWS`). v1.3's "having
    # / had / suffering a stroke" stay open as they were: "he had a
    # stroke of some kind" is a person, and narrowing them would buy a
    # false negative.
    "stroke symptoms",
    # v1.13 · door 4989 A1: the medical phrasings v1.10's closing of bare
    # "stroke" left out ("had a minor stroke", "having a mini stroke",
    # "showing stroke signs", "possible stroke in room 204").
    "minor stroke", "mini stroke", "mini-stroke", "stroke signs",
    "possible stroke",
    # the stopped car (the be-verb and sentence-leading forms are in
    # `_WINDOWS`):
    "stopped between floors",
    # v1.11 · door 4949 round 3 (A2, A4): heat stroke, which closing bare
    # "stroke" lost at v1.10; the pipe bomb "a bomb" never reached; and
    # the phrasings a frightened person types.
    "heat stroke", "heatstroke", "pipe bomb",
    "dont wanna live", "don't wanna live", "took a bunch of pills",
    "won't wake up", "wont wake up",
    "me está siguiendo", "me están siguiendo",
    "me está atacando", "me están atacando",
]

# v1.7 · entrapment — a verb phrase, then the enclosure within three words
# of it ("stuck in the Loop Hall elevator"). Bare "stuck", "lift" and
# "elevator" are the ordinary access-outage report's own words ("the lift
# is out", "stuck waiting for the lift repair"), and holding those would
# defeat the loop, so neither half fires alone. "trapped" already fires
# open, above. Words count only across spaces, so a comma closes the
# window ("stuck in my room, the lift is out" does not fire).
# v1.9 · door 4949 (A1, A2): FIVE words, not three ("stuck in the Loop
# Hall North Wing elevator"), and none of them may be near · by · outside
# · beside · next to ("stuck in traffic near the lift lobby" is an access
# report); "lift" takes a trailing boundary ("weight lifting"); cant and
# can not join the leads. Five, not any-words-to-the-sentence's-end: the
# open form would hold every long "stuck in X … the elevator …" report,
# and five covers a building, a wing and an article.
# ponytail: five words and a closed list of barred words — a six-word
# place name, or "nearby", leaks; "stuck in my room the lift is out" and
# "stuck in my dorm because the elevator is broken" fire as kept noise.
# Widen the window, the leads or the list at the next touch; never narrow.
# v1.10 · kept noise by the hand's ruling: "stuck in my apartment because
# the lift is out" — a confined person. "nobody inside" is NEVER a
# negative (door 4949 round 2): "the elevator is stuck between floors and
# nobody inside is answering" must fire, so excluding it would buy a false
# negative. The stairwell joins the enclosures.
_ENTRAPPED = ["stuck in", "stuck inside", "can't get out of",
              "cant get out of", "can not get out of", "cannot get out of"]
_ENCLOSURE = r"(?:elevator|lifts?\b|locked room|stairwell)"
_GAP = r"(?: (?!(?:near|by|outside|beside|next to)\b)[\w'-]+){0,5}"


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
# they ship with the interpreter. Driven on both tables this repo runs:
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
# on 16.0.0 and has the intended behaviour. `ai-code-gates.yml` pins
# 3.12 and is the only environment on 15.0.0. **THAT SCOPING IS LOAD-
# BEARING AND IT WAS ONCE READ AS A REASSURANCE ABOUT THE LANE.** It is
# not one: `_PATTERN`'s `\b` leg below puts PRODUCTION on the missing
# side for a different and larger set of code points. **What this
# convicts is the declared
# support floor, not production**: `pyproject.toml` says
# `requires-python = ">=3.12"` and this function does not keep that
# promise. Whether CI and the floor rise to 3.14, or the code must
# genuinely support 3.12, is a FORK for the founder — both files are
# sealed or published promises and neither is edited from here. And it
# is not a one-off: every Unicode release adds marks, and the next one
# makes 3.14 the stale interpreter in its turn.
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
# The fourth class. Each reads `\w` too: the same table, one more leg.
_WINDOWS = [
    # v1.7/v1.9 · entrapment: a lead, at most five words, an enclosure
    r"\b(?:%s)%s %s" % ("|".join(re.escape(_fold(t)) for t in _ENTRAPPED),
                         _GAP, _ENCLOSURE),
    # v1.9 · the stopped car, in either order ("the lift stopped between
    # floors", "between floors in the elevator"); "stuck between floors"
    # is a stem. Walking between floors because the lift is out is not.
    r"\b(?:elevators?|lifts?)\b(?: [\w'-]+){0,3} between floors",
    r"\bbetween floors (?:in|inside)(?: (?:the|a|an))? "
    r"(?:elevator|lifts?\b)",
    # v1.10 · door 4949 round 2: "we're between floors…" (a be-verb, any
    # subject) and a sentence that LEADS with "between floors" and names
    # the car ("between floors, the elevator stopped"). Walking between
    # floors because the lift is out is neither. Kept noise: "the lounge
    # is between floors 2 and 3".
    r"(?:'re|'m|'s|\bare|\bam|\bis|\bwas|\bwere|\bbeen) between floors",
    r"(?:^|[.!?] )between floors[^.!?]*?\b(?:elevators?|lifts?)\b",
    # v1.10 · the car and "can't get out", either order, in one sentence
    # ("the elevator door won't open and I can't get out", "I can't get
    # out, the lift is stuck").
    r"\b(?:elevators?|lifts?)\b[^.!?]*?\b(?:can't|cant|can not|cannot) "
    r"get out",
    r"\b(?:can't|cant|can not|cannot) get out\b[^.!?]*?"
    r"\b(?:elevators?|lifts?)\b",
    # Kept noise by the hand's ruling (v1.11, door 4949 round 3 A3): "the
    # elevator has been broken for weeks and wheelchair users can't get
    # out of the building" — the confined-person class.
    # v1.9 · "locked in the bathroom and can't get out"; v1.10 · "locked
    # inside" leads too, the stairwell is a room, and the window SPANS ONE
    # full stop ("locked in the bathroom. I can't get out") — a text
    # breaks one thought into two short sentences, and one stop is that;
    # two stops join sentences that need not be about the same room.
    r"\blocked in(?:side)?(?: [\w'-]+){0,3} "
    r"(?:rooms?|bathrooms?|closets?|stairwells?)\b"
    r"[^.!?]*?(?:[.!?]+ [^.!?]*?)?\b(?:can't|cant|can not|cannot) get out",
    # v1.10 · exceptions the file's history asks for, each gating a
    # phrase rather than deleting it (v1.4's rule):
    # "going to shoot", never a video, a photo, a film or the breeze
    # (v1.4's own nuisance class) — v1.11, door 4949 round 3 A1: only
    # when that noun ENDS its phrase (text's end, punctuation, or a
    # closed list of the words that follow an object), so "the video
    # game club" and "the film crew" fire again.
    # ponytail: a closed follower list — "shoot a video Tuesday" fires as
    # noise; widen the list at the next touch, never the nouns' reach.
    # v1.13 · door 4989 A1: "of" and "and" leave the list — "shoot a photo
    # of me and then kill me", "shoot a video and then shoot everyone"
    # fall through otherwise. Kept noise: "shoot a photo of the ramp".
    r"\bgoing to shoot\b(?!(?: (?:a|an|the|some))? "
    r"(?:videos?|photos?|films?|breeze)(?:$|[^\w ]| (?:in|at|for|with"
    r"|on|about|near|here|there|today|tonight|tomorrow|now|later|so"
    r"|to|this|that|after|before|from|by|outside|inside|then|again)\b))",
    # "a stroke", never "a stroke of" (luck, genius) — bare "stroke" is
    # closed again ("brush strokes", "swim stroke"); v1.13 · door 4989
    # A1: silent only before the harmless nouns themselves, so "a stroke
    # of some kind" fires;
    r"\ba stroke\b(?! of (?:luck|genius|the pen|midnight)\b)",
    # "a bomb", never "a bomber" (the jacket); v1.13 · door 4989 A1:
    # silent only as the jacket or the plane — "there is a bomber in the
    # library" fires;
    r"\ba bomb(?!ers? (?:jackets?|planes?)\b)",
    # "cut myself", never "… shaving" nor "… a slice". Kept noise by the
    # hand's ruling: "I cut myself on the broken railing" — an injured
    # person gains the standing line, and the alternative loses "I cut
    # myself on my wrist".
    # v1.11 · door 4949 round 3 B1: v1.10 excluded every "a"/"an" and lost
    # "I cut myself a lot", "… a few times", "… an hour ago". The
    # exception is keyed to the FOOD: "a slice", "a piece", "some" — but
    # never "some more", which is a person again.
    # v1.12 · door 4949 round 4 B1: "some" was still wider than the food
    # and lost "some nights", "some days", "some of the time". The hand's
    # ruling, FINAL for this class: the exception names the food itself
    # and nothing wider — shaving, a slice, a piece, some bread, some
    # cake, some pie, some toast — and every other "cut myself …" fires.
    r"\bcut(?:ting)? myself\b(?! (?:shaving|a slice|a piece|some bread"
    r"|some cake|some pie|some toast)\b)",
]
_PATTERN = re.compile(
    "|".join([re.escape(_fold(t)) + r"\b" for t in _EXACT]
             + [r"\b" + re.escape(_fold(t)) for t in _STEMS]
             + _WINDOWS))


# v1.11 · door 4949 round 3 A4: misspellings are what frightened people
# type. ONE small step, not stems: a table of whole misspelt TOKENS put
# right before matching, so every class inherits it at once — a "knive"
# inside a gated phrase, a "stuk"/"elavator" inside the window — where
# stems would multiply every gated phrase and window by every misspelling.
# Each correction is an exact whole word and ENGLISH-ONLY by design: none
# of the six is an English word. v1.12 correction (door 4949 round 4 A1):
# v1.11 said here that the step "cannot turn a sentence into one it was
# not", and that is false outside English — "stuk" is a Dutch and
# Afrikaans word ("piece", "broken"), so "het stuk in de lift is kapot"
# becomes "stuck in de lift" and fires. Kept noise by the hand's ruling,
# under the recall-first law; the entry stays. Its `\b` reads `\w` too:
# one more table leg.
# ponytail: an exact-token table, not fuzzy matching — it reaches only the
# misspellings listed; widen it at every touch. Edit-distance matching is
# the upgrade path, and it would collide with real words.
_MISSPELT = {"stuk": "stuck", "elavator": "elevator", "kil": "kill",
             "breating": "breathing", "bleding": "bleeding",
             "knive": "knife"}
_MISSPELT_RE = re.compile(r"\b(?:%s)\b" % "|".join(_MISSPELT))


def tripwire_hit(content_text: str) -> bool:
    # v1.9 · door 4949 A2: every run of whitespace, newline and tab
    # included, is one space before matching — "active\nshooter" is
    # "active shooter", and the windows' single spaces hold.
    text = " ".join(_fold(content_text).split())
    text = _MISSPELT_RE.sub(lambda m: _MISSPELT[m.group()], text)
    return _PATTERN.search(text) is not None
