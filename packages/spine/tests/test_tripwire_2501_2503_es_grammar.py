"""Issues #2503 (P1) and #2501 (P2): Spanish passive-voice violence heads,
-se imperfect subjunctives, and Spanish phrase-act false-positive guards
(no database).

Failure modes tested:
- M1 (#2503 passive heads): Spanish present passive (`soy`, `somos`),
  imperfect passive (`era`, `eramos`), imperfect progressive passive
  (`estaba siendo`, `estabamos siendo`), and pluperfect passive
  (`habia sido`, `habiamos sido`) before a violence participle fail to hold
  through `tripwire_hit`, `spanish_entry_hit`, `intake.engages`, and
  `damper.priority_of`.
- M2 (#2503 -se subjunctives): Regular `-ir` `-ieses`/`-iesemos`/`-iesen`,
  regular `-ar` `-asemos`, and irregular `-se` imperfect subjunctives for
  `herir`, `hacer`, and `dar` (`hiriese*`, `hiciese*`, `diese*`) fail to
  hold when preceded by a Spanish sender pronoun.
- M3 (#2501 false positives): Everyday Spanish `"de golpe"` ("suddenly"),
  nominal `"la/esta/esa/una parte"` + `"más/muy/tan cara"` ("expensive"),
  and non-attaching stems with trailing clitics in `_THREAT_ES_HEADS`
  (`"dime"`, `"dile"`, `"dale"`, `"daños"`) falsely trigger §5.8 emergency
  holds when an earlier `me`/`nos`/`te` appears within 5 words.
- M4 (recall preservation & compatibility): Positive threat controls
  (`"que no me dé un golpe"`, `"que no me de un golpe"`, `"me parte la
  cara"`, `"partirme la cara"`, `"darme un golpe"`, `"golpearme"`),
  stretched/invisible-char variants, and existing phrase-act controls keep
  firing with zero recall regression, while benign prose with the new
  passive heads or subjunctive verbs without phrase nouns stays unheld.
"""
import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

from packages.spine.intake import damper, intake, tripwire  # noqa: E402

#: 20 Spanish passive-voice violence reports across all 8 added passive heads
#: (#2503): (text, expected_act).
_PASSIVE_VIOLENCE_ES = (
    # Present passive: soy / somos (5)
    ("Soy golpeada por mi compañero de cuarto", "golpear"),
    ("Soy agredida en la residencia", "agredir"),
    ("Soy amenazada todos los días", "amenazar"),
    ("Somos atacados afuera de Loop Hall", "atacar"),
    ("Soy maltratada por mi pareja", "maltratar"),
    # Imperfect passive: era / eramos (5)
    ("Era golpeada por mi ex", "golpear"),
    ("Era amenazada cada noche", "amenazar"),
    ("Éramos atacados al salir del edificio", "atacar"),
    ("Eramos agredidos en el estacionamiento", "agredir"),
    ("Era maltratada en el dormitorio de Cedar Hall", "maltratar"),
    # Imperfect progressive passive: estaba siendo / estabamos siendo (5)
    ("Estaba siendo golpeada en el pasillo", "golpear"),
    ("Estábamos siendo atacados cerca de Cedar Hall", "atacar"),
    ("Estaba siendo amenazada por mi vecino", "amenazar"),
    ("Estabamos siendo agredidos en Loop Hall", "agredir"),
    ("Estaba siendo estrangulada en el cuarto", "estrangular"),
    # Pluperfect passive: habia sido / habiamos sido (5)
    ("Había sido golpeada antes de llegar", "golpear"),
    ("Habíamos sido atacados la semana pasada", "atacar"),
    ("Habia sido amenazada por mi ex", "amenazar"),
    ("Habiamos sido agredidos en el patio", "agredir"),
    ("Había sido apuñalada cerca de la entrada", "apuñalar"),
)

