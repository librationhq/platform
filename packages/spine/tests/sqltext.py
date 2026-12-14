"""Strip SQL comments WITHOUT being fooled by what merely looks like one.

Born from a real regression (0008's fourth door). Two laws in this repo
scan migration text for shapes — L6's weakening tripwire and the claim
order's ARRAY literal — and both first stripped comments with

    re.sub(r"--[^\n]*|/\\*.*?\\*/", "", sql, flags=re.S)

which does not know a comment from a string. A single migration line

    INSERT INTO … VALUES ('0009', 'pending -- computed by the harness');
    ALTER TABLE spine.reports ALTER COLUMN provenance DROP NOT NULL;

hides the DROP NOT NULL from the tripwire — the `--` lives inside a
STRING LITERAL, so PostgreSQL executes the rest of the line while the
regex deletes it. The commit that introduced that strip defended it with
"a comment weakens nothing", which is true of comments and false of the
regex that thought it had found one. Under v1.20 that made a weakening
unreviewable, which is the campaign-P0 shape.

So this is a scanner, not a pattern: it tracks quoted strings ('' escape
included), C-style escape strings (E'...' / e'...' with backslash and ''
escapes, plus newline continuations), dollar-quoted bodies ($$…$$ and
$tag$…$tag$ matching PostgreSQL `scan.l` — 0001's function bodies are
written that way), line comments (terminated by LF or bare CR), and nested
block comments (replaced with a separator space so tokens never glue).
"""
from __future__ import annotations

import re

#: PostgreSQL `scan.l` `dolq_start` / `dolq_cont` / `dolqdelim`:
#: `dolq_start = [A-Za-z\200-\377_]`, `dolq_cont = [A-Za-z\200-\377_0-9]`.
#: Non-ASCII UTF-8 bytes (>= 0x80) are valid tag characters; a leading ASCII
#: digit is NOT (`$1$` is positional parameter `$1` followed by `$`).
_DOLLAR = re.compile(
    r"\$(?:[A-Za-z_\x80-\U0010ffff][A-Za-z_0-9\x80-\U0010ffff]*)?\$")

#: PostgreSQL `scan.l` `ident_start` / `ident_cont`:
#: `ident_start = [A-Za-z\200-\377_]`, `ident_cont = [A-Za-z\200-\377_0-9$]`.
_IDENT = re.compile(
    r"[A-Za-z_\x80-\U0010ffff][A-Za-z_0-9$\x80-\U0010ffff]*")

#: PostgreSQL `scan.l` `newline = [\n\r]`: terminates `--` line comments
#: and enables `<xe>{quotecontinue}` across lines.
_LINE_END = re.compile(r"[\n\r]")


def _scan_escape_string(sql: str, start: int, body_start: int,
                        n: int) -> tuple[str, int, bool]:
    """Scan a PostgreSQL `<xe>` C-style escape string (`E'...'`, `e'...'`,
    or its newline-continued `'...'` segment).

    Inside `<xe>`, both backslash escapes (`\\x`, including `\\'` and `\\\\`)
    and SQL doubled quotes (`''`) remain inside the literal. Returns
    `(literal_slice, next_index, closed)`.
    """
    j = body_start
    while j < n:
        ch = sql[j]
        if ch == "\\":
            j += 2
            continue
        if ch == "'":
            if j + 1 < n and sql[j + 1] == "'":
                j += 2
                continue
            break
        j += 1
    closed = j < n
    end = j + 1 if closed else n
    return sql[start:end], end, closed


def strip_comments(sql: str) -> str:
    out: list[str] = []
    i, n = 0, len(sql)
    # Tracks PostgreSQL `scan.l` `<xe>{quotecontinue}`:
    #   0 = not following an `E'...'` literal
    #   1 = immediately after a closed `E'...'` (only horiz space / `--` seen)
    #   2 = after a closed `E'...'` and >= 1 `\n`/`\r` (only whitespace / `--` seen)
    esc_cont = 0
    while i < n:
        c = sql[i]
        # C-style escape strings: `E'...'` / `e'...'` at a token boundary
        # (PostgreSQL `scan.l` `xe_start`). Unquoted identifiers (`xE`,
        # `col_e`, `a$E`, `äE`, `0xE`) are consumed whole by `_IDENT` below,
        # so the only non-boundary prefix that can still land directly before
        # `E'` is an ASCII digit (`0E'...'`, `$1E'...'`), while a closed
        # dollar-quote (`$$x$$E'...'`) remains a valid token boundary.
        if (c in "Ee" and i + 1 < n and sql[i + 1] == "'"
                and not (i > 0 and sql[i - 1].isascii() and sql[i - 1].isdigit())):
            lit, i, closed = _scan_escape_string(sql, i, i + 2, n)
            out.append(lit)
            esc_cont = 1 if closed else 0
        # Unquoted identifiers consumed whole (`ident_start ident_cont*`) so
        # embedded `E'` (`xE'...'`) and `$` (`a$$`, `col1$t$`) are never
        # mis-lexed as escape-string prefixes or dollar-quote delimiters.
        elif m := _IDENT.match(sql, i):
            out.append(m.group(0))
            i = m.end()
            esc_cont = 0
        # `<xe>` newline-continued escape string segment.
        elif c == "'" and esc_cont == 2:
            lit, i, closed = _scan_escape_string(sql, i, i + 1, n)
            out.append(lit)
            esc_cont = 1 if closed else 0
        # Strings AND double-quoted IDENTIFIERS. The identifier branch is
        # not pedantry: `CREATE INDEX "audit--note" ON …; CREATE OR
        # REPLACE FUNCTION …` hides the whole function replacement from
        # a scanner that only knows `'`, because the `--` inside the
        # identifier reads as a line comment and eats the rest of the
        # line. `U&'…'`, `U&"…"`, `B'…'`, `X'…'`, `N'…'` need no special case
        # — the prefix is emitted above and standard quote doubling takes it
        # from there.
        elif c in "'\"":
            q, j = c, i + 1
            while j < n:
                if sql[j] == q:
                    if j + 1 < n and sql[j + 1] == q:
                        j += 2
                        continue
                    break
                j += 1
            end = j + 1 if j < n else n
            out.append(sql[i:end])
            i = end
            esc_cont = 0
        elif c == "$" and (m := _DOLLAR.match(sql, i)):
            tag = m.group(0)
            end = sql.find(tag, i + len(tag))
            end = n if end == -1 else end + len(tag)
            out.append(sql[i:end])
            i = end
            esc_cont = 0
        elif sql.startswith("--", i):
            m = _LINE_END.search(sql, i + 2)
            i = n if m is None else m.start()
        elif sql.startswith("/*", i):
            depth, j = 1, i + 2
            while j < n and depth:
                if sql.startswith("/*", j):
                    depth += 1
                    j += 2
                elif sql.startswith("*/", j):
                    depth -= 1
                    j += 2
                else:
                    j += 1
            out.append(" ")
            i = j
            esc_cont = 0
        else:
            out.append(c)
            if c in "\n\r":
                if esc_cont:
                    esc_cont = 2
            elif c not in " \t\f\v":
                esc_cont = 0
            i += 1
    return "".join(out)


