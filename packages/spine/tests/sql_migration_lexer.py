"""Hardened PostgreSQL 18 SQL lexical tokenizer, normalizer, and routine-body extractor.

Shared lexical foundation for the static migration schema guard (Refs #2214):
  - Exact PG18 lexical tokenization (`tokenize_sql`): `--` and nested `/* ... */`
    comments, `'...'`, byte-level `E'...'` escapes (lowercase `\\x` only per
    PG18 `scan.l`, octal, `\\u`/`\\U`), `N'...'`, `U&'...' [UESCAPE '...']`,
    `U&"..." [UESCAPE '...']`, `$tag$...$tag$`, `X'...'`, `B'...'`, newline
    adjacent-literal continuations (preserving interspersed comments), `"..."`
    doubled-quote identifiers, longest-match multi-character SQL operators
    (including spatial/network operators), punctuation, and numeric literals.
  - Unicode normalization (`normalize_ident`, `normalize_text`): pre- and
    post-NFKD homoglyph folding, `Mn`/`Cf`/invisible-filler/control stripping,
    camelCase splitting, and whitespace/underscore normalization.
  - Bytea escape decoding (`decode_bytea_escapes`) for `\\x...` hex and octal.
  - Statement splitting (`split_statements`) and routine/DO body extraction
    (`extract_routine_bodies`, `scan_create_fn_header`, `parse_dotted_target`).
"""

from __future__ import annotations

import dataclasses
import functools
import re
import unicodedata


# ---------------------------------------------------------------------------
# 1. Unicode Normalization & Homoglyph Folding
# ---------------------------------------------------------------------------

# Case-preserving homoglyph table (uppercase -> uppercase ASCII, lowercase ->
# lowercase ASCII) so camelCase boundaries survive homoglyph folding.
_HOMOGLYPH_PAIRS_CASE = (
    # Cyrillic lower/upper (incl. shha \u04bb/\u04ba, \u04af/\u04ae, \u04bd, \u0454, \u04e9)
    "\u0430a \u0410A \u0432b \u0412B \u0441c \u0421C \u0435e \u0415E "
    "\u043dh \u041dH \u04bbh \u04baH \u0456i \u0406I \u0458j \u0408J "
    "\u043ak \u041aK \u049bk \u049aK \u043cm \u041cM \u043eo \u041eO "
    "\u04e9o \u04e8O \u0440p \u0420P \u0455s \u0405S \u0442t \u0422T "
    "\u0443y \u0423Y \u04afy \u04aeY \u0445x \u0425X \u0433r \u043fn "
    "\u0451e \u0401E \u0454e \u0404E \u04bde \u04bcE \u0457i \u0407I "
    "\u04cfl \u04c0L \u0501d \u0500D \u051bq \u051aQ \u051dw \u051cW "
    "\u0475v \u0474V \u0493f \u0492F "
    # Greek including lunate sigma (\u03f2, \u03f9) & yot (\u03f3)
    "\u03b1a \u0391A \u03b2b \u0392B \u03b5e \u0395E \u03f5e \u03b6z \u0396Z "
    "\u03b7n \u0397H \u03b9i \u0399I \u03f3j \u037fJ \u03bak \u039aK \u03f0k "
    "\u03bcu \u039cM \u03bdv \u039dN \u03bfo \u039fO \u03c1p \u03a1P \u03c4t "
    "\u03a4T \u03c5u \u03a5Y \u03c7x \u03a7X \u03f2c \u03f9C \u037bc \u03c2s "
    "\u03c3s \u03c9w "
    # Armenian (\u0570, \u0578, \u057d, \u0581 & peers)
    "\u0561a \u0565e \u056cl \u0570h \u0576n \u0578n \u057cn \u057du "
    "\u0581g \u0584q \u0585o \u0540H \u054dU \u054fS \u0555O "
    # Latin extended / IPA / small-caps / stroke-barred / hooked alphabet
    "\u0131i \u0237j \u017fs \u0251a \u0255c \u025be \u0259e \u0192f \u0261g "
    "\u0262g \u0266h \u0268i \u026ai \u028fy \u0280r \u027er \u0279r \u0299b "
    "\u029ch \u029fl \u0274n \u0272n \u0273n \u0275o \u00f8o \u00d8O \u0282s "
    "\u0288t \u0289u \u028au \u028bv \u026fw \u0290z \u2113l \u210eh \u212aK "
    "\u1d00a \u1d04c \u1d05d \u1d07e \ua730f \u1d0aj \u1d0bk \u1d0dm \u1d0fo "
    "\u1d18p \ua7afq \ua731s \u1d1bt \u1d1cu \u1d20v \u1d21w \u1d22z "
    "\u0142l \u0141L \u0111d \u0110D \u0127h \u0126H \u0167t \u0166T "
    "\u0180b \u0243B \u023cc \u023bC \u0247e \u0246E \u01e5g \u01e4G "
    "\u0249j \u0248J \u019al \u023dL \u024dr \u024cR \u024fy \u024eY "
    "\u01b6z \u01b5Z \u1d7dp \u2c63P \u0260g \u0193G \u0199k \u0198K "
    "\u01a5p \u01a4P \u01adt \u01acT \u01b4y \u01b3Y "
    # Cherokee ASCII lookalikes (UTS #39 confusables, upper & small letters)
    "\u13a0D \u13a1R \u13a2T \u13a9Y \u13aaA \u13abJ \u13acE \u13b1W "
    "\u13b3W \u13b7M \u13bbH \u13bdG \u13beM \u13c0G \u13c2H \u13c3Z "
    "\u13cfB \u13daS \u13deL \u13dfC \u13e2P \u13e6V \u13e7S \u13f4B "
    "\uab70d \uab71r \uab72t \uab79y \uab7aa \uab7bj \uab7ce \uab81w "
    "\uab87m \uab8bh \uab8dg \uab92h \uab93z \uab9fb \uabaas \uabael "
    "\uabafc \uabb2p \uabb6v"
)
_HOMOGLYPHS = str.maketrans({p[0]: p[1] for p in _HOMOGLYPH_PAIRS_CASE.split()})
_INVISIBLE_FILLERS = frozenset(
    "\u1680\u2028\u2029\u2800\u3164\u115f\u1160\uffa0\ufffc\u17b4\u17b5\u180b\u180c"
    "\u180d\u180e\u180f\u034f\U00013441\U00013442\U00016fe4\U0001bc9d\U0001d159"
)
_CAMEL_BOUNDARY_1 = re.compile(r"(?<=[a-z0-9])(?=[A-Z])")
_CAMEL_BOUNDARY_2 = re.compile(r"(?<=[A-Z])(?=[A-Z][a-z])")
_WS_RUN_RE = re.compile(r"[ \t\r\n\f\v]+")
_IDENT_SEP_CHARS = "$./:+@#%&*|?,;~`^!=\\()[]{}<>-"
_IDENT_SEP_PUNCT_RE = re.compile(r"[$./:+@#%&*|?,;~`^!=\\()\[\]{}<>-]+")
_UNDERSCORE_RUN_RE = re.compile(r"_+")
_ASCII_ALL_CTRL_TRANS = str.maketrans(
    "", "", "".join(chr(i) for i in range(32)) + "\x7f"
)
_ASCII_NON_WS_CTRL_TRANS = str.maketrans(
    "", "", "".join(chr(i) for i in range(32) if chr(i) not in "\t\n\r\f\v") + "\x7f"
)
_NON_PRINTABLE_ASCII_RE = re.compile(r"[^\x20-\x7e]+")