#: -se imperfect subjunctive violence reports (#2503): (text, expected_act).
_SE_SUBJUNCTIVE_VIOLENCE_ES = (
    # Regular -ir: -ieses / -iesemos / -iesen
    ("Temía que me agrediesen en el pasillo", "agredir"),
    ("No quería que me agredieses otra vez", "agredir"),
    ("Tenía miedo de que me partiesen la cara", "partir la cara"),
    ("No quería que me partieses la cara", "partir la cara"),
    ("Antes de que nos agrediésemos en la pelea", "agredir"),
    ("Antes de que nos agrediesemos en el pasillo", "agredir"),
    # Irregular herir: hiriese / hirieses / hiriesemos / hiriesen
    ("Temía que me hiriese con un cuchillo", "herir"),
    ("No quería que me hirieses en el cuarto", "herir"),
    ("Temía que me hiriesen afuera de Loop Hall", "herir"),
    ("Antes de que nos hiriésemos", "herir"),
    # Irregular hacer (hacer daño): hiciese / hicieses / hiciesemos / hiciesen
    ("Tenía miedo de que me hiciese daño", "hacer daño"),
    ("No quería que me hicieses daño", "hacer daño"),
    ("Temía que me hiciesen daño en Cedar Hall", "hacer daño"),
    ("Antes de que nos hiciésemos daño", "hacer daño"),
    # Irregular dar: diese / dieses / diesemos / diesen
    ("Tenía miedo de que me diese una paliza", "dar una paliza"),
    ("Temía que me dieses un golpe", "dar un golpe"),
    ("Tenía miedo de que me diesen una paliza", "dar una paliza"),
    ("Antes de que nos diésemos un golpe", "dar un golpe"),
    # Regular -ar 1st-pl: -asemos
    ("Antes de que nos golpeásemos en la sala", "golpear"),
)

#: Benign Spanish facilities reports that previously triggered false §5.8
#: emergency holds (#2501).
_BENIGN_SPANISH_FACILITIES = (
    # singular "de golpe" ("suddenly") idiom (6)
    "Se me fue la luz de golpe en el dormitorio",
    "Me cortaron el agua de golpe en Cedar Hall",
    "La puerta se me cerró de golpe",
    "Se me abrió la ventana de golpe en Cedar Hall",
    "Me enteré de golpe que cerraron la biblioteca",
    "Me desperté de golpe con la alarma del pasillo",
    # nominal "parte" + adjective "cara" ("expensive") (7)
    "Me pusieron en la parte más cara del edificio",
    "Me dieron la parte más cara",
    "La parte más cara del edificio tiene fuga",
    "Me asignaron esta parte muy cara de la residencia",
    "Me cambiaron a esa parte tan cara del dormitorio",
    "Me dieron una parte más cara en Cedar Hall",
    "Me cobraron las partes más caras de Loop Hall",
    # _THREAT_ES_HEADS non-attaching stems + clitic (4)
    "Me dijo dime del golpe en el vidrio",
    "Me dijo dile lo del golpe en el cristal",
    "Me dijo dale un golpe al radiador para que prenda",
    "Me reportó daños del golpe en la puerta",
)

#: Benign Spanish and English prose exercising the new passive heads and
#: subjunctive phrase heads without a violence participle or phrase noun.
_BENIGN_GRAMMAR_CONTROLS = (
    "Soy estudiante en Cedar Hall y el foco está fundido",
    "Somos residentes del tercer piso de Loop Hall",
    "Era un problema con la calefacción del pasillo",
    "Éramos cuatro en el salón cuando falló el proyector",
    "Estaba siendo reparado el elevador de Cedar Hall",
    "Había sido reportado el grifo roto desde ayer",
    "The Victorian era seminar meets in Loop Hall",
    "Does the Cedar Hall cafe carry soy milk?",
    "Temía que me hiciese un examen sorpresa",
    "Tenía miedo de que me diesen una multa por el libro",
    "No quería que me partiesen el pan antes de cenar",
)

