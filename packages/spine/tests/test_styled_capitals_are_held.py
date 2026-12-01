"""Issue 1203: an emergency word written in styled capitals (𝐅𝐈𝐑𝐄, 🄵🄸🅁🄴,
𝐅𝐔𝐄𝐆𝐎) is held, laned, sealed, paged and answered exactly as the same word
in plain capitals is.

Unicode itself declares each such character to be a Latin capital: its
compatibility decomposition (NFKD) is the letter. The danger lexicon's fold
lowered the text BEFORE it decomposed, so a capital that appears only after
decomposition stayed a capital, and the lexicon, which matches lower case
only, let the word go. The cure lowers after the decomposition and the
combining-mark strip (`tripwire._fold`); the lexicon label moves to v1.21.
No sentence a person reads changes.

THE WAYS IT CAN FAIL, each with its witness (the test that holds it):
  F-1  a styled capital in an entry is not read as its letter, by the
       English pattern or by the Spanish one (A, B1, B2, and 1 to 10);
  F-2  the cure narrows: a text main's fold holds is let go (C, D);
  F-3  the cure changes what an entry folds to, or a character an entry
       is matched by, or the reserved-word rule's reading of a word (C, E);
  F-4  the fold is cured by a pattern flag, by `casefold`, by NFKC, without
       the curled apostrophe, or on one pattern's input only (A, B1, B2, C,
       D and the SMS tests);
  F-5  the verdict is sealed under the old label (E, 1, 7, 9);
  F-6  a styled SMS cry gets the ordinary receipt, no hold, no emergency
       lane, no page, or a Spanish one no Spanish DRAFT; or one item of a
       pass is answered with the answer of the item before it (1);
  F-7  three identical styled cries in one burst window are collapsed or
       deferred as noise (2); past the cap a styled cry waits outside the
       emergency lane or drains unheld (3);
  F-8  a styled cry inside the window of its plain twin, in either order,
       from one number or two, is treated otherwise than two plain cries (4);
  F-9  on a campus that is not fictional the hold depends on the flag or
       the unseated Spanish reaches it (5); a cry to one campus is held or
       paged on another (6);
  F-10 the web report door, the ask door's two routes, or a contest on a
       closed card through either contest door (DD-009) treats a styled cry
       otherwise than its plain twin (7, 8, 9, 10);
  F-11 her words, a part of them or their folded form reach the sealed
       record or a page; a part of her number reaches a page (1 to 4, 6);
  F-12 a styled text with no entry is held, redirected or paged, or lands
       in a lane other than main's (1, 7, 8).

Tables, not cases: every code point, every entry and every alphabet are
read at run time from `unicodedata` and the module's own lists, never
retyped, on whichever interpreter runs them (3.12 and 3.14 both ship).
Main's fold is kept below as a copy, named as main's, for the comparison
that proves nothing narrows. The database tests drive the public doors
(`POST /webhooks/sms/inbound`, `POST /api/reports`, `POST /ask`,
`POST /ask/report`, `POST /r/{receipt}`, the console's not-campus route)
as the application's database role, and the worker's signed beat and the
intake drain on the same role; the test's own reads and FIXTURE writes use
the owner's connection. Each test has its own fictional campus; the
worker's clock is the database's, read and passed in. Fictional campuses,
seats and 555-01xx numbers only.
"""
import html
import importlib
import os
import pathlib
import re
import shutil
import sys
import tempfile
import unicodedata
import unittest
import uuid
from unittest import mock

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))

import psycopg  # noqa: E402
from psycopg.conninfo import make_conninfo  # noqa: E402

from packages.spine import consent_commands  # noqa: E402
from packages.spine.api import receipt_door  # noqa: E402
from packages.spine.intake import damper  # noqa: E402
from packages.spine.intake import tripwire  # noqa: E402
from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests import test_a_text_that_says_in_danger_is_held as danger  # noqa: E402,E501
from packages.spine.tests import test_governed_handoff as gh  # noqa: E402

#: The labels a held text seals: the lexicon's moved with this cure; the
#: reserved-word rule's did not.
_LEXICON_LABEL = "v1.21"
_RESERVED_LABEL = "v1.16"

#: main's replies, byte for byte (the sibling module's literals of app.py).
_MAIN_ADMITTED = danger._MAIN_ADMITTED
_MAIN_QUEUED = danger._MAIN_QUEUED
_MAIN_ORDINARY = danger._MAIN_ORDINARY
_ORDINARY_QUEUED = danger._EN_QUEUED + " " + danger._EN_SAFETY
_BILINGUAL_ADMITTED = danger._BILINGUAL_ADMITTED
_BILINGUAL_QUEUED = danger._BILINGUAL_QUEUED

#: Two styled alphabets, named as the Unicode table names them; each letter
#: is read from the table (`unicodedata.lookup`), never typed.
BOLD = "MATHEMATICAL BOLD CAPITAL"
SQUARED = "SQUARED LATIN CAPITAL LETTER"

APP_DSN = make_conninfo(db_util.DSN, options="-c role=spine_app")
SEAT, PW = "dean-rivera", "meridian-sandbox"


# ── the tables' material, read at run time ───────────────────────────────
def _mains_fold(text: str) -> str:
    """MAIN's fold (fe91993a, `tripwire._fold`), kept here as a copy for the
    comparison: it lowers BEFORE the decomposition."""
    norm = unicodedata.normalize("NFKD", text.lower().replace("’", "'"))
    return "".join(c for c in norm if not unicodedata.combining(c))


def _mains_words(text: str) -> list[str]:
    """MAIN's reading of a word for the reserved-word rule (`_words`), over
    main's fold, kept as a copy for the comparison."""
    return ["".join(str(unicodedata.decimal(c)) for c in t)
            if t.isdecimal() else t
            for t in tripwire._TOKEN.findall(_mains_fold(text).casefold())]


def _code_points():
    """Every code point a `str` can hold but the surrogates."""
    return (chr(c) for c in range(sys.maxunicode + 1)
            if not 0xD800 <= c <= 0xDFFF)