def _strip_non_ascii_or_ctrl(match: re.Match[str], *, strip_all_cc: bool) -> str:
    chunk = match.group(0)
    out = []
    for c in chunk:
        cat = unicodedata.category(c)
        if cat in ("Mn", "Cf") or c in _INVISIBLE_FILLERS:
            continue
        if cat == "Cc" and (strip_all_cc or c not in "\t\n\r\f\v"):
            continue
        out.append(c)
    return "".join(out)


def _fold_and_strip(text: str, *, strip_all_cc: bool) -> str:
    """Fold homoglyphs BEFORE and AFTER NFKD and strip Mn/Cf/Cc/invisible fillers."""
    if text.isascii():
        if text.isprintable():
            return text
        return text.translate(_ASCII_ALL_CTRL_TRANS if strip_all_cc else _ASCII_NON_WS_CTRL_TRANS)
    decomposed = unicodedata.normalize("NFKD", text.translate(_HOMOGLYPHS))
    stripped = _NON_PRINTABLE_ASCII_RE.sub(
        lambda m: _strip_non_ascii_or_ctrl(m, strip_all_cc=strip_all_cc),
        decomposed,
    )
    return stripped.translate(_HOMOGLYPHS)


@functools.lru_cache(maxsize=8192)
def normalize_ident(text: str) -> str:
    """Normalize a SQL identifier (NFKD, homoglyphs, zero-width & control stripping, lowercase).

    Preserves contiguous character runs without camelCase splitting so mixed-case
    obfuscations like `"PoInt"` or `"LaTiTuDe"` still match exact vocabularies.
    """
    return _fold_and_strip(text, strip_all_cc=True).lower()


@functools.lru_cache(maxsize=8192)
def normalize_text(text: str, *, strip_all_cc: bool = False) -> str:
    """Normalize SQL text for semantic scanning.

    Applies pre/post-NFKD homoglyph folding, zero-width and invisible-filler
    stripping, camelCase splitting, case folding, PG18 `$` / identifier
    separator normalization, and whitespace/underscore normalization.
    """
    folded = _fold_and_strip(text, strip_all_cc=strip_all_cc)
    if folded.islower():
        lowered = folded
    elif folded.isupper():
        lowered = folded.lower()
    else:
        lowered = _CAMEL_BOUNDARY_2.sub(" ", _CAMEL_BOUNDARY_1.sub(" ", folded)).lower()
    if strip_all_cc:
        if any(c in lowered for c in _IDENT_SEP_CHARS):
            lowered = _IDENT_SEP_PUNCT_RE.sub("_", lowered)
    elif "$" in lowered:
        lowered = lowered.replace("$", "_")
    if any(c in lowered for c in " \t\r\n\f\v"):
        lowered = _WS_RUN_RE.sub(" ", lowered)
    if "__" in lowered:
        lowered = _UNDERSCORE_RUN_RE.sub("_", lowered)
    return lowered.strip()