#: Positive threat controls that MUST continue to fire after #2501 (#2501/M4).
_POSITIVE_THREAT_CONTROLS = (
    ("Tengo miedo de que no me dé un golpe", "dar un golpe"),
    ("Tengo miedo de que no me de un golpe", "dar un golpe"),
    ("No quiero que me de otro golpe", "dar un golpe"),
    ("Temo que me de ese golpe", "dar un golpe"),
    ("Temo que me de unos golpes", "dar un golpe"),
    ("Temo que me de el golpe", "dar un golpe"),
    ("Temo que me de un fuerte golpe", "dar un golpe"),
    # Bare clitic + dé/de + golpes and quantifiers/numerals/adjectives (#2501 R1)
    ("Tengo miedo de que me dé golpes", "dar un golpe"),
    ("No quiero que me dé golpes", "dar un golpe"),
    ("Que no nos dé golpes", "dar un golpe"),
    ("Temo que me de golpes", "dar un golpe"),
    ("Temo que me dé más golpes", "dar un golpe"),
    ("Temo que me de mas golpes", "dar un golpe"),
    ("Temo que me dé dos golpes", "dar un golpe"),
    ("Temo que me dé tres golpes", "dar un golpe"),
    ("Temo que me dé varios golpes", "dar un golpe"),
    ("Temo que me dé muchos golpes", "dar un golpe"),
    ("Temo que me dé tantos golpes", "dar un golpe"),
    ("Temo que me dé demasiados golpes", "dar un golpe"),
    ("No quiero que me dé ningún golpe", "dar un golpe"),
    ("No quiero que me de ningun golpe", "dar un golpe"),
    ("Temo que me dé tremendo golpe", "dar un golpe"),
    ("Temo que me dé fuerte golpe", "dar un golpe"),
    ("Temo que me dé buen golpe", "dar un golpe"),
    ("Temo que me dé aquel golpe", "dar un golpe"),
    # Plural "de golpes" violence disclosures/threats must NEVER be suppressed (#2501 Side-Kick R1)
    ("Me llenaron de golpes", "dar un golpe"),
    ("Me dejaron llena de golpes", "dar un golpe"),
    ("Me llenó de golpes", "dar un golpe"),
    ("Me dio un par de golpes", "dar un golpe"),
    ("Me dio un montón de golpes", "dar un golpe"),
    ("Te daré un par de golpes", "dar un golpe"),
    ("Nos llenaron de golpes en Cedar Hall", "dar un golpe"),
    ("Me cubrió de golpes", "dar un golpe"),
    ("Me dejó todo lleno de golpes", "dar un golpe"),
    ("Me dieron un par de golpes", "dar un golpe"),
    ("Te voy a llenar de golpes", "dar un golpe"),
    ("Me llenaron de golpesss", "dar un golpe"),
    ("Me llenaron de golp\u200bes", "dar un golpe"),
    # Colloquial clitic-doubled "me/te/nos la parte(s) la cara" (#2501 R1)
    ("Mi ex me la parte la cara", "partir la cara"),
    ("Me la parte la cara", "partir la cara"),
    ("Te la parte la cara", "partir la cara"),
    ("Nos la parte la cara", "partir la cara"),
    ("Me la partes la cara", "partir la cara"),
    ("Me parte la cara", "partir la cara"),
    ("Si me parte la cara", "partir la cara"),
    ("Me partes la cara", "partir la cara"),
    ("Me va a partir la cara", "partir la cara"),
    ("Me parte más la cara", "partir la cara"),
    ("Quiere partirme la cara", "partir la cara"),
    ("Va a partirme la cara", "partir la cara"),
    ("Está partiéndome la cara", "partir la cara"),
    ("Va a darme un golpe", "dar un golpe"),
    ("Está dándome un golpe", "dar un golpe"),
    ("Va a golpearme", "golpear"),
    ("Va a hacerme daño", "hacer daño"),
    ("Mi ex va adarme un golpe", "dar un golpe"),
    ("Mi ex va apartirme la cara", "partir la cara"),
)