#: The one shape a closed vocabulary is allowed to have, and the ONLY
#: region of it a word may live in. `[^\]]+` is deliberate: an ARRAY
#: literal of quoted words cannot contain `]`, so the body cannot swallow
#: the rest of the expression and make an OR-arm look like a member.
_ANY_ARRAY = r"= ANY \(ARRAY\[([^\]]+)\]\)"


def vocabulary_words(definition: str, column: str, what: str, *,
                     generated: bool = False) -> set[str]:
    """The closed vocabulary a rendered CHECK (or GENERATED expression)
    admits — refusing to answer at all unless the expression's WHOLE
    SHAPE is the closed one.

    **WHY THIS EXISTS: A GREEN SUITE SEALED A ROW WITH AN UNKNOWN TIER**
    (the re-door's WAVE-2 F2, measured 2026-08-21). Three totality
    guards — `source_channel`'s four homes, `verification_tier`'s three,
    `ai_runs.step`'s four — each extracted their words with

        re.search(r"ARRAY\\[(.*?)\\]", definition)

    which reads a FRAGMENT of the expression and is blind to everything
    outside it. A widening spelled

        CHECK ((verification_tier = ANY (ARRAY[…the five…]))
               OR (verification_tier = 'zz_sweep_probe'::text))

    leaves the ARRAY untouched, so all three homes still "say the same
    words", the full oracle stays GREEN, and the column admits a word no
    Python copy has ever heard of. That was demonstrated with a real row
    sealed at `verification_tier='zz_sweep_probe'`. The vocabulary these
    guards exist to close was open the whole time.

    **SO THE SHAPE IS THE ASSERTION, AND THE WORDS ARE ITS BY-PRODUCT.**
    The rendering is matched WHOLE (`re.fullmatch`) against the one
    closed form, with the ARRAY body as the single free region. Anything
    else in the expression — an `OR` arm, an extra predicate, a second
    array, a `NOT` — cannot match, so it is impossible for a literal to
    reach the returned set from outside the array, and impossible for one
    to sit outside it unnoticed.

    `IN (…)` needs no second shape: PostgreSQL RENDERS a text `IN` list
    as `= ANY (ARRAY[…])`, which is why the migrations may keep writing
    whichever spelling reads better. This reads the catalog's rendering,
    never the migration's typing.

    Args:
      definition: `pg_get_constraintdef(oid)` or `pg_get_expr(adbin, …)`.
      column:     the column expression EXACTLY as the catalog renders it
                  (`verification_tier`, or `(payload ->> 'x'::text)`).
      what:       the constraint/column name, for the refusal.
      generated:  read the `CASE WHEN … THEN … ELSE NULL::text END`
                  wrapper a GENERATED column renders instead of `CHECK`.

    Raises: AssertionError naming `what` and printing the rendering.
    """
    flat = " ".join(definition.split())
    col = re.escape(column)
    shape = (rf"CASE WHEN \({col} {_ANY_ARRAY}\) THEN {col} "
             rf"ELSE NULL::text END" if generated
             else rf"CHECK \(\({col} {_ANY_ARRAY}\)\)")
    m = re.fullmatch(shape, flat)
    if m is None:
        raise AssertionError(
            f"{what} is not a CLOSED vocabulary any more — its expression "
            "is not exactly the one shape a totality guard can referee "
            f"({'CASE WHEN … = ANY (ARRAY[…]) THEN … ELSE NULL END' if generated else 'CHECK (col = ANY (ARRAY[…]))'}), "
            "so words admitted OUTSIDE the array would be invisible to "
            "every home-agreement check that reads it:\n"
            f"    {flat}")
    return set(re.findall(r"'([^']*)'", m.group(1)))