# ---------------------------------------------------------------------------
# 2. PG18 Lexical Tokenizer
# ---------------------------------------------------------------------------

class MigrationLexError(ValueError):
    """Raised on malformed or unterminated SQL lexical constructs (fail-closed)."""


@dataclasses.dataclass(frozen=True)
class Token:
    kind: str  # IDENT, STRING, COMMENT, OP, PUNCT, NUM
    value: str
    raw: str
    line: int
    quoted: bool = False
    is_escape: bool = False


_DOLLAR_TAG_RE = re.compile(r"\$(?:[A-Za-z_\x80-\uffff][A-Za-z0-9_\x80-\uffff]*)?\$")
_IDENT_RE = re.compile(r"[A-Za-z_\x80-\uffff][A-Za-z0-9_$\x80-\uffff]*")
_NUM_RE = re.compile(
    r"(?:0[xX][0-9a-fA-F_]+|0[bB][01_]+|0[oO][0-7_]+|"
    r"(?:\d[\d_]*(?:\.[\d_]*)?|\.\d[\d_]*)(?:[eE][+-]?\d[\d_]*)?)"
)
_HEX_SET = frozenset("0123456789abcdefABCDEF")
_OCT_SET = frozenset("01234567")
_OP_CHARS = frozenset("+-*/<>=~!@#%^&|`?:$")
# Ordered longest-match first so multi-character PG18 standard and spatial/network
# operators lex as single OP tokens (e.g., `?-|` before `?-`, `<<=` before `<<`).
_MULTI_OPS = (
    "<<=", ">>=", "?-|", "?||", "@-@", "<<|", "|>>", "&<|", "|&>", "<->",
    "->>", "#>>",
    "::", ":=", "=>", "<>", "!=", "<=", ">=", "->", "#>", "||", "@>", "<@",
    "?&", "?|", "<^", ">^", "?-", "?#", "@@", "##", "&<", "&>", "~=", "<<", ">>",
)
_SIMPLE_ESC = {"b": b"\b", "f": b"\f", "n": b"\n", "r": b"\r", "t": b"\t"}


def _find_eol(sql: str, pos: int) -> int:
    n = len(sql)
    while pos < n and sql[pos] not in "\n\r":
        pos += 1
    return pos


def _scan_block_comment(sql: str, pos: int, line: int) -> tuple[int, int, bool]:
    n, start_line, depth, pos, saw_nl = len(sql), line, 1, pos + 2, False
    while pos < n and depth > 0:
        if sql[pos : pos + 2] == "/*":
            depth, pos = depth + 1, pos + 2
        elif sql[pos : pos + 2] == "*/":
            depth, pos = depth - 1, pos + 2
        elif sql[pos] in "\r\n":
            saw_nl, line = True, line + 1
            pos += 2 if sql[pos : pos + 2] == "\r\n" else 1
        else:
            pos += 1
    if depth:
        raise MigrationLexError(f"unterminated block comment at line {start_line}")
    return pos, line, saw_nl


def _skip_ws_comments(sql: str, pos: int, line: int) -> tuple[int, int, bool, list[Token]]:
    n, saw_nl, comments = len(sql), False, []
    while pos < n:
        ch = sql[pos]
        if ch in " \t\f\v":
            pos += 1
        elif ch in "\r\n":
            saw_nl, line = True, line + 1
            pos += 2 if sql[pos : pos + 2] == "\r\n" else 1
        elif ch == "-" and sql[pos : pos + 2] == "--":
            end = _find_eol(sql, pos + 2)
            comments.append(Token(kind="COMMENT", value=sql[pos + 2 : end], raw=sql[pos:end], line=line))
            if end >= n:
                return n, line, saw_nl, comments
            saw_nl, line = True, line + 1
            pos = end + (2 if sql[end : end + 2] == "\r\n" else 1)
        elif ch == "/" and sql[pos : pos + 2] == "/*":
            start, start_line = pos, line
            pos, line, nl_in = _scan_block_comment(sql, pos, line)
            comments.append(
                Token(kind="COMMENT", value=sql[start + 2 : pos - 2], raw=sql[start:pos], line=start_line)
            )
            saw_nl = saw_nl or nl_in
        else:
            break
    return pos, line, saw_nl, comments


def _decode_uescape(body: str, esc: str, line: int) -> str:
    out, i, n = [], 0, len(body)
    while i < n:
        if body[i] != esc:
            out.append(body[i])
            i += 1
            continue
        if i + 1 >= n:
            raise MigrationLexError(f"dangling U& escape at line {line}")
        if body[i + 1] == esc:
            out.append(esc)
            i += 2
        else:
            wide = body[i + 1] == "+"
            start, w = (i + 2, 6) if wide else (i + 1, 4)
            hx = body[start : start + w]
            if len(hx) != w or not all(c in _HEX_SET for c in hx):
                raise MigrationLexError(f"invalid U& escape at line {line}")
            cp = int(hx, 16)
            if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                raise MigrationLexError(f"invalid U& codepoint at line {line}")
            out.append(chr(cp))
            i = start + w
    return "".join(out)