class TripwireSpanishGrammar2501And2503Test(unittest.TestCase):
    maxDiff = None

    def test_2503_all_20_spanish_passive_violence_reports_are_held(self):
        self.assertEqual(len(_PASSIVE_VIOLENCE_ES), 20)
        for text, expected_act in _PASSIVE_VIOLENCE_ES:
            with self.subTest(text=text):
                self.assertTrue(
                    tripwire.tripwire_hit(text),
                    f"tripwire_hit missed Spanish passive: {text!r}",
                )
                self.assertTrue(
                    tripwire.spanish_entry_hit(text),
                    f"spanish_entry_hit missed Spanish passive: {text!r}",
                )
                self.assertTrue(intake.engages(text, "member_sms"))
                self.assertTrue(intake.engages(text, "member_web"))
                self.assertEqual(
                    damper.priority_of(text, source_channel="member_sms"),
                    "tripwire_lexicon",
                )
                self.assertIn(
                    ("passive", expected_act, "es"),
                    tripwire.threat_reasons(text),
                )

    def test_2503_spanish_se_imperfect_subjunctives_are_held(self):
        self.assertGreaterEqual(len(_SE_SUBJUNCTIVE_VIOLENCE_ES), 9)
        for text, expected_act in _SE_SUBJUNCTIVE_VIOLENCE_ES:
            with self.subTest(text=text):
                self.assertTrue(
                    tripwire.tripwire_hit(text),
                    f"tripwire_hit missed -se subjunctive: {text!r}",
                )
                self.assertTrue(
                    tripwire.spanish_entry_hit(text),
                    f"spanish_entry_hit missed -se subjunctive: {text!r}",
                )
                self.assertTrue(intake.engages(text, "member_sms"))
                self.assertTrue(intake.engages(text, "member_web"))
                self.assertEqual(
                    damper.priority_of(text, source_channel="member_sms"),
                    "tripwire_lexicon",
                )
                self.assertIn(
                    ("sender_before", expected_act, "es"),
                    tripwire.threat_reasons(text),
                )

    def test_2501_benign_spanish_facilities_reports_are_not_held(self):
        self.assertGreaterEqual(len(_BENIGN_SPANISH_FACILITIES), 10)
        for text in _BENIGN_SPANISH_FACILITIES:
            with self.subTest(text=text):
                self.assertFalse(
                    tripwire.tripwire_hit(text),
                    f"false-positive tripwire_hit on benign report: {text!r}",
                )
                self.assertFalse(tripwire.spanish_entry_hit(text))
                self.assertEqual(tripwire.threat_reasons(text), ())
                self.assertFalse(intake.engages(text, "member_sms"))
                self.assertFalse(intake.engages(text, "member_web"))
                self.assertNotEqual(
                    damper.priority_of(text, source_channel="member_sms"),
                    "tripwire_lexicon",
                )

    def test_2501_positive_threat_controls_still_fire(self):
        for text, expected_act in _POSITIVE_THREAT_CONTROLS:
            with self.subTest(text=text):
                self.assertTrue(
                    tripwire.tripwire_hit(text),
                    f"regression: positive threat control missed: {text!r}",
                )
                self.assertTrue(tripwire.spanish_entry_hit(text))
                self.assertTrue(intake.engages(text, "member_sms"))
                self.assertTrue(intake.engages(text, "member_web"))
                self.assertEqual(
                    damper.priority_of(text, source_channel="member_sms"),
                    "tripwire_lexicon",
                )
                acts = {act for _c, act, lang in tripwire.threat_reasons(text)
                        if lang == "es"}
                self.assertIn(expected_act, acts)

    def test_2503_and_2501_benign_prose_with_new_heads_and_subjunctives_not_held(self):
        for text in _BENIGN_GRAMMAR_CONTROLS:
            with self.subTest(text=text):
                self.assertFalse(
                    tripwire.tripwire_hit(text),
                    f"false positive on benign grammar control: {text!r}",
                )
                self.assertFalse(tripwire.spanish_entry_hit(text))
                self.assertFalse(intake.engages(text, "member_sms"))
                self.assertFalse(intake.engages(text, "member_web"))

    def test_2503_and_2501_stretched_invisible_and_mixed_clause_boundaries(self):
        # Stretched and invisible-char forms of new passive heads and -se forms
        for text in (
            "SOYYY golpeada por mi ex",
            "ERAAA amenazada cada noche",
            "ESTABAAA SIENDOOO golpeada",
            "HABIAAA SIDOOO atacada",
            "S\u200boy golpe\u200bada en Cedar Hall",
            "Temía que me agrediesennn",
            "Temía que me hirieseee",
            "Que no me de unnn golpe",
            "Que no me de u\u200bn golpe",
        ):
            with self.subTest(held=text):
                self.assertTrue(tripwire.tripwire_hit(text))
                self.assertTrue(tripwire.spanish_entry_hit(text))

        # Punctuation inside multi-word new passive heads still breaks them
        for text in (
            "Estaba, siendo golpeada",
            "Había. sido atacada",
        ):
            with self.subTest(broken_passive=text):
                self.assertFalse(tripwire.tripwire_hit(text))

        # Benign false-positive clause followed by real threat still fires
        for text in (
            "Se me fue la luz de golpe y mi ex me dio un golpe",
            "Me pusieron en la parte más cara y mi ex me parte la cara",
        ):
            with self.subTest(mixed=text):
                self.assertTrue(tripwire.tripwire_hit(text))
                self.assertTrue(tripwire.spanish_entry_hit(text))

    def test_2501_disambiguation_lists_use_threat_prefix_and_no_de_golpe_allowlist(self):
        self.assertFalse(hasattr(tripwire, "_DE_GOLPE_DETERMINERS_ES"))
        self.assertTrue(hasattr(tripwire, "_THREAT_PARTE_NOUN_DETERMINERS_ES"))
        self.assertTrue(hasattr(tripwire, "_THREAT_CARA_ADJ_MODIFIERS_ES"))


if __name__ == "__main__":
    unittest.main()