def _entries():
    return (tripwire._EXACT + tripwire._STEMS + tripwire._SELF_HARM_STEMS
            + tripwire._SEXUAL_VIOLENCE_STEMS)


def _ascii_capital(c: str) -> bool:
    return "A" <= c <= "Z"


def _styled_capitals() -> dict[str, str]:
    """Every code point whose NFKD is exactly one ASCII capital, other than
    that capital itself: {code point: its letter}."""
    out = {}
    for c in _code_points():
        d = unicodedata.normalize("NFKD", c)
        if len(d) == 1 and _ascii_capital(d) and d != c:
            out[c] = d
    return out


def _alphabets(capitals: dict[str, str]) -> dict[str, dict[str, str]]:
    """The styled capitals grouped by their Unicode name less its last word:
    {alphabet: {letter: code point}}."""
    out: dict[str, dict[str, str]] = {}
    for c, letter in capitals.items():
        name = unicodedata.name(c, "")
        if " " in name:
            out.setdefault(name.rsplit(" ", 1)[0], {}).setdefault(letter, c)
    return out


_CARRIER = "Cedar Hall: {} ."


def _in(alphabet: str, text: str) -> str:
    """`text` with each ASCII capital written in `alphabet` (read from the
    table by name)."""
    return "".join(unicodedata.lookup(f"{alphabet} {c}")
                   if _ascii_capital(c) else c for c in text)


class _Memo:
    """One search per distinct folded text: the fold is computed for every
    text; the pattern's answer is shared by texts that fold the same."""

    def __init__(self, pattern):
        self.pattern, self.seen = pattern, {}

    def __call__(self, folded: str) -> bool:
        if folded not in self.seen:
            self.seen[folded] = self.pattern.search(folded) is not None
        return self.seen[folded]


def _held(text):
    """(the lexicon's verdict, the Spanish tag's verdict) on `text`."""
    return tripwire.tripwire_hit(text), tripwire.spanish_entry_hit(text)