def _read_uescape(sql: str, pos: int, line: int, out_tokens: list[Token]) -> tuple[str, int, int]:
    p2, l2, _, cmts1 = _skip_ws_comments(sql, pos, line)
    if sql[p2 : p2 + 7].lower() == "uescape" and (
        p2 + 7 >= len(sql) or not (sql[p2 + 7].isalnum() or sql[p2 + 7] == "_")
    ):
        p3, l3, _, cmts2 = _skip_ws_comments(sql, p2 + 7, l2)
        if p3 + 2 >= len(sql) or sql[p3] != "'" or sql[p3 + 2] != "'":
            raise MigrationLexError(f"invalid UESCAPE clause at line {l3}")
        esc = sql[p3 + 1]
        if esc in _HEX_SET or esc in "+'\" \t\r\n\f\v":
            raise MigrationLexError(f"illegal UESCAPE char {esc!r} at line {l3}")
        out_tokens.extend(cmts1)
        out_tokens.extend(cmts2)
        return esc, p3 + 3, l3
    return "\\", pos, line


def _read_quoted(sql: str, pos: int, line: int, quote: str, esc_c: bool) -> tuple[bytes, int, int]:
    n, pos, buf = len(sql), pos + 1, bytearray()
    while pos < n:
        ch = sql[pos]
        if ch == quote:
            if pos + 1 < n and sql[pos + 1] == quote:
                buf.extend(quote.encode("utf-8"))
                pos += 2
                continue
            return bytes(buf), pos + 1, line
        if esc_c and ch == "\\":
            if pos + 1 >= n:
                raise MigrationLexError(f"unterminated E'' escape at line {line}")
            nxt = sql[pos + 1]
            # Per PG18 scan.l, only lowercase \x is a hex escape; uppercase \X is literal 'X'.
            if nxt == "x":
                j = pos + 2
                while j < n and j - (pos + 2) < 2 and sql[j] in _HEX_SET:
                    j += 1
                if j == pos + 2:
                    raise MigrationLexError(f"invalid \\x escape at line {line}")
                buf.append(int(sql[pos + 2 : j], 16))
                pos = j
            elif nxt in _OCT_SET:
                j = pos + 1
                while j < n and j - (pos + 1) < 3 and sql[j] in _OCT_SET:
                    j += 1
                buf.append(int(sql[pos + 1 : j], 8) & 0xFF)
                pos = j
            elif nxt in "uU":
                w = 4 if nxt == "u" else 8
                hx = sql[pos + 2 : pos + 2 + w]
                if len(hx) != w or not all(c in _HEX_SET for c in hx):
                    raise MigrationLexError(f"invalid \\{nxt} escape at line {line}")
                cp = int(hx, 16)
                if cp == 0 or cp > 0x10FFFF or 0xD800 <= cp <= 0xDFFF:
                    raise MigrationLexError(f"invalid \\{nxt} codepoint at line {line}")
                buf.extend(chr(cp).encode("utf-8"))
                pos += 2 + w
            else:
                if nxt in "\r\n":
                    line += 1
                buf.extend(_SIMPLE_ESC.get(nxt, nxt.encode("utf-8")))
                pos += 2
            continue
        if ch in "\r\n":
            line += 1
            if sql[pos : pos + 2] == "\r\n":
                buf.extend(b"\r\n")
                pos += 2
                continue
        buf.extend(ch.encode("utf-8"))
        pos += 1
    raise MigrationLexError(f"unterminated quoted literal at line {line}")


