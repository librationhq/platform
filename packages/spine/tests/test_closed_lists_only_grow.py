"""THE CLOSED LISTS ONLY GROW (#923): a law over the migrations, anchored to the database they build.

Four closed lists live in CHECKs a migration restates WHOLE (page subject kinds, typed send-policy keys, card-free
event literals, each page kind's retiring act), so two changes written against one main each restate a list without the other's new entry, and the
second to land removes the first's in silence. Each restatement, in file order, keeps every entry of the one before
(a literal; for send_policy a key) and, comments and white space set aside, every send_policy arm (a top-level OR
disjunct) unchanged, unless the migration declares the change on a line of its own:
    -- CLOSED-LIST CHANGE: <constraint>: '<entry>': <reason>
A declaration or a pin that names no change its migration makes is red (a stale excuse). A misreading of the text is
caught by PostgreSQL: the last restatement must hold exactly the live constraint's literals and arms. A list renamed,
dropped and not re-added, or moved to a lookup table, a domain or an enum ends in one sentence saying what to do.
CANNOT SEE: dynamic SQL (the anchor names it) or a kind no list ever admitted (the writer's own test inserts it).
"""
import pathlib
import re
import sys
import tempfile
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[3]))
import psycopg  # noqa: E402

from packages.spine.tests import db_util  # noqa: E402
from packages.spine.tests.sqltext import strip_comments  # noqa: E402

MIGRATIONS = pathlib.Path(__file__).resolve().parents[3] / "db" / "migrations"
#: name -> (table, the column whose unnamed CHECK in CREATE TABLE first made it, the key column whose arms are held)
LISTS = {"pages_subject_kind_check": ("spine.pages", "subject_kind", None),
         "send_policy_value_is_typed": ("spine.send_policy", None, "policy_key"),
         "card_scope": ("spine.events", None, None),
         "pages_retired_act_is_its_kinds": ("spine.pages", None, "subject_kind")}
#: What history already changed on purpose, each read in its migration: (constraint, migration, entry) -> reason.
PINNED = {("card_scope", "0003_cards_and_tuple.sql", "access"):
          "F-3 of the slice-2 review, decided in 0003's header: the card-free exemption narrows from the whole "
          "`access` namespace to a literal-granular list, which 0003 restates whole"}
DECLARED = re.compile(r"^\s*--\s*CLOSED-LIST CHANGE:\s*(\w+):\s*'((?:[^']|'')*)':\s*(\S.*)$", re.M)
LIT = r"'(?:[^']|'')*'"
WHAT_TO_DO = ("keep the list a CHECK of that name, restated whole in the migration that changes it, or change this "
              "test's LISTS in the same pull request")


def _scan(text, i=0):
    """(index, depth) of each character from `i` outside literals, the depth counted after a "(" and before a ")"."""
    depth, quoted = 0, False
    for j in range(i, len(text)):
        quoted ^= text[j] == "'"
        if not quoted and text[j] != "'":
            depth += text[j] == "("
            yield j, depth
            depth -= text[j] == ")"


def _close(text, i):
    return next((j for j, d in _scan(text, i) if text[j] == ")" and d == 1), -1)


def _unwrap(body):
    body = body.strip()
    while body.startswith("(") and _close(body, 0) == len(body) - 1:
        body = body[1:-1].strip()
    return body


def _arms(body):
    """The top-level OR disjuncts of a CHECK body, each unwrapped, white space outside its literals removed."""
    body = _unwrap(body)
    cuts = [j for j, d in _scan(body) if d == 0 and body[j:j + 2].upper() == "OR"
            and not re.match(r"[\w.]", body[j - 1:j]) and not re.match(r"\w", body[j + 2:j + 3])]
    arms = [body[a:b] for a, b in zip([0] + [j + 2 for j in cuts], cuts + [len(body)])]
    return ["".join(p if i % 2 else re.sub(r"\s+", "", p) for i, p in enumerate(re.split("(" + LIT + ")", _unwrap(a))))
            for a in arms]