# ── the fold, over every code point, entry and alphabet ──────────────────
class StyledCapitalsFold(unittest.TestCase):
    """No database and no route: the fold and its two patterns, as tables."""

    @classmethod
    def setUpClass(cls):
        cls.capitals = _styled_capitals()
        cls.entries = _entries()
        cls.spanish = tripwire._SPANISH

    def _fixture_carrier(self):
        self.assertEqual(_held(_CARRIER.format("")), (False, False),
                         "FIXTURE: the carrier holds by itself")
        for e in self.entries:
            self.assertEqual(_held(_CARRIER.format(e.upper())),
                             (True, e in self.spanish),
                             f"FIXTURE: {e!r} in plain capitals")

    def test_A_every_code_point_folds_to_lower_case(self):
        """F-1, F-4: nothing the fold returns has a lower-case mapping left,
        so no capital, ASCII or other, reaches a pattern that matches lower
        case only. Counts are printed, not asserted (they move with the
        interpreter's Unicode version)."""
        upper = [c for c in _code_points()
                 if tripwire._fold(c) != tripwire._fold(c).lower()]
        nfkd = sum(any(map(_ascii_capital, unicodedata.normalize("NFKD", c)))
                   for c in _code_points())
        mains = sum(any(map(_ascii_capital, _mains_fold(c)))
                    for c in _code_points())
        print(f"\n[1203] Unicode {unicodedata.unidata_version}: {nfkd} code "
              f"points have an ASCII capital in their NFKD; main's fold left "
              f"one for {mains}", file=sys.stderr)
        self.assertEqual(["U+%04X" % ord(c) for c in upper], [],
                         "the fold leaves a capital")

    def test_B1_each_styled_capital_in_place_of_its_letter_in_every_entry_is_held(self):
        """F-1, F-4: every code point whose NFKD is one ASCII capital, in
        place of its letter in every entry that has the letter, the entry's
        other letters plain capitals, in a carrier where the plain entry is
        held: held by the lexicon, and by the Spanish tag for a Spanish
        entry."""
        self._fixture_carrier()
        self.assertGreater(len(self.capitals), 400, "FIXTURE: the table")
        en, es = _Memo(tripwire._PATTERN), _Memo(tripwire._SPANISH_PATTERN)
        missed, driven = [], 0
        for c, letter in self.capitals.items():
            for e in self.entries:
                if letter.lower() not in e:
                    continue
                text = _CARRIER.format(e.upper().replace(letter, c))
                folded = tripwire._fold(text)
                driven += 1
                if not en(folded) or (e in self.spanish and not es(folded)):
                    missed.append(("U+%04X" % ord(c), e))
        print(f"\n[1203] B1: {driven} texts over {len(self.capitals)} code "
              "points", file=sys.stderr)
        self.assertEqual(missed[:20], [], f"{len(missed)} styled texts let go")

    def test_B2_every_entry_written_wholly_in_each_styled_alphabet_is_held(self):
        """F-1, F-4: each entry written wholly in each alphabet (a letter
        the alphabet lacks is plain; an accent is a combining mark after the
        styled letter; ’ stands for '), in upper case and in mixed case
        (styled first letter of each word, the rest plain lower case): held
        as B1."""
        self._fixture_carrier()
        alphabets = _alphabets(self.capitals)
        self.assertIn(BOLD, alphabets, "FIXTURE: the alphabets")
        self.assertIn(SQUARED, alphabets, "FIXTURE: the alphabets")

        def written(entry, amap, mixed):
            out, first = [], True
            for ch in entry:
                if ch == "'":
                    out.append("’")
                    first = False
                    continue
                if not ch.isalpha():
                    out.append(ch)
                    first = ch == " "
                    continue
                base, *marks = unicodedata.normalize("NFD", ch)
                if mixed and not first:
                    out.append(ch)
                else:
                    letter = base.upper()
                    out.append(amap.get(letter, letter) + "".join(marks))
                first = False
            return "".join(out)

        missed, driven = [], 0
        for name, amap in alphabets.items():
            for e in self.entries:
                for mixed in (False, True):
                    text = _CARRIER.format(written(e, amap, mixed))
                    driven += 1
                    if _held(text) != (True, e in self.spanish):
                        missed.append((name, e, mixed))
        print(f"\n[1203] B2: {driven} texts over {len(alphabets)} alphabets",
              file=sys.stderr)
        self.assertEqual(missed[:20], [], f"{len(missed)} styled texts let go")

    def test_C_the_cure_changes_no_entry_and_nothing_an_entry_is_matched_by(self):
        """F-2, F-3, F-4: every entry folds as on main; and for every code
        point whose fold the cure changes (found by comparing the two folds),
        the two folds have the same length, each changed position keeps its
        `\\w` and its `\\s` class, and no changed position held a character
        any folded entry contains."""
        self.assertEqual(
            [e for e in self.entries
             if tripwire._fold(e) != _mains_fold(e)], [],
            "an entry folds otherwise than on main")
        alphabet = set("".join(_mains_fold(e) for e in self.entries))
        word, space = re.compile(r"\w"), re.compile(r"\s")
        changed, bad = 0, []
        for c in _code_points():
            old, new = _mains_fold(c), tripwire._fold(c)
            if old == new:
                continue
            changed += 1
            if len(old) != len(new):
                bad.append(("U+%04X" % ord(c), "length"))
                continue
            for a, b in zip(old, new):
                if a == b:
                    continue
                if (bool(word.match(a)) != bool(word.match(b))
                        or bool(space.match(a)) != bool(space.match(b))
                        or a in alphabet):
                    bad.append(("U+%04X" % ord(c), a, b))
        print(f"\n[1203] C: the cure changes the fold of {changed} code "
              f"points at Unicode {unicodedata.unidata_version}",
              file=sys.stderr)
        self.assertEqual(bad[:20], [], f"{len(bad)} changed folds can narrow")

    def test_D_wherever_mains_fold_holds_a_text_the_cure_holds_it(self):
        """F-2: every entry in the forms main holds (plain, capitals, a
        combining mark inside a word, a precomposed accent, ’ for ',
        fullwidth), with each code point whose fold the cure changes put
        before, inside and after it, in a carrier. Wherever main's copy of
        the fold holds the text (lexicon, Spanish tag), the cure holds it."""
        changed = [c for c in _code_points()
                   if _mains_fold(c) != tripwire._fold(c)]
        self.assertTrue(changed, "the fold reads no code point otherwise "
                                 "than main's: the cure is not there")
        acute = unicodedata.lookup("COMBINING ACUTE ACCENT")

        def fullwidth(ch):
            if "a" <= ch <= "z":
                return unicodedata.lookup(
                    "FULLWIDTH LATIN SMALL LETTER " + ch.upper())
            return ch

        def forms(e):
            out = [e, e.upper(), "".join(map(fullwidth, e))]
            i = next(i for i, ch in enumerate(e) if ch.isalpha())
            out.append(e[:i + 1] + acute + e[i + 1:])
            v = next((i for i, ch in enumerate(e) if ch in "aeiou"), None)
            if v is not None:
                out.append(e[:v] + unicodedata.normalize("NFC", e[v] + acute)
                           + e[v + 1:])
            if "'" in e:
                out.append(e.replace("'", "’"))
            return out

        en, es = _Memo(tripwire._PATTERN), _Memo(tripwire._SPANISH_PATTERN)
        narrowed, driven, held_on_main = [], 0, 0
        for e in self.entries:
            spanish = e in self.spanish
            for f in forms(e):
                self.assertTrue(en(_mains_fold(_CARRIER.format(f))),
                                f"FIXTURE: main does not hold {f!r}")
                k = len(f) // 2
                for c in changed:
                    for t in (c + f, f[:k] + c + f[k:], f + c):
                        text = _CARRIER.format(t)
                        old, new = _mains_fold(text), tripwire._fold(text)
                        driven += 1
                        for memo, applies in ((en, True), (es, spanish)):
                            if applies and memo(old):
                                held_on_main += 1
                                if not memo(new):
                                    narrowed.append(("U+%04X" % ord(c), t))
        print(f"\n[1203] D: {driven} texts over {len(changed)} changed code "
              f"points; {held_on_main} verdicts main holds", file=sys.stderr)
        self.assertGreater(held_on_main, 0, "FIXTURE: main held nothing")
        self.assertEqual(narrowed[:20], [],
                         f"{len(narrowed)} texts main holds are let go")

    def test_E_the_label_moves_and_the_reserved_word_reading_does_not(self):
        """F-3, F-5: the lexicon's label is v1.21 and the reserved-word
        rule's is still v1.16; the rule's reading of a word is main's for
        every code point alone and inside a word."""
        self.assertEqual((tripwire.TRIPWIRE_VERSION,
                          tripwire.RESERVED_WORD_VERSION),
                         (_LEXICON_LABEL, _RESERVED_LABEL))
        moved = [c for c in _code_points()
                 if tripwire._words(c) != _mains_words(c)
                 or tripwire._words("s" + c + "os") != _mains_words(
                     "s" + c + "os")]
        self.assertEqual(["U+%04X" % ord(c) for c in moved][:20], [],
                         "the reserved-word reading moved")


# ── the doors, from the receiving side ───────────────────────────────────
def _pair(alphabet, head, word, tail):
    """(styled, plain): `word` in `alphabet` and in plain capitals, inside
    the same sentence. FIXTURE: the sentence without the word holds nothing,
    so the word is what holds its plain twin."""
    if tripwire.tripwire_hit(head + tail):
        raise AssertionError(f"FIXTURE: {head + tail!r} holds by itself")
    return head + _in(alphabet, word) + tail, head + word + tail


def _mask(body):
    """A reply with its fresh ids replaced by a word (what differs between
    two filings of the same words)."""
    if isinstance(body, dict):
        return {k: ("ID" if k in ("card_id", "report_id", "appeal_id",
                                  "receipt", "render_token")
                    and v is not None else _mask(v)) for k, v in body.items()}
    return body