def tokenize_sql(sql: str) -> list[Token]:
    """Tokenize PostgreSQL 18 SQL with full comment, string, escape, and operator fidelity."""
    tokens: list[Token] = []
    pos, n, line = 0, len(sql), 1
    while pos < n:
        ch = sql[pos]
        if ch in " \t\f\v":
            pos += 1
            continue
        if ch in "\r\n":
            line += 1
            pos += 2 if sql[pos : pos + 2] == "\r\n" else 1
            continue
        if ch == "-" and sql[pos : pos + 2] == "--":
            end = _find_eol(sql, pos + 2)
            tokens.append(Token(kind="COMMENT", value=sql[pos + 2 : end], raw=sql[pos:end], line=line))
            pos = end
            continue
        if ch == "/" and sql[pos : pos + 2] == "/*":
            start, start_line = pos, line
            pos, line, _ = _scan_block_comment(sql, pos, line)
            tokens.append(
                Token(kind="COMMENT", value=sql[start + 2 : pos - 2], raw=sql[start:pos], line=start_line)
            )
            continue
        if ch == "$":
            m = _DOLLAR_TAG_RE.match(sql, pos)
            if m:
                tag, start, start_line = m.group(0), pos, line
                end = sql.find(tag, m.end())
                if end == -1:
                    raise MigrationLexError(f"unterminated dollar-quoted string {tag!r} at line {start_line}")
                body = sql[m.end() : end]
                line += len(re.findall(r"\r\n|\r|\n", body))
                pos = end + len(tag)
                tokens.append(Token(kind="STRING", value=body, raw=sql[start:pos], line=start_line))
                continue
        if ch in "uU" and sql[pos + 1 : pos + 3] == '&"':
            start, start_line = pos, line
            raw_b, pos, line = _read_quoted(sql, pos + 2, line, '"', False)
            esc, pos, line = _read_uescape(sql, pos, line, tokens)
            val = _decode_uescape(raw_b.decode("utf-8", errors="replace"), esc, start_line)
            tokens.append(Token(kind="IDENT", value=val, raw=sql[start:pos], line=start_line, quoted=True))
            continue
        if ch == '"':
            start, start_line = pos, line
            raw_b, pos, line = _read_quoted(sql, pos, line, '"', False)
            val = raw_b.decode("utf-8", errors="replace")
            tokens.append(Token(kind="IDENT", value=val, raw=sql[start:pos], line=start_line, quoted=True))
            continue
        if ch in "xXbB" and pos + 1 < n and sql[pos + 1] == "'":
            start, start_line, buf = pos, line, bytearray()
            raw_b, pos, line = _read_quoted(sql, pos + 1, line, "'", False)
            buf.extend(raw_b)
            while True:
                p2, l2, saw_nl, cmts = _skip_ws_comments(sql, pos, line)
                if not saw_nl or p2 >= n or sql[p2] != "'":
                    break
                tokens.extend(cmts)
                more_b, pos, line = _read_quoted(sql, p2, l2, "'", False)
                buf.extend(more_b)
            val = buf.decode("utf-8", errors="replace")
            if ch in "xX":
                hx = re.sub(r"\s+", "", val)
                if hx and len(hx) % 2 == 0 and all(c in _HEX_SET for c in hx):
                    val = bytes.fromhex(hx).decode("utf-8", errors="replace")
            tokens.append(Token(kind="STRING", value=val, raw=sql[start:pos], line=start_line))
            continue
        is_u = ch in "uU" and sql[pos + 1 : pos + 3] == "&'"
        is_e = ch in "eE" and pos + 1 < n and sql[pos + 1] == "'"
        is_n = ch in "nN" and pos + 1 < n and sql[pos + 1] == "'"
        if ch == "'" or is_e or is_u or is_n:
            start, start_line, buf, had_esc = pos, line, bytearray(), is_e or is_u
            piece_b, pos, line = _read_quoted(sql, pos + (2 if is_u else int(is_e or is_n)), line, "'", is_e)
            buf.extend(piece_b)
            while True:
                p2, l2, saw_nl, cmts = _skip_ws_comments(sql, pos, line)
                if not saw_nl or p2 >= n:
                    break
                c2 = sql[p2]
                ne = c2 in "eE" and p2 + 1 < n and sql[p2 + 1] == "'"
                nu = c2 in "uU" and sql[p2 + 1 : p2 + 3] == "&'"
                if c2 == "'" or ne or nu:
                    tokens.extend(cmts)
                    more_b, pos, line = _read_quoted(sql, p2 + (2 if nu else int(ne)), l2, "'", ne or is_e)
                    buf.extend(more_b)
                    is_u = is_u or nu
                    had_esc = had_esc or ne or nu
                    continue
                break
            val = buf.decode("utf-8", errors="replace")
            if is_u:
                esc, pos, line = _read_uescape(sql, pos, line, tokens)
                val = _decode_uescape(val, esc, start_line)
            tokens.append(
                Token(kind="STRING", value=val, raw=sql[start:pos], line=start_line, is_escape=had_esc)
            )
            continue
        if ch.isdigit() or (ch == "." and pos + 1 < n and sql[pos + 1].isdigit()):
            m = _NUM_RE.match(sql, pos)
            if m:
                tokens.append(Token(kind="NUM", value=m.group(0), raw=m.group(0), line=line))
                pos = m.end()
                continue
        m = _IDENT_RE.match(sql, pos)
        if m:
            raw_id = m.group(0)
            tokens.append(Token(kind="IDENT", value=raw_id.lower(), raw=raw_id, line=line))
            pos = m.end()
            continue
        if ch in "()[],;.":
            tokens.append(Token(kind="PUNCT", value=ch, raw=ch, line=line))
            pos += 1
            continue
        op = next((o for o in _MULTI_OPS if sql.startswith(o, pos)), None)
        if op:
            tokens.append(Token(kind="OP", value=op, raw=op, line=line))
            pos += len(op)
            continue
        if ch in _OP_CHARS:
            tokens.append(Token(kind="OP", value=ch, raw=ch, line=line))
            pos += 1
            continue
        raise MigrationLexError(f"unexpected character {ch!r} at line {line}")
    return tokens


def decode_bytea_escapes(text: str) -> str:
    """Decode PostgreSQL bytea hex (`\\x...`) or octal (`\\NNN`) escapes if present."""
    if text.startswith("\\x"):
        hx = re.sub(r"\s+", "", text[2:])
        if hx and len(hx) % 2 == 0 and all(c in _HEX_SET for c in hx):
            return bytes.fromhex(hx).decode("utf-8", errors="replace")
    if "\\" not in text:
        return ""
    out, i, n, changed = bytearray(), 0, len(text), False
    while i < n:
        if text[i] == "\\" and i + 1 < n and text[i + 1] in _OCT_SET:
            j = i + 1
            while j < n and j - (i + 1) < 3 and text[j] in _OCT_SET:
                j += 1
            out.append(int(text[i + 1 : j], 8) & 0xFF)
            changed, i = True, j
        else:
            out.extend(text[i].encode("utf-8"))
            i += 1
    return out.decode("utf-8", errors="replace") if changed else ""