def _literals(text):
    return {m[1:-1].replace("''", "'") for m in re.findall(LIT, text)}


def _entries(body, key):
    """A keyed list's entries are the keys its arms compare; any other list's are all its literals."""
    if key is None:
        return _literals(body)
    return set().union(*(_literals(m[1] or m[2]) for m in re.finditer(
        key + r"\s*(?:=\s*(" + LIT + r")|IN\s*(\([^)]*\)))", body, re.I)))


def history(directory=MIGRATIONS):
    """Each list's restatements [(migration, entries, arms, literals)] in file order, the declarations, the sentences."""
    steps, declared, loud = {name: [] for name in LISTS}, {}, []
    for path in sorted(directory.glob("[0-9]*.sql")):
        raw = path.read_text(encoding="utf-8")
        code = strip_comments(raw)
        for d in DECLARED.finditer(raw):
            declared[(d[1], path.name, d[2].replace("''", "'"))] = d[3]
        for name, (table, column, key) in LISTS.items():
            n = re.escape(name)
            events = [(m.end() - 1, bool(m[1])) for m in re.finditer(r"\b(?:DROP\s+CONSTRAINT\s+(?:IF\s+EXISTS\s+)?\"?"
                      + n + r"\b|(CONSTRAINT\s+\"?" + n + r"\"?\s+CHECK\s*\())", code, re.I)]
            for t in re.finditer(r"\bCREATE\s+TABLE\s+" + re.escape(table) + r"\s*\(", code, re.I) if column else ():
                c = re.search(r",\s*" + column + r"\s[^,]*?\bCHECK\s*\(", "," + code[t.end():_close(code, t.end() - 1)])
                events += [(t.end() + c.end() - 2, True)] if c else []
            if re.search(r"\bRENAME\s+CONSTRAINT\s+\"?" + n + r"\b", code, re.I):
                loud.append(f"{path.name} renames {name}: {WHAT_TO_DO}")
            for at, added in sorted(events):
                body = code[at + 1:_close(code, at)]
                steps[name] += [(path.name, _entries(body, key), _arms(body), _literals(body))] if added else []
            if events and not max(events)[1]:
                loud.append(f"{path.name} drops {name} and does not restate it (restated under another name, or moved "
                            f"to a lookup table, a domain or an enum?): {WHAT_TO_DO}")
    return steps, declared, loud


def judge(directory=MIGRATIONS, pinned=PINNED):
    """Every sentence that makes the law red, and the history it read."""
    steps, declared, loud = history(directory)
    found = {}
    for name, seq in steps.items():
        for (was, before, arms_before, _), (now, after, arms_after, _) in zip(seq, seq[1:]):
            for entry in before - after:
                found[(name, now, entry)] = f"{now} restates {name} without '{entry}', which {was} has"
            for arm in [a for a in arms_before if a not in arms_after] if LISTS[name][2] else ():
                for entry in _entries(arm, LISTS[name][2]) or {"(an arm naming no key)"}:
                    found.setdefault((name, now, entry), f"{now} restates {name} with the arm for '{entry}' changed "
                                                         f"or dropped from {was}'s")
    excused = {**pinned, **declared}
    red = [f"{why}; if that is meant, declare it in {k[1]}: -- CLOSED-LIST CHANGE: {k[0]}: '{k[2]}': <reason>"
           for k, why in sorted(found.items()) if k not in excused]
    red += [f"{k[1]}: the change {'pinned' if k in pinned else 'declared'} for {k[0]} '{k[2]}' names no change that "
            "migration makes (a stale excuse): remove it" for k in sorted(excused) if k not in found]
    return loud + red, steps