def _masked_page(text, words):
    """A page with her echoed words, her link's token, a receipt and a
    short reference each replaced by a word."""
    text = text.replace(html.escape(words), "WORDS")
    text = re.sub(r"/ask/[A-Za-z0-9_-]{43}", "/ask/LINK", text)
    text = re.sub(r"/r/[A-Za-z0-9_-]{43}", "/r/RECEIPT", text)
    return re.sub(r"(<b>)[^<]*(</b>)", r"\1REF\2", text)


def _parts(words):
    """Her words as a reader would search for them: folded, four letters or
    more, and each raw word of four characters or more as she sent it."""
    return danger._words_of(words) | {
        w.lower() for w in words.split() if len(w) >= 4}


class StyledCapitalsThroughTheDoors(unittest.TestCase):
    """One class database; each test its own fictional campus, its doors
    and its worker on the application's role."""

    @classmethod
    def setUpClass(cls):
        cls.addClassCleanup(db_util.stop_db)
        db_util.start_db()
        cls.api = importlib.import_module("packages.spine.api.app")
        from packages.spine import worker
        from packages.spine.tests.local_tsa import _generate_local_tsa
        tsa = tempfile.mkdtemp(prefix="libration-1203-tsa-")
        cls.addClassCleanup(shutil.rmtree, tsa, True)
        _generate_local_tsa(tsa)
        # kept in a tuple: a function on the class would bind as a method
        cls.signer = (worker.assemble_signer({"SPINE_LOCAL_TSA_DIR": tsa})[0],)

    # ── a campus ─────────────────────────────────────────────────────────
    def _campus(self, tag):
        """A fresh fictional campus with an on-call contact; its doors and
        its worker run as the application's role."""
        gh.handoff_isolated_store_fixture(self)
        self.enterContext(mock.patch.dict(os.environ,
                                          {"SPINE_DATABASE_URL": APP_DSN}))
        self.app = psycopg.connect(APP_DSN, autocommit=True)
        self.addCleanup(self.app.close)
        self.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (db_util.TENANT,))
        who = self.app.execute("SELECT current_user").fetchone()[0]
        self.assertEqual(who, "spine_app", "FIXTURE: not the application")
        self.conn.execute(
            "INSERT INTO spine.oncall_contacts(tenant_id,contact_ref) "
            "VALUES(%s,%s) ON CONFLICT (tenant_id) DO NOTHING",
            (db_util.TENANT, "fictional-seat-1203-" + tag))
        return db_util.TENANT

    # ── reads (the owner's connection) ───────────────────────────────────
    def _one(self, sql, *params):
        return self.conn.execute(sql, params).fetchone()

    def _cards(self, words, tenant=None):
        return [r[0] for r in self.conn.execute(
            "SELECT card_id::text FROM spine.reports WHERE tenant_id = %s "
            "AND content_text = %s ORDER BY card_id",
            (tenant or db_util.TENANT, words)).fetchall()]

    def _card(self, words):
        rows = self._cards(words)
        self.assertEqual(len(rows), 1, f"FIXTURE: {words!r} not filed once")
        return rows[0]

    def _overlay_lane(self, card):
        return self._one(
            "SELECT c.overlay, r.intake_priority FROM spine.cards c JOIN "
            "spine.reports r ON (r.tenant_id, r.card_id) = (c.tenant_id, "
            "c.card_id) WHERE c.tenant_id = %s AND c.card_id = %s",
            db_util.TENANT, card)

    def _received(self, card):
        return self._one(
            "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'report.received'",
            db_util.TENANT, card)[0]

    def _page_count(self, card, tenant=None):
        return self._one(
            "SELECT count(*) FROM spine.event_staging WHERE tenant_id = %s "
            "AND card_id = %s AND literal = 'page.sent'",
            tenant or db_util.TENANT, card)[0]

    def _pages(self, tenant=None):
        """Every page of the campus and every staged `page.sent`."""
        tenant = tenant or db_util.TENANT
        return [r[0] for r in self.conn.execute(
            "SELECT to_jsonb(p) FROM spine.pages p WHERE tenant_id = %s",
            (tenant,)).fetchall()] + [r[0] for r in self.conn.execute(
                "SELECT payload FROM spine.event_staging WHERE tenant_id = %s "
                "AND literal = 'page.sent'", (tenant,)).fetchall()]

    def _queued(self, words):
        return self._one(
            "SELECT priority, not_before FROM spine.intake_overflow WHERE "
            "tenant_id = %s AND payload->>'content_text' = %s",
            db_util.TENANT, words)

    def _nothing_of_hers(self, blobs, held, numbers=()):
        """F-11: no part of her words (folded or as sent) and no part of
        her number in any of `blobs`."""
        for blob in blobs:
            text = danger._values(blob)
            for words in held:
                self.assertEqual({p for p in _parts(words) if p in text},
                                 set(), "a part of her words was kept")
            for number in numbers:
                self.assertNotIn(number[-7:], text,
                                 "a part of her number was kept")

    # ── acts ─────────────────────────────────────────────────────────────
    def _sms(self, number, words):
        self.assertTrue(" " in words.strip()
                        and not consent_commands.is_stop_all(words),
                        "FIXTURE: a body on the keyword path")
        r = self.client.post("/webhooks/sms/inbound", json={
            "from_number": number, "body": words})
        self.assertEqual(r.status_code, 200, r.text)
        return r.json()

    def _beat(self, tag, tenant=None):
        """One signed beat as the application's role, its clock the
        database's own, read and passed in."""
        from packages.spine import worker
        tenant = tenant or db_util.TENANT
        now = self._one("SELECT clock_timestamp()")[0]
        self.app.execute("SELECT set_config('app.tenant_id', %s, false)",
                         (tenant,))
        out = worker.beat(self.app, tenant_id=tenant, adapter=None,
                          sign=self.signer[0], now=now,
                          claimant="fictional-1203-" + tag)
        self.assertEqual(out["errors"], {}, out["errors"])

    def _seen_sms(self, words, answer):
        card = self._card(words)
        staged = self._received(card)
        return (answer, *self._overlay_lane(card), staged["tripwire"],
                staged["reserved_word"], self._page_count(card))

    @staticmethod
    def _held_sms(reply, pages=1, disposition="admitted"):
        return ({"reply": reply, "disposition": disposition,
                 "emergency_redirect": True}, "engaged", "tripwire_lexicon",
                {"version": _LEXICON_LABEL, "hit": True},
                {"version": _RESERVED_LABEL, "hit": False}, pages)

    @staticmethod
    def _let_go_sms(lane):
        return ({"reply": _MAIN_ORDINARY, "disposition": "admitted",
                 "emergency_redirect": False}, "none", lane,
                {"version": _LEXICON_LABEL, "hit": False},
                {"version": _RESERVED_LABEL, "hit": False}, 0)

    # ── 1. the SMS door: every kind of styled cry, and the converse ──────
    def test_1_SMS_styled_cries_get_their_plain_twins_reply_hold_lane_seal_and_page(self):
        """F-1, F-4, F-5, F-6, F-11, F-12. One pass, each text from its own
        number: English and Spanish cries in bold, in squared letters, in
        mixed case, with ’ and a combining accent; their plain twins mixed
        in; styled and plain texts with no entry. Then one signed beat.

        Red on the base: the styled cries get main's ordinary receipt."""
        self._campus("sms")
        acute = unicodedata.lookup("COMBINING ACUTE ACCENT")
        en = [_pair(BOLD, "There is a ", "FIRE", " in West Hall"),
              _pair(SQUARED, "There is a ", "FIRE", " in Cedar Hall"),
              (_in(BOLD, "G") + "unshot heard by Loop Hall",
               "Gunshot heard by Loop Hall"),
              (_in(SQUARED, "I") + "’" + _in(SQUARED, "M IN DA") + acute
               + _in(SQUARED, "NGER") + " by Birch Hall",
               "I’M IN DA" + acute + "NGER by Birch Hall")]
        es = [_pair(BOLD, "", "FUEGO", " en el dormitorio"),
              _pair(SQUARED, "", "NO PUEDO RESPIRAR", " en Elm Hall")]
        # three halls: one sentence three times would be a burst (main's)
        let_go = {"The " + _in(BOLD, "LAMP") + " in Loop Hall is out":
                  "lep_low_confidence",
                  "The " + _in(SQUARED, "LAMP") + " in Oak Hall is out":
                  "normal",
                  "The LAMP in Cedar Hall is out": "normal"}
        expected = {}
        for styled, plain in en:
            expected[styled] = expected[plain] = self._held_sms(_MAIN_ADMITTED)
        for styled, plain in es:
            expected[styled] = expected[plain] = self._held_sms(
                _BILINGUAL_ADMITTED)
        for words, lane in let_go.items():
            expected[words] = self._let_go_sms(lane)
        order = list(expected)
        numbers = list(danger._numbers(1))[:len(order)]
        answers = {w: self._sms(n, w) for n, w in zip(numbers, order)}
        self._beat("sms")
        self.assertEqual({w: self._seen_sms(w, answers[w]) for w in order},
                         expected)
        held = [w for w in order if w not in let_go]
        self._nothing_of_hers([self._received(self._card(w)) for w in held],
                              held)
        self._nothing_of_hers(self._pages(), held, numbers)
        self.assertEqual(len(gh.cutc_pages(self)), len(held),
                         "the on-call was not paged once per held card")

    # ── 2. three identical squared cries inside one burst window ─────────
    def test_2_three_identical_squared_cries_in_one_burst_are_each_held_and_paged(self):
        """F-7: three identical squared cries from three unverified numbers,
        three identical plain cries, and three identical ordinary texts,
        interleaved, under the cap. The third ordinary text is collapsed
        into the queue (the window was live throughout); no cry is.

        Red on the base: the third squared cry is collapsed and deferred."""
        self._campus("burst")
        styled, _ = _pair(SQUARED, "There is a ", "FIRE", " in Loop Hall")
        plain = "There is a FIRE in Oak Hall"
        lamp = "The fictional lamp in Oak Hall is out"
        numbers = iter(danger._numbers(10))
        sent = []
        for _ in range(3):
            for words in (lamp, styled, plain):
                n = next(numbers)
                sent.append((n, words, self._sms(n, words)))
        self.assertEqual(
            [a for _n, w, a in sent if w == lamp][2],
            {"reply": _ORDINARY_QUEUED, "disposition": "queued",
             "emergency_redirect": False},
            "FIXTURE: the burst window did not hold for the whole run")
        self.assertIsNotNone(self._queued(lamp)[1],
                             "FIXTURE: the collapsed text was not deferred")
        self.assertEqual(
            [(w, a) for _n, w, a in sent if w != lamp],
            [(w, {"reply": _MAIN_ADMITTED, "disposition": "admitted",
                  "emergency_redirect": True})
             for _n, w, _a in sent if w != lamp])
        self.assertIsNone(self._queued(styled), "a styled cry was queued")
        self._beat("burst")
        for words in (styled, plain):
            cards = self._cards(words)
            self.assertEqual(
                [(*self._overlay_lane(c), self._received(c)["tripwire"],
                  self._page_count(c)) for c in cards],
                [("engaged", "tripwire_lexicon",
                  {"version": _LEXICON_LABEL, "hit": True}, 1)] * 3, words)
        self._nothing_of_hers(self._pages(), [styled, plain],
                              [n for n, _w, _a in sent])

    # ── 3. past the cap ──────────────────────────────────────────────────
    def _to_cap(self, number):
        """Distinct ordinary texts until one is queued (bound 25)."""
        self.assertEqual(damper.ADMISSION["unverified_per_window"], 20,
                         "FIXTURE: the cap moved")
        for k in range(25):
            lamp = f"The fictional lamp number {uuid.uuid4().hex} is out"
            if self._sms(number, lamp)["disposition"] == "queued":
                return
        self.fail("FIXTURE: 25 distinct texts never reached the cap")

    def test_3_past_the_cap_a_styled_cry_waits_in_the_emergency_lane_and_drains_held_and_paged(self):
        """F-7: past the cap a styled cry is queued in the emergency lane,
        never deferred, told the queued redirect, and drains held and paged,
        as its plain twin; a Spanish one is told in Spanish too.

        Red on the base: the styled cry is queued outside the emergency
        lane with the ordinary queued reply."""
        self._campus("cap")
        self._to_cap("+12015550180")
        en = _pair(BOLD, "There is a ", "FIRE", " in Birch Hall")
        es = _pair(SQUARED, "", "FUEGO", " en el cuarto de Birch Hall")
        ordinary = "The fictional bench by Birch Hall is wobbly"
        replies = {en[0]: _MAIN_QUEUED, en[1]: _MAIN_QUEUED,
                   es[0]: _BILINGUAL_QUEUED, es[1]: _BILINGUAL_QUEUED,
                   ordinary: _ORDINARY_QUEUED}
        answers = {w: self._sms(n, w)
                   for n, w in zip(danger._numbers(30), replies)}
        self.assertEqual(answers, {w: {"reply": r, "disposition": "queued",
                                       "emergency_redirect": w != ordinary}
                                   for w, r in replies.items()})
        lanes = {w: self._queued(w) for w in replies}
        self.assertNotEqual(lanes[ordinary][0], "tripwire_lexicon",
                            "FIXTURE: the ordinary control's lane")
        self.assertEqual(lanes, {w: ("tripwire_lexicon", None)
                                 if w != ordinary else lanes[ordinary]
                                 for w in replies})
        landed = damper.drain_overflow(self.app, tenant_id=db_util.TENANT,
                                       source_channel="member_sms", limit=50)
        self.assertGreaterEqual(len(landed), len(replies),
                                "FIXTURE: the queue did not drain")
        self._beat("cap")
        self.assertEqual(
            {w: (*self._overlay_lane(self._card(w)),
                 self._page_count(self._card(w))) for w in replies},
            {w: ("engaged", "tripwire_lexicon", 1) if w != ordinary
             else ("none", lanes[ordinary][0], 0) for w in replies})

    # ── 4. a styled cry inside its plain twin's window ───────────────────
    def test_4_a_styled_cry_inside_its_plain_twins_window_in_both_orders_from_one_number_and_two(self):
        """F-8: for each of six halls, two cries inside one window: plain
        then plain, plain then styled, styled then plain; from one number
        and from two. Each styled scenario is answered, held and paged as
        the plain one with the same numbers.

        Red on the base: a styled cry gets the ordinary receipt."""
        self._campus("window")
        numbers = iter(danger._numbers(40))
        runs = {}
        for halls, two in ((("Cedar", "Loop", "West"), False),
                           (("Birch", "Elm", "Oak"), True)):
            for hall, order in zip(halls, ("PP", "PS", "SP")):
                styled, plain = _pair(BOLD, "There is a ", "FIRE",
                                      f" in {hall} Hall")
                first = next(numbers)
                pair = (first, next(numbers) if two else first)
                texts = [styled if o == "S" else plain for o in order]
                runs[(order, two)] = (texts, pair, [
                    self._sms(n, w) for n, w in zip(pair, texts)])
        self._beat("window")

        def outcome(texts, answers):
            cards = sorted({c for w in set(texts) for c in self._cards(w)})
            return (answers, sorted((*self._overlay_lane(c),
                                     self._page_count(c)) for c in cards))
        seen = {k: outcome(t, a) for k, (t, _p, a) in runs.items()}
        for two in (False, True):
            self.assertEqual(seen[("PP", two)], (
                [{"reply": _MAIN_ADMITTED, "disposition": "admitted",
                  "emergency_redirect": True}] * 2,
                [("engaged", "tripwire_lexicon", 1)] * 2),
                "FIXTURE: two plain cries")
            for order in ("PS", "SP"):
                self.assertEqual(seen[(order, two)], seen[("PP", two)],
                                 (order, two))
        self._nothing_of_hers(
            self._pages(), [w for t, _p, _a in runs.values() for w in t],
            [n for _t, p, _a in runs.values() for n in p])

    # ── 5. a campus that is not fictional ────────────────────────────────
    def test_5_on_a_campus_that_is_NOT_FICTIONAL_a_styled_Spanish_cry_gets_mains_English_reply_alone(self):
        """F-9: the hold does not depend on the campus's flag, and the
        unseated Spanish DRAFT does not reach a campus that is not
        fictional: the styled Spanish cry, its twin and a styled English cry
        are held, laned and sealed with main's English reply alone. No beat:
        on main the emergency handoff unit refuses a campus that is not
        fictional ("This handoff unit serves the fictional enclosure
        only."), for the plain twin as for the styled one, so nobody is
        paged there for either.

        Red on the base: the styled cries get the ordinary receipt."""
        self._campus("real")
        flip = ("UPDATE spine.tenants SET synthetic = %s WHERE tenant_id = %s "
                "RETURNING tenant_id")
        self.assertIsNotNone(self._one(flip, False, db_util.TENANT),
                             "FIXTURE: no campus")
        self.addCleanup(self.conn.execute, flip, (True, db_util.TENANT))
        es = _pair(SQUARED, "Por favor ", "FUEGO", " en el dormitorio")
        en = _pair(BOLD, "", "GUNSHOT", " near Loop Hall")
        words = [*es, en[0]]
        answers = {w: self._sms(n, w)
                   for n, w in zip(danger._numbers(60), words)}
        self.assertEqual({w: self._seen_sms(w, answers[w]) for w in words},
                         {w: self._held_sms(_MAIN_ADMITTED, pages=0)
                          for w in words},
                         "the hold depends on the campus, or unseated words "
                         "reached a campus that is not fictional")

    # ── 6. one campus, not another ───────────────────────────────────────
    def test_6_a_styled_cry_to_one_campus_is_held_and_paged_on_that_campus_only(self):
        """F-9, F-11: a styled cry to campus A, its plain twin to campus B;
        a beat on each. Each campus holds and pages its own text once and
        has no card, no page of the other's.

        Red on the base: campus A's styled cry is not held."""
        a = self._campus("one-a")
        conn_a, app_a = self.conn, self.app
        styled, plain = _pair(BOLD, "There is a ", "FIRE", " in Elm Hall")
        with mock.patch.dict(os.environ, {"SPINE_TENANT_ID": a}):
            sent_a = self._sms("+12015550170", styled)
        b = self._campus("one-b")
        self.assertNotEqual(a, b, "FIXTURE: one campus")
        sent_b = self._sms("+12015550171", plain)
        self.assertEqual((sent_a, sent_b), ({
            "reply": _MAIN_ADMITTED, "disposition": "admitted",
            "emergency_redirect": True},) * 2)
        self._beat("one-b", b)
        self.app, self.conn = app_a, conn_a
        self._beat("one-a", a)

        def where(tenant):
            mine = {w: [(*self._one(
                "SELECT c.overlay, r.intake_priority FROM spine.cards c "
                "JOIN spine.reports r USING (tenant_id, card_id) WHERE "
                "c.tenant_id = %s AND c.card_id = %s", tenant, c),
                self._page_count(c, tenant)) for c in self._cards(w, tenant)]
                for w in (styled, plain)}
            pages = self.conn.execute(
                "SELECT count(*) FROM spine.pages WHERE tenant_id = %s AND "
                "subject_kind = 'emergency_handoff'", (tenant,)).fetchone()[0]
            return mine, pages
        self.assertEqual(
            (where(a), where(b)),
            (({styled: [("engaged", "tripwire_lexicon", 1)], plain: []}, 1),
             ({styled: [], plain: [("engaged", "tripwire_lexicon", 1)]}, 1)))
        self._nothing_of_hers(self._pages(a) + self._pages(b),
                              [styled, plain], ["+12015550170", "+12015550171"])

    # ── 7. the web report door ───────────────────────────────────────────
    def test_7_a_styled_WEB_report_is_redirected_held_laned_and_paged_as_its_twin(self):
        """F-10, F-12: `POST /api/reports`: each styled cry's reply (ids
        aside), hold, lane, sealed verdict and page equal its plain twin's;
        a styled text with no entry is not redirected, held or paged, in
        main's lane.

        Red on the base: the styled report's `emergency_redirect` is
        false."""
        self._campus("web")
        twins = [_pair(BOLD, "There is a ", "FIRE", " in the Loop Hall lab"),
                 _pair(SQUARED, "", "HUMO", " en la biblioteca de Elm Hall")]
        benign = "The " + _in(BOLD, "LAMP") + " in the Loop Hall lab is out"
        filed = {}
        for words in [w for t in twins for w in t] + [benign]:
            r = self.client.post("/api/reports", json={"content_text": words})
            self.assertEqual(r.status_code, 200, r.text)
            filed[words] = r.json()
        for words, out in filed.items():
            if words != benign:
                done = self.client.post(
                    f"/api/reports/{out['report_id']}/deflection-rendered",
                    json={"render_token": out["render_token"]})
                self.assertEqual((done.status_code, done.json()),
                                 (200, {"sealed": True,
                                        "already_sealed": False}))
        gh.handoff_fold(self)
        self._beat("web-1")
        self._beat("web-2")

        def seen(words):
            card = filed[words]["card_id"]
            staged = self._received(card)
            return (_mask(filed[words]), *self._overlay_lane(card),
                    "reserved_word" in staged, staged["tripwire"],
                    self._page_count(card))
        expected = (_mask(filed[twins[0][1]]) | {"emergency_redirect": True},
                    "contact_attempted", "tripwire_lexicon", False,
                    {"version": _LEXICON_LABEL, "hit": True}, 1)
        self.assertEqual(
            {w: seen(w) for t in twins for w in t},
            {w: expected for t in twins for w in t})
        self.assertEqual(seen(benign), (
            _mask(filed[twins[0][1]]) | {"emergency_redirect": False},
            "none", "lep_low_confidence", False,
            {"version": _LEXICON_LABEL, "hit": False}, 0))
        held = [w for t in twins for w in t]
        self._nothing_of_hers(
            [self._received(filed[w]["card_id"]) for w in held]
            + self._pages(), held)

    # ── 8. the ask door ──────────────────────────────────────────────────
    def test_8_the_ASK_door_gives_a_styled_cry_its_twins_guidance_on_both_routes(self):
        """F-10, F-12: `POST /ask` and `POST /ask/report`: the page (her
        words, link, receipt and reference aside) equals the plain twin's
        and leads with the guidance; the request's recorded verdict, the
        filed card's hold, lane, seal and page equal the twin's. A styled
        text with no entry gets no guidance.

        Red on the base: the styled page has no guidance."""
        self._campus("ask")
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        styled, plain = _pair(BOLD, "Someone ", "COLLAPSED",
                              " in the Loop Hall library")
        benign = "Who keeps the " + _in(BOLD, "RECORDS") + " of Loop Hall?"
        guidance = f"<h1>{html.escape(receipt_door.DEFLECTION_HEADING)}</h1>"

        def ask(route, words):
            self.client.cookies.clear()
            r = self.client.post(route, data={"words": words})
            return r.status_code, _masked_page(r.text, words)
        asked = {w: ask("/ask", w) for w in (styled, plain, benign)}
        self.assertEqual(asked[styled], asked[plain])
        self.assertEqual((asked[plain][0], guidance in asked[plain][1],
                          asked[benign][0], guidance in asked[benign][1]),
                         (200, True, 200, False))
        self.assertEqual(
            {w: self._one("SELECT tripwire FROM spine.record_requests WHERE "
                          "tenant_id = %s AND words = %s",
                          db_util.TENANT, w)[0] for w in asked},
            {styled: True, plain: True, benign: False})
        reported = {w: ask("/ask/report", w) for w in (styled, plain)}
        self.assertEqual(reported[styled], reported[plain])
        self.assertEqual((reported[plain][0], guidance in reported[plain][1]),
                         (200, True))
        self._beat("ask-1")
        self._beat("ask-2")
        self.assertEqual(
            {w: (*self._overlay_lane(self._card(w)),
                 self._received(self._card(w))["tripwire"],
                 self._page_count(self._card(w))) for w in reported},
            {w: ("contact_attempted", "tripwire_lexicon",
                 {"version": _LEXICON_LABEL, "hit": True}, 1)
             for w in reported})

    # ── 9 and 10. a contest on a closed card (DD-009) ────────────────────
    def _closed(self):
        """Her calm report, closed by a seat as not the campus's: her
        receipt and her card."""
        tag = uuid.uuid4().hex[:12]
        filed = self.client.post("/api/reports", json={
            "content_text": f"Cracked plaster near the fictional {tag} hall "
                            "stairs."})
        self.assertEqual(filed.status_code, 200, filed.text)
        out = filed.json()
        self.client.cookies.clear()
        gh.handoff_login(self)
        try:
            closed = self.client.post(
                f"/api/console/cards/{out['card_id']}/not-campus",
                json={"reason": "Fictional: not this campus."})
        finally:
            self.client.cookies.clear()
        self.assertEqual(closed.status_code, 200, closed.text)
        return out

    def _contest(self, door, her, words):
        """Her contest through one of the two doors; what she is given."""
        if door == "page":
            r = self.client.post(f"/r/{her['receipt']}", data={"why": words})
            self.assertEqual(r.status_code, 200, r.text)
            return r.text
        r = self.client.post("/api/reports", json={
            "content_text": words, "appeal": {"receipt": her["receipt"]}})
        self.assertEqual(r.status_code, 200, r.text)
        out = r.json()
        born = out.get("emergency_report")
        if born:
            done = self.client.post(
                f"/api/reports/{born['report_id']}/deflection-rendered",
                json={"render_token": born["render_token"]})
            self.assertEqual(done.status_code, 200, done.text)
        return _mask(out)

    def _born(self, her, texts):
        """The cards born of her contest(s): (overlay, lane, sealed verdict,
        pages) of each, and the appeals opened on her closed card with the
        verdict each sealed."""
        born = [c for w in set(texts) for c in self._cards(w)
                if c != her["card_id"]]
        appeals = [r[0] for r in self.conn.execute(
            "SELECT payload->'tripwire' FROM spine.event_staging WHERE "
            "tenant_id = %s AND card_id = %s AND literal = 'appeal.opened'",
            (db_util.TENANT, her["card_id"])).fetchall()]
        return (sorted((*self._overlay_lane(c), self._received(c)["tripwire"],
                        self._page_count(c)) for c in born), appeals)

    def test_9_a_styled_CONTEST_on_a_closed_card_reaches_the_on_call_through_both_doors_as_its_twin(self):
        """F-10: through her receipt page (`POST /r/{receipt}`) and the
        report door's JSON contest, a styled emergency on a closed card is
        given what its twin is given (the seated 911 page; the JSON reply,
        ids aside), births one card held in the emergency lane, seals the
        hit and is paged once.

        Red on the base: no card is born of the styled contest."""
        self._campus("contest")
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        twins = {door: _pair(BOLD, "There is now a ", "FIRE",
                             f" beside the fictional {place}")
                 for door, place in (("page", "bench"), ("json", "fountain"))}
        given, hers = {}, {}
        for door, (styled, plain) in twins.items():
            for words in (styled, plain):
                hers[(door, words)] = her = self._closed()
                given[(door, words)] = self._contest(door, her, words)
        self._beat("contest-1")
        self._beat("contest-2")
        self.assertEqual(given[("page", twins["page"][1])],
                         receipt_door.deflection_page(queued=False))
        json_plain = given[("json", twins["json"][1])]
        self.assertIs(json_plain["emergency_redirect"], True)
        self.assertIsNotNone(json_plain["emergency_report"],
                             "FIXTURE: the plain contest births no card")
        sealed = {"version": _LEXICON_LABEL, "hit": True}
        for door, (styled, plain) in twins.items():
            self.assertEqual(given[(door, styled)], given[(door, plain)], door)
            self.assertEqual(
                {w: self._born(hers[(door, w)], [w]) for w in (styled, plain)},
                {w: ([("contact_attempted", "tripwire_lexicon", sealed, 1)],
                     [sealed]) for w in (styled, plain)}, door)

    def test_10_a_contest_REPEATED_in_styled_letters_is_one_emergency_and_one_page(self):
        """F-10: her plain contest repeated in styled letters, and the
        reverse, inside the burst, through her receipt page: one appeal,
        one emergency card, one page, as two plain repeats are.

        Red on the base: the styled one alone is no emergency."""
        self._campus("repeat")
        self.enterContext(mock.patch.dict(
            damper.ADMISSION, {"unverified_per_window": 500}))
        seen = {}
        for order, place in (("PP", "stairwell"), ("PS", "lobby"),
                             ("SP", "garage")):
            styled, plain = _pair(SQUARED, "There is now a ", "FIRE",
                                  f" in the fictional {place}")
            self.assertEqual(damper.content_key(styled),
                             damper.content_key(plain),
                             "FIXTURE: the twins are not one repeat")
            order = tuple(styled if o == "S" else plain for o in order)
            her = self._closed()
            for words in order:
                self.assertEqual(self._contest("page", her, words),
                                 receipt_door.deflection_page(queued=False))
                held = self.conn.execute(
                    "UPDATE intake_meta.content_keys SET expires_at = now() + "
                    "interval '1 hour' WHERE tenant_id = %s AND "
                    "source_channel = %s AND content_key = %s RETURNING 1",
                    (db_util.TENANT, f"appeal:{her['report_id']}",
                     damper.content_key(words))).fetchall()
                self.assertEqual(len(held), 1, "FIXTURE: no content key")
            seen[order] = her, order
        self._beat("repeat-1")
        self._beat("repeat-2")
        sealed = {"version": _LEXICON_LABEL, "hit": True}
        self.assertEqual(
            [self._born(her, o) for her, o in seen.values()],
            [([("contact_attempted", "tripwire_lexicon", sealed, 1)],
              [sealed])] * 3)


if __name__ == "__main__":
    unittest.main()