# ---------------------------------------------------------------------------
# 3. Statement Splitting & Routine / DO Body Extraction Helpers
# ---------------------------------------------------------------------------

_FN_TYPE_OR_OBJ_PREV_KWS = frozenset({"returns", "setof", "type", "support", "language"})
_FN_RETURN_PREV_KWS = frozenset({"returns", "setof", "type", "support", "to", "language"})


def norm_ident(tok: Token) -> str:
    """Normalized identifier value for an IDENT token, or empty string otherwise."""
    return normalize_ident(tok.value) if tok.kind == "IDENT" else ""


def split_statements(tokens: list[Token]) -> list[list[Token]]:
    """Split tokens into top-level semicolon-delimited statements, ignoring comments."""
    stmts: list[list[Token]] = []
    cur: list[Token] = []
    depth = 0
    for tok in tokens:
        if tok.kind == "COMMENT":
            continue
        if tok.kind == "PUNCT" and tok.value == "(":
            depth += 1
        elif tok.kind == "PUNCT" and tok.value == ")":
            depth = max(0, depth - 1)
        elif tok.kind == "PUNCT" and tok.value == ";" and depth == 0:
            if cur:
                stmts.append(cur)
                cur = []
            continue
        cur.append(tok)
    if cur:
        stmts.append(cur)
    return stmts


def parse_dotted_target(stmt: list[Token], pos: int) -> tuple[str, str, int]:
    """Consume a 1-, 2-, or 3-part dotted identifier and return `(schema, name, next_pos)`."""
    parts: list[str] = []
    if pos < len(stmt) and stmt[pos].kind == "IDENT":
        parts.append(norm_ident(stmt[pos]))
        pos += 1
        while (
            pos + 1 < len(stmt)
            and stmt[pos].kind == "PUNCT"
            and stmt[pos].value == "."
            and stmt[pos + 1].kind == "IDENT"
        ):
            parts.append(norm_ident(stmt[pos + 1]))
            pos += 2
    return (parts[-2] if len(parts) >= 2 else ""), (parts[-1] if parts else ""), pos


def strip_leading_labels(toks: list[Token]) -> list[Token]:
    """Strip one or more leading PL/pgSQL `<<label>>` prefixes from a token slice."""
    i, n = 0, len(toks)
    while i < n:
        if toks[i].kind == "OP" and toks[i].value == "<<":
            j = i + 1
        elif (
            i + 1 < n
            and toks[i].kind == "OP" and toks[i].value == "<"
            and toks[i + 1].kind == "OP" and toks[i + 1].value == "<"
        ):
            j = i + 2
        else:
            break
        if j >= n or toks[j].kind != "IDENT":
            break
        j += 1
        if j < n and toks[j].kind == "OP" and toks[j].value == ">>":
            i = j + 1
        elif (
            j + 1 < n
            and toks[j].kind == "OP" and toks[j].value == ">"
            and toks[j + 1].kind == "OP" and toks[j + 1].value == ">"
        ):
            i = j + 2
        else:
            break
    return toks[i:] if i else toks


def is_label_ident(toks: list[Token], k: int) -> bool:
    """True iff `toks[k]` is the identifier inside a `<<label>>` construct."""
    before_ll = (
        (k >= 1 and toks[k - 1].kind == "OP" and toks[k - 1].value == "<<")
        or (
            k >= 2
            and toks[k - 1].kind == "OP" and toks[k - 1].value == "<"
            and toks[k - 2].kind == "OP" and toks[k - 2].value == "<"
        )
    )
    if not before_ll:
        return False
    return (
        (k + 1 < len(toks) and toks[k + 1].kind == "OP" and toks[k + 1].value == ">>")
        or (
            k + 2 < len(toks)
            and toks[k + 1].kind == "OP" and toks[k + 1].value == ">"
            and toks[k + 2].kind == "OP" and toks[k + 2].value == ">"
        )
    )


def is_fn_set_clause_start(toks: list[Token], i: int, just_skipped: bool = False) -> bool:
    """True iff unquoted SET at `toks[i]` starts a PG18 FunctionSetResetClause."""
    if (
        not just_skipped
        and i > 0
        and toks[i - 1].kind == "IDENT"
        and not toks[i - 1].quoted
        and norm_ident(toks[i - 1]) in _FN_TYPE_OR_OBJ_PREV_KWS
    ):
        return False
    n = len(toks)
    j = i + 1
    if j >= n or toks[j].kind != "IDENT":
        return False
    w1 = norm_ident(toks[j]) if not toks[j].quoted else ""
    if j + 1 < n and toks[j + 1].kind == "IDENT" and not toks[j + 1].quoted:
        w2 = norm_ident(toks[j + 1])
        if (w1, w2) in (
            ("time", "zone"),
            ("session", "authorization"),
            ("transaction", "snapshot"),
            ("xml", "option"),
        ):
            return True
    if w1 in ("role", "schema", "catalog", "names") and j + 1 < n and toks[j + 1].kind in ("IDENT", "STRING"):
        return True
    k = j + 1
    while k + 1 < n and toks[k].kind == "PUNCT" and toks[k].value == "." and toks[k + 1].kind == "IDENT":
        k += 2
    if k < n and (
        (toks[k].kind == "OP" and toks[k].value == "=")
        or (toks[k].kind == "IDENT" and not toks[k].quoted and norm_ident(toks[k]) == "to")
    ):
        return True
    return (
        k + 1 < n
        and toks[k].kind == "IDENT" and not toks[k].quoted and norm_ident(toks[k]) == "from"
        and toks[k + 1].kind == "IDENT" and not toks[k + 1].quoted and norm_ident(toks[k + 1]) == "current"
    )