def anchor(cur, steps):
    """The last restatement read from text against the live constraint as the catalog prints it."""
    said = []
    for name, (table, _, _) in LISTS.items():
        cur.execute("SELECT pg_get_constraintdef(oid) FROM pg_constraint WHERE conname = %s "
                    "AND conrelid = %s::regclass", (name, table))
        row = cur.fetchone()
        if row is None or not steps[name]:
            said.append(f"the live database has no {name} on {table}, or no migration restates it: {WHAT_TO_DO}")
            continue
        live = row[0][row[0].index("(") + 1:_close(row[0], row[0].index("("))]
        migration, _, arms, literals = steps[name][-1]
        if _literals(live) != literals or len(_arms(live)) != len(arms):
            said.append(f"{name}: {migration}'s text reads as {sorted(literals)} in {len(arms)} arms, the database "
                        f"holds {sorted(_literals(live))} in {len(_arms(live))}: the reader misread the text")
    return said


class TheHistoryOnlyGrows(unittest.TestCase):
    """The text alone, so it names the loss even when a migration it reads cannot be applied."""
    def test_every_RESTATEMENT_keeps_what_the_one_before_it_had(self):
        red, steps = judge()
        for name, seq in steps.items():
            was = [(None, set())] + seq
            print(f"\n#923 {name}: " + "; ".join(f"{m[:4]} +{sorted(e - p[1])}" + (f" -{sorted(p[1] - e)}" if p[1] - e
                  else "") + (f" ({len(a)} arms)" if LISTS[name][2] else "") for p, (m, e, a, _) in zip(was, seq)),
                  file=sys.stderr)
        self.assertFalse(red, "\n".join(red))