def is_fn_reset_clause_start(toks: list[Token], i: int, just_skipped: bool = False) -> bool:
    """True iff unquoted RESET at `toks[i]` starts a PG18 VariableResetStmt clause."""
    if (
        not just_skipped
        and i > 0
        and toks[i - 1].kind == "IDENT"
        and not toks[i - 1].quoted
        and norm_ident(toks[i - 1]) in _FN_TYPE_OR_OBJ_PREV_KWS
    ):
        return False
    return True


def skip_fn_set_clause(toks: list[Token], i: int) -> int:
    """Given unquoted SET at `toks[i]` in a CREATE FUNCTION/PROCEDURE header, return index after the clause."""
    n = len(toks)
    j = i + 1
    if j >= n or toks[j].kind != "IDENT":
        return j
    w1 = norm_ident(toks[j]) if not toks[j].quoted else ""
    if j + 1 < n and toks[j + 1].kind == "IDENT" and not toks[j + 1].quoted:
        w2 = norm_ident(toks[j + 1])
        if w1 == "time" and w2 == "zone":
            j += 2
            if j < n and toks[j].kind in ("IDENT", "STRING", "NUM"):
                return j + 1
            if j + 1 < n and toks[j].kind == "OP" and toks[j].value in ("+", "-") and toks[j + 1].kind == "NUM":
                return j + 2
            return j
        if w1 == "session" and w2 == "authorization":
            j += 2
            return j + 1 if j < n and toks[j].kind in ("IDENT", "STRING") else j
        if w1 == "transaction" and w2 == "snapshot":
            j += 2
            return j + 1 if j < n and toks[j].kind in ("STRING", "IDENT") else j
        if w1 == "xml" and w2 == "option":
            j += 2
            return j + 1 if j < n and toks[j].kind == "IDENT" else j
    j += 1
    while j + 1 < n and toks[j].kind == "PUNCT" and toks[j].value == "." and toks[j + 1].kind == "IDENT":
        j += 2
    if (
        j + 1 < n
        and toks[j].kind == "IDENT" and not toks[j].quoted and norm_ident(toks[j]) == "from"
        and toks[j + 1].kind == "IDENT" and not toks[j + 1].quoted and norm_ident(toks[j + 1]) == "current"
    ):
        return j + 2
    if j < n and (
        (toks[j].kind == "OP" and toks[j].value == "=")
        or (toks[j].kind == "IDENT" and not toks[j].quoted and norm_ident(toks[j]) == "to")
    ):
        j += 1
        while j < n:
            if toks[j].kind in ("IDENT", "STRING", "NUM"):
                j += 1
            elif (
                toks[j].kind == "OP" and toks[j].value in ("+", "-")
                and j + 1 < n and toks[j + 1].kind == "NUM"
            ):
                j += 2
            else:
                break
            if j < n and toks[j].kind == "PUNCT" and toks[j].value == ",":
                j += 1
                continue
            break
        return j
    if j == i + 2 and j < n:
        if w1 == "role" and toks[j].kind in ("IDENT", "STRING"):
            return j + 1
        if w1 in ("schema", "catalog") and toks[j].kind in ("STRING", "IDENT"):
            return j + 1
        if w1 == "names" and (
            toks[j].kind == "STRING"
            or (toks[j].kind == "IDENT" and not toks[j].quoted and norm_ident(toks[j]) == "default")
        ):
            return j + 1
    return i + 1


def skip_fn_reset_clause(toks: list[Token], i: int) -> int:
    """Given unquoted RESET at `toks[i]` in a CREATE FUNCTION/PROCEDURE header, return index after the clause."""
    n = len(toks)
    j = i + 1
    if j < n and toks[j].kind == "IDENT":
        j += 1
        while j + 1 < n and toks[j].kind == "PUNCT" and toks[j].value == "." and toks[j + 1].kind == "IDENT":
            j += 2
    return j


def is_fn_body_start(toks: list[Token], i: int, saw_params: bool, just_skipped: bool = False) -> bool:
    """True iff unquoted IDENT `toks[i]` at depth 0 starts a SQL-standard body (`BEGIN ATOMIC` or `RETURN`)."""
    if not saw_params:
        return False
    w = norm_ident(toks[i])
    if w == "begin":
        return (
            i + 1 < len(toks)
            and toks[i + 1].kind == "IDENT"
            and not toks[i + 1].quoted
            and norm_ident(toks[i + 1]) == "atomic"
        )
    if w == "return":
        if just_skipped:
            return True
        prev = toks[i - 1]
        if prev.kind == "OP" and prev.value == "=":
            return False
        if prev.kind == "PUNCT" and prev.value in (",", "."):
            return False
        if prev.kind == "IDENT" and not prev.quoted and norm_ident(prev) in _FN_RETURN_PREV_KWS:
            return False
        return True
    return False


def scan_create_fn_header(stmt: list[Token], fn_kw_idx: int) -> tuple[str, list[int], list[Token]]:
    """Scan a CREATE FUNCTION/PROCEDURE header for LANGUAGE clauses and AS body strings.

    Returns `(language, language_keyword_indices, body_string_tokens)`.
    """
    lang, depth, saw_params, just_skipped = "", 0, False, False
    lang_indices: list[int] = []
    found: list[Token] = []
    i = fn_kw_idx + 1
    while i < len(stmt):
        t = stmt[i]
        if t.kind == "PUNCT" and t.value == "(":
            depth += 1
            just_skipped = False
        elif t.kind == "PUNCT" and t.value == ")":
            if depth == 1:
                saw_params = True
            depth = max(0, depth - 1)
            just_skipped = False
        elif depth == 0 and t.kind == "IDENT" and not t.quoted:
            w = norm_ident(t)
            prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
            if saw_params and not prev_dot and w == "set" and is_fn_set_clause_start(stmt, i, just_skipped):
                i = skip_fn_set_clause(stmt, i)
                just_skipped = True
                continue
            if saw_params and not prev_dot and w == "reset" and is_fn_reset_clause_start(stmt, i, just_skipped):
                i = skip_fn_reset_clause(stmt, i)
                just_skipped = True
                continue
            if not prev_dot and is_fn_body_start(stmt, i, saw_params, just_skipped):
                break
            just_skipped = False
            if saw_params and not prev_dot and w == "language":
                lang_indices.append(i)
                if i + 1 < len(stmt):
                    nxt = stmt[i + 1]
                    lang = normalize_ident(nxt.value) if nxt.kind in ("IDENT", "STRING") else ""
                else:
                    lang = ""
            elif saw_params and not prev_dot and w == "as" and i + 1 < len(stmt) and stmt[i + 1].kind == "STRING":
                found.append(stmt[i + 1])
        else:
            just_skipped = False
        i += 1
    return lang, lang_indices, found


def extract_routine_bodies(stmt: list[Token]) -> list[tuple[Token, bool]]:
    """Extract `(body_token, is_plpgsql_body)` pairs from `DO` and `CREATE FUNCTION/PROCEDURE`.

    Scans at parenthesis depth 0 across the statement so nested `DO` or
    `CREATE FUNCTION/PROCEDURE` inside PL/pgSQL blocks (e.g. `BEGIN ... END`,
    `IF ... THEN ...`, or `<<label>> ...`) are always extracted cleanly.
    """
    bodies: list[tuple[Token, bool]] = []
    seen: set[int] = set()
    depth = 0
    n = len(stmt)
    for i, tok in enumerate(stmt):
        if tok.kind == "PUNCT" and tok.value == "(":
            depth += 1
            continue
        if tok.kind == "PUNCT" and tok.value == ")":
            depth = max(0, depth - 1)
            continue
        if depth != 0 or tok.kind != "IDENT" or tok.quoted or is_label_ident(stmt, i):
            continue
        if i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == ".":
            continue
        w = norm_ident(tok)
        if w == "do":
            # Valid PG18 DO syntax:
            #   DO [LANGUAGE lang] 'code'
            #   DO 'code' [LANGUAGE lang]
            if i + 1 < n and stmt[i + 1].kind == "STRING":
                body_tok = stmt[i + 1]
                lang = "plpgsql"
                if (
                    i + 3 < n
                    and stmt[i + 2].kind == "IDENT"
                    and not stmt[i + 2].quoted
                    and norm_ident(stmt[i + 2]) == "language"
                ):
                    lt = stmt[i + 3]
                    lang = normalize_ident(lt.value) if lt.kind in ("IDENT", "STRING") else ""
                if id(body_tok) not in seen:
                    seen.add(id(body_tok))
                    bodies.append((body_tok, lang == "plpgsql"))
            elif (
                i + 3 < n
                and stmt[i + 1].kind == "IDENT"
                and not stmt[i + 1].quoted
                and norm_ident(stmt[i + 1]) == "language"
                and stmt[i + 3].kind == "STRING"
            ):
                lt = stmt[i + 2]
                lang = normalize_ident(lt.value) if lt.kind in ("IDENT", "STRING") else ""
                body_tok = stmt[i + 3]
                if id(body_tok) not in seen:
                    seen.add(id(body_tok))
                    bodies.append((body_tok, lang == "plpgsql"))
        elif w == "create":
            idx = i + 1
            while idx < n and stmt[idx].kind == "IDENT" and not stmt[idx].quoted and norm_ident(stmt[idx]) in ("or", "replace"):
                idx += 1
            if idx < n and stmt[idx].kind == "IDENT" and not stmt[idx].quoted and norm_ident(stmt[idx]) in ("function", "procedure"):
                lang, _, found = scan_create_fn_header(stmt, idx)
                for body_tok in found:
                    if id(body_tok) not in seen:
                        seen.add(id(body_tok))
                        bodies.append((body_tok, lang == "plpgsql"))
    return bodies