class TheLastRestatementIsTheLiveList(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        db_util.start_db()
        steps = judge()[1]
        last = {n: seq[-1] for n, seq in steps.items()}
        with psycopg.connect(db_util.DSN) as conn, conn.cursor() as cur:
            cls.anchored = anchor(cur, steps)
            cls.lost_arm = anchor(cur, {n: [(m, e, a[:-1], lit)] for n, (m, e, a, lit) in last.items()})
            cls.lost_literal = anchor(cur, {n: [(m, e, a, set(sorted(lit)[1:]))] for n, (m, e, a, lit) in last.items()})
            cls.unread = anchor(cur, {n: [] for n in LISTS})
            cur.execute("ALTER TABLE spine.pages RENAME CONSTRAINT pages_subject_kind_check TO planted_name")
            cls.renamed = anchor(cur, steps)
            conn.rollback()

    def test_the_LAST_restatement_read_from_text_is_the_LIVE_list(self):
        self.assertFalse(self.anchored, "\n".join(self.anchored))

    def test_a_MISREAD_of_the_text_or_a_LIVE_list_gone_is_RED(self):
        for said in (self.lost_arm, self.lost_literal):
            self.assertEqual(sum("misread" in s for s in said), 4, said)
        self.assertEqual(sum("or no migration restates it" in s for s in self.unread), 4, self.unread)
        self.assertTrue(len(self.renamed) == 1 and "no pages_subject_kind_check" in self.renamed[0], self.renamed)


K, J = "(policy_key = 'k' AND value ? 'm')", "(policy_key IN ('j', 'i') AND value ? 'n')"
BASE = ("CREATE TABLE spine.pages (page_id uuid, subject_kind text NOT NULL CHECK (subject_kind IN ('a', 'b')));\n"
        f"ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK (\n    {K} OR {J});\n")


def pages(*kinds, name="pages_subject_kind_check"):
    return (f"ALTER TABLE spine.pages DROP CONSTRAINT {name};\nALTER TABLE spine.pages ADD CONSTRAINT {name} CHECK ("
            f"subject_kind IN ({', '.join(f"'{k}'" for k in kinds)}));\n")


def policy(*arms):
    return ("ALTER TABLE spine.send_policy DROP CONSTRAINT IF EXISTS send_policy_value_is_typed;\n"
            f"ALTER TABLE spine.send_policy ADD CONSTRAINT send_policy_value_is_typed CHECK ({' OR '.join(arms)});\n")


class ThePlantedMigrations(unittest.TestCase):
    def judge(self, *later, pinned=None):
        with tempfile.TemporaryDirectory() as root:
            for i, text in enumerate((BASE,) + later):
                (pathlib.Path(root) / f"{i + 1:04d}_planted.sql").write_text(text, encoding="utf-8")
            return judge(pathlib.Path(root), pinned or {})[0]

    def one(self, said, *later, pinned=None):
        red = self.judge(*later, pinned=pinned)
        self.assertTrue(len(red) == 1 and re.search(said, red[0]), red)

    def test_A_then_B_and_B_then_A_are_RED_naming_the_entry_the_list_and_both_files(self):
        for first, second in (("x", "y"), ("y", "x")):
            with self.subTest(first=first):
                self.one(f"0003_planted.sql restates pages_subject_kind_check without '{first}', which "
                         "0002_planted.sql has", pages("a", "b", first), pages("a", "b", second))

    def test_the_CONTROL_where_the_second_restates_the_first_too_is_GREEN(self):
        second = pages("b", "x", "a", "y", name='"pages_subject_kind_check"')
        self.assertEqual(self.judge(pages("a", "b", "x"), "-- B\n" + second,
                                    policy(K.replace(" ", "\n  "), J, "(policy_key = 'z')")), [])

    def test_a_DECLARED_removal_is_GREEN_the_same_undeclared_is_RED_and_a_STALE_excuse_is_RED(self):
        declared = "".join(f"-- CLOSED-LIST CHANGE: pages_subject_kind_check: '{e}': planted\n" for e in ("b", "c''s"))
        self.assertEqual(self.judge(pages("a", "b", "c''s"), declared + pages("a")), [])
        self.one("without 'b'", pages("a"))
        stale = declared.splitlines(True)[0] + pages("a", "b", "x")
        self.one("declared for pages_subject_kind_check 'b' names no change", stale)
        self.one("pinned for card_scope 'a'", pages("a", "b"), pinned={("card_scope", "0002_planted.sql", "a"): "-"})

    def test_an_ARM_changed_or_dropped_is_RED_by_its_keys_and_an_OR_in_a_word_or_literal_cuts_none(self):
        self.one("the arm for 'k' changed or dropped", policy("(policy_key = 'k' AND value ? 'q')", J))
        self.one(r"the arm for '\(an arm naming no key\)'", policy(K, J, "(value ? 'w')"), policy(K, J))
        self.assertEqual(sorted(re.search("without '(.)'", r)[1] for r in self.judge(policy(K))), ["i", "j"])
        self.assertEqual(_arms("(a = 'x OR (y') OR (b IN (1) OR c) OR ordinal = 1 or x.or = 2"),
                         ["a='x OR (y'", "bIN(1)ORc", "ordinal=1", "x.or=2"])

    def test_a_RENAME_a_NEW_NAME_a_LOOKUP_TABLE_or_a_DROP_each_end_in_one_sentence(self):
        for text in ("ALTER TABLE spine.pages RENAME CONSTRAINT pages_subject_kind_check TO kinds;\n",
                     pages("a", "b").replace("ADD CONSTRAINT pages_subject_kind_check", "ADD CONSTRAINT kinds"),
                     'ALTER TABLE spine.pages DROP CONSTRAINT "pages_subject_kind_check";\n'
                     "CREATE TABLE spine.page_kinds (kind text PRIMARY KEY);\n",
                     "ALTER TABLE spine.send_policy DROP CONSTRAINT IF EXISTS send_policy_value_is_typed;\n"):
            with self.subTest(text):
                self.one(r"(renames|drops) (pages_subject_kind_check|send_policy_value_is_typed).*keep the list a "
                         "CHECK of that name", text)


if __name__ == "__main__":
    unittest.main()
