"""Slim, fail-closed static migration guard against person-location schema drift.

Paired with live PG18 catalog verification (Layer 1, #3195), this --no-database
fast-check guard enforces four mathematically fail-closed invariants over SQL
migrations with zero constant-folding emulator and zero grammar arms race
(Refs #2214):
  1. Identifiers, strings & comments: reject person-location & device-tracking
     concepts across NFKD + pre/post-NFKD homoglyphs, U&/UESCAPE, byte-level
     E'...' hex/octal escapes & adjacent-literal joins, X'...' hex, bytea
     escapes, and nested comments, while preserving campus/building/zone/room/
     place vocabulary.
  2. Spatial & network types/functions (Invariant A): exact normalized
     identifier matching for PG18 geometric/network/PostGIS base types (plus
     `_point`, `_inet`, ...) and spatial/network functions (`width`, `height`,
     `area`, `center`, `diameter`, `radius`, `npoints`, `inet_*`, `st_*`, ...).
  3. Escape hatches (Invariant C): reject dynamic `EXECUTE` (outside
     `CREATE TRIGGER ... EXECUTE FUNCTION|PROCEDURE`, `GRANT|REVOKE EXECUTE`,
     and pinned landed hardening migrations), `*_to_xml*`/`xml*`, `pg_read_*`/
     `pg_ls_*`/`pg_stat_file*`, `to_reg*`/`reg*in|out|recv|send`, `pg_input_*`,
     `lo_*`/`loread`/`lowrite`, `dblink*`, `*_fdw`, `postgis*`, `earthdistance`,
     `cube`, `COPY`, `CREATE LANGUAGE`, `ALTER SYSTEM`, `LOAD`, `IMPORT`,
     `PREPARE`, `session_replication_role`, and unpinned `set_config`.
  4. Pinned-DDL ratchet: exact (filename, sha256) pinning of landed migrations
     using `VIEW`/`MATERIALIZED VIEW`, `CREATE SCHEMA|EXTENSION|EVENT TRIGGER`,
     `ALTER FUNCTION`, or `jsonb` columns/returns; strict `pg_catalog`/`pg_toast`/
     `pg_temp`/`information_schema` rules; rejection of unpinned DDL classes,
     CTAS, `LIKE`, `INHERITS`, `OF`, and top-level `SELECT ... INTO`.
"""

from __future__ import annotations

import dataclasses
import hashlib
import pathlib
import re
import time
import unicodedata
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[3]
MIGRATIONS_DIR = REPO_ROOT / "db" / "migrations"


# ---------------------------------------------------------------------------
# 1. Unicode normalization & homoglyph folding (BEFORE and AFTER NFKD)
# ---------------------------------------------------------------------------

_HOMOGLYPH_PAIRS = (
    # Cyrillic lower/upper (including \u04bb/\u04ba shha, \u04af/\u04ae, \u04bd, \u0454, \u04e9)
    "\u0430a \u0410a \u0432b \u0412b \u0441c \u0421c \u0435e \u0415e "
    "\u043dh \u041dh \u04bbh \u04bah \u0456i \u0406i \u0458j \u0408j "
    "\u043ak \u041ak \u049bk \u049ak \u043cm \u041cm \u043eo \u041eo "
    "\u04e9o \u04e8o \u0440p \u0420p \u0455s \u0405s \u0442t \u0422t "
    "\u0443y \u0423y \u04afy \u04aey \u0445x \u0425x \u0433r \u043fn "
    "\u0451e \u0401e \u0454e \u0404e \u04bde \u04bce \u0457i \u0407i "
    "\u04cfl \u04c0l \u0501d \u0500d \u051bq \u051aq \u051dw \u051cw "
    "\u0475v \u0474v \u0493f \u0492f "
    # Greek including lunate sigma (\u03f2, \u03f9) & yot (\u03f3)
    "\u03b1a \u0391a \u03b2b \u0392b \u03b5e \u0395e \u03f5e \u03b6z \u0396z "
    "\u03b7n \u0397h \u03b9i \u0399i \u03f3j \u037fj \u03bak \u039ak \u03f0k "
    "\u03bcu \u039cm \u03bdv \u039dn \u03bfo \u039fo \u03c1p \u03a1p \u03c4t "
    "\u03a4t \u03c5u \u03a5y \u03c7x \u03a7x \u03f2c \u03f9c \u037bc \u03c2s "
    "\u03c3s \u03c9w "
    # Armenian (\u0570, \u0578, \u057d, \u0581 & peers)
    "\u0561a \u0565e \u056cl \u0570h \u0576n \u0578n \u057cn \u057du "
    "\u0581g \u0584q \u0585o \u0540h \u054du \u054fs \u0555o "
    # Latin extended / IPA / full small-caps alphabet (a-z incl. \u029f, \ua731, \ua730, \u0262, \u0299, \ua7af)
    "\u0131i \u0237j \u017fs \u0251a \u0255c \u025be \u0259e \u0192f \u0261g "
    "\u0262g \u0266h \u0268i \u026ai \u028fy \u0280r \u027er \u0279r \u0299b "
    "\u029ch \u029fl \u0274n \u0272n \u0273n \u0275o \u00f8o \u00d8o \u0282s "
    "\u0288t \u0289u \u028au \u028bv \u026fw \u0290z \u2113l \u210eh \u212ak "
    "\u1d00a \u1d04c \u1d05d \u1d07e \ua730f \u1d0aj \u1d0bk \u1d0dm \u1d0fo "
    "\u1d18p \ua7afq \ua731s \u1d1bt \u1d1cu \u1d20v \u1d21w \u1d22z"
)
_HOMOGLYPHS = str.maketrans({p[0]: p[1] for p in _HOMOGLYPH_PAIRS.split()})
_INVISIBLE_FILLERS = frozenset(
    "\u1680\u2028\u2029\u2800\u3164\u115f\u1160\uffa0\u17b4\u17b5\u180b\u180c"
    "\u180d\u180e\u180f\u034f\U00013441\U00013442\U00016fe4\U0001bc9d\U0001d159"
)
_TRAILING_DIGITS_RE = re.compile(r"(?<=[a-z])\d+(?=_|$)")


def normalize_text(text: str, *, strip_all_cc: bool = False) -> str:
    """Fold homoglyphs BEFORE and AFTER NFKD and strip Mn/Cf/Cc/invisible fillers."""
    if text.isascii() and text.isprintable():
        return text.lower()
    decomposed = unicodedata.normalize("NFKD", text.translate(_HOMOGLYPHS))
    stripped = "".join(
        c for c in decomposed
        if unicodedata.category(c) not in ("Mn", "Cf")
        and c not in _INVISIBLE_FILLERS
        and not (unicodedata.category(c) == "Cc" and (strip_all_cc or c not in "\t\n\r\f\v"))
    )
    return stripped.translate(_HOMOGLYPHS).lower()


# ---------------------------------------------------------------------------
# 2. PG18 Lexical Tokenizer (~200 lines)
# ---------------------------------------------------------------------------

class MigrationLexError(ValueError):
    """Raised on malformed/unterminated SQL lexical constructs (fail-closed)."""


@dataclasses.dataclass(frozen=True)
class Token:
    kind: str  # IDENT, STRING, COMMENT, OP, PUNCT, NUM
    raw: str
    value: str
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
_MULTI_OPS = ("::", ":=", "<>", "!=", "<=", ">=", "->>", "->", "#>>", "#>", "||", "@>", "<@", "?&", "?|")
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
            comments.append(Token("COMMENT", sql[pos:end], sql[pos + 2 : end], line))
            if end >= n:
                return n, line, saw_nl, comments
            saw_nl, line = True, line + 1
            pos = end + (2 if sql[end : end + 2] == "\r\n" else 1)
        elif ch == "/" and sql[pos : pos + 2] == "/*":
            start, start_line = pos, line
            pos, line, nl_in = _scan_block_comment(sql, pos, line)
            comments.append(Token("COMMENT", sql[start:pos], sql[start + 2 : pos - 2], start_line))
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


def tokenize_pg18(sql: str) -> list[Token]:
    """Tokenize PostgreSQL 18 SQL with full comment, string, and escape fidelity."""
    tokens, pos, n, line = [], 0, len(sql), 1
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
            tokens.append(Token("COMMENT", sql[pos:end], sql[pos + 2 : end], line))
            pos = end
            continue
        if ch == "/" and sql[pos : pos + 2] == "/*":
            start, start_line = pos, line
            pos, line, _ = _scan_block_comment(sql, pos, line)
            tokens.append(Token("COMMENT", sql[start:pos], sql[start + 2 : pos - 2], start_line))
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
                tokens.append(Token("STRING", sql[start:pos], body, start_line))
                continue
        if ch in "uU" and sql[pos + 1 : pos + 3] == '&"':
            start, start_line = pos, line
            raw_b, pos, line = _read_quoted(sql, pos + 2, line, '"', False)
            esc, pos, line = _read_uescape(sql, pos, line, tokens)
            val = _decode_uescape(raw_b.decode("utf-8", errors="replace"), esc, start_line)
            tokens.append(Token("IDENT", sql[start:pos], val, start_line, quoted=True))
            continue
        if ch == '"':
            start, start_line = pos, line
            raw_b, pos, line = _read_quoted(sql, pos, line, '"', False)
            tokens.append(Token("IDENT", sql[start:pos], raw_b.decode("utf-8", errors="replace"), start_line, quoted=True))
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
            tokens.append(Token("STRING", sql[start:pos], val, start_line))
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
            tokens.append(Token("STRING", sql[start:pos], val, start_line, is_escape=had_esc))
            continue
        if ch.isdigit() or (ch == "." and pos + 1 < n and sql[pos + 1].isdigit()):
            m = _NUM_RE.match(sql, pos)
            if m:
                tokens.append(Token("NUM", m.group(0), m.group(0), line))
                pos = m.end()
                continue
        m = _IDENT_RE.match(sql, pos)
        if m:
            tokens.append(Token("IDENT", m.group(0), m.group(0).lower(), line))
            pos = m.end()
            continue
        if ch in "()[],;.":
            tokens.append(Token("PUNCT", ch, ch, line))
            pos += 1
            continue
        op = next((o for o in _MULTI_OPS if sql.startswith(o, pos)), None)
        if op:
            tokens.append(Token("OP", op, op, line))
            pos += len(op)
            continue
        if ch in _OP_CHARS:
            tokens.append(Token("OP", ch, ch, line))
            pos += 1
            continue
        raise MigrationLexError(f"unexpected character {ch!r} at line {line}")
    return tokens


def _decode_bytea_escapes(text: str) -> str:
    """Decode PostgreSQL bytea hex (\\x...) or octal (\\NNN) escapes if present."""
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
# 3. Exact Pinned Landed Migrations & Forbidden Vocabularies
# ---------------------------------------------------------------------------

# Pin flags: D=DDL(VIEW/SCHEMA/EXTENSION/EVENT TRIGGER/ALTER FUNCTION),
#            E=dynamic EXECUTE, J=JSONB col/return, C=policy comment citation,
#            F=legacy `family` col (0005), B=legacy `box` var (0127/0146).
PINNED_MIGRATIONS: dict[str, tuple[str, str]] = {
    "0001_tenants_and_rls.sql": ("f98064ad0abb25928bc2f1005c67626bc7cae642564ba82d15f3b4da4c1471df", "D"),
    "0002_sealed_store.sql": ("784601f174778ec302a3201839f4693f4edd100686395b3fcf0684fff2b23476", "J"),
    "0004_intake_and_cures.sql": ("ec8c1c7458462fab436eb3a1b73d036b95aa91ee40b8ed84de14257f9f573d04", "DJ"),
    "0005_releases.sql": ("af116937959cdf5b7e2ecb6c93602f959b33caedcb6eead288047d40292f3a80", "JF"),
    "0006_approvals_and_projections.sql": ("cd65ffbe716555752233d11970f69cfe13b6693a7e26cb0db136cea2f3ab32bd", "J"),
    "0007_retention_and_residue.sql": ("3cf852bc440ea536972ea7842d81624c50473fa2755d742f747d579b10bfbf92", "J"),
    "0009_anchor_resolution.sql": ("a4456dfa6edbc3a4c3d10fba7a8eb08ec758ab41acaea4fe9e4e045e092e6096", "D"),
    "0011_content_keys.sql": ("abae4d1765b3be034af017958c94a7671b49dac2d988fe7aab7a2476d24fec0f", "C"),
    "0015_console_read_path.sql": ("2d0afb6fd61bdce25c5142b5c21bb5bd0392995aba988370fa0c3b8567a61bd2", "D"),
    "0016_queue_is_cards.sql": ("2b032394d93069ca2837992d4b46a59e98c0ec2ca37c6956279ab0ba0153e153", "D"),
    "0017_console_definer_view.sql": ("39b04ef9534e6867657995df292c85710b768bd107607260801c56349ba94072", "D"),
    "0018_one_triage_order.sql": ("d16831f5081dca95e06a3d74d3a431ab23799b6b3f225d16bdfa2c11c5b46f93", "D"),
    "0019_queue_honesty.sql": ("9b45fad4a2fd2f5cb867a3e01afa37f02a36313e7ffdfb62a1bd3e9226e88360", "D"),
    "0020_overflow_is_visible.sql": ("404e1b843ceb844f9f0813de9dbc68404603d9f1db41e4815169fd93b68b3356", "D"),
    "0021_shred_from_the_record.sql": ("d09946a123862d782f3092e3c7461298a28f48eec4f7f91c44034c1f68b239e7", "D"),
    "0022_no_phantom_cards.sql": ("425d4d8d26edf7a7209ef4ee35cff339746a7ab6fcad493a433926b27cbf7fd3", "D"),
    "0023_backlog_says_deferred.sql": ("93241700819b84699ee5c2f4f5f62d1cf190cd3c71a0e89b9219b4d36120ab7c", "D"),
    "0024_the_queue_filters_early.sql": ("8306896c3097162eb511ba3226511afb5c0a89e03bc442ffd4106e955baae29d", "D"),
    "0025_raw_is_not_understood.sql": ("4e733bb36450d6baad7f183d973e81b3a52c8b69585b1c5bdc440d6f033ba51b", "D"),
    "0026_declined_is_not_understood.sql": ("41eba45160991b339a972dfca3d86f29b85590d88108a6ee89fef8eea892204e", "D"),
    "0027_the_comment_says_four_states.sql": ("2e6bbb7981d3ff6150cea67fe592eba2758e1673408ccfcd403367a59e355dcd", "D"),
    "0028_the_evidence_and_its_read_time_shield.sql": ("df08842370adbd4c0129e4039f779100852fbf0c8c2f7cadfb5188f61972efcb", "D"),
    "0029_the_shield_learns_about_shredding.sql": ("b2e6eb476566245a15ec32cf73c93aa8107208f6007108f6e35a6081116fa8ff", "D"),
    "0030_the_shred_follows_the_ancestry.sql": ("aeb5a3929c82d97b85b0581b45bf450914425d1a731dabe480084b9e163b1368", "D"),
    "0031_the_graph_release.sql": ("3bff2393282fe4c53919122be6646be7064681c6c554dfa2843c9591f5cb0732", "DJ"),
    "0033_the_quarantine_follows_the_edges.sql": ("c7027e4890a918aa7e6d5a9d33bf7b375706915bfc5a43850408fdc882447b4f", "D"),
    "0034_the_type_gate_survives_replica_mode.sql": ("9f4ec30d7c435e37884b8ffacee77398856f9e9131e619926bb420c19a19f166", "E"),
    "0035_the_ri_hardening_becomes_a_law.sql": ("ed6db61ec5572fa2a04772b79223787069b664a7e19a0e334ac8e5b9b3c52fe5", "DE"),
    "0038_the_queue_owes_the_implicated_chain_its_silence.sql": ("3f09b1490d7938ebcd8345a3609072a4573ca69541b8a2b449cd55da3d5433b8", "D"),
    "0039_in_force_means_most_recently_ratified.sql": ("fd38781319641d6e068133dc7fc53ced636928abaea91806a6ab63315914d840", "D"),
    "0046_the_hardening_stops_naming_its_tables.sql": ("277e59d24400dce5d045e09480c5f2ac4033a05a71cecb12833d94395c1db9fa", "E"),
    "0047_the_hardening_stops_naming_its_schema.sql": ("669fdb1db106ec2e84b78b5c63cf7518504ed6ebe6a63aa9334fa754cd6e1fa6", "E"),
    "0048_the_assignment_and_the_restraint.sql": ("34923afca1643bd8385dc4052f7ae88a6e6ec548912b56ba6b407ef1851aed73", "DC"),
    "0049_the_incumbent_and_the_person_i_left_out.sql": ("d66a808e3a521c49784439143a29cfaf6cfa4e4fa3bb293179a667bdff2dd09c", "D"),
    "0050_the_memberships_mirror.sql": ("63956b3a676d04ed626661e506f597773389c764b91c918f390b801d2225529b", "C"),
    "0051_the_map_assembled_across_relations.sql": ("e13ea9d91fd86a01a631e008b27f9ee92556d5f6f01a5b931f95edca29888287", "DC"),
    "0052_the_expansion_law_reaches_its_reader.sql": ("ef6568191b3c9ab98fe137ad3629595521bbabdcb423a4400d429d427d45e2e3", "D"),
    "0053_the_replace_erased_what_0033_warned_about.sql": ("dcd91b88c3483c7cc5863c8de4febe20b0bc7df3329272c109e0482ef145922c", "D"),
    "0066_the_breaker_holds_state.sql": ("47d8b6669489c9bca22de3e2e9ca8d94acb1141fd566e0b1d1bef8601550363b", "J"),
    "0067_the_kill_switch_and_the_cap_are_stored.sql": ("35e702c03caf47ab03729411749ed3eda07453f2f21204330c69a9c3c56a9da3", "J"),
    "0092_the_seat_gets_a_witnessed_name.sql": ("e5e1a2bb6675fcedf634bd5f62c132589b84d0b2cf7d55e99a07c8f3fafa604d", "D"),
    "0103_the_words_a_person_reads_have_a_release.sql": ("8a12db0ea898d8059aa13bab4df34a3153b18ddad151460e59d2424b80d14dbe", "J"),
    "0109_a_stated_line_may_not_reverse_itself.sql": ("844a806a860c1b29632060d6e07566059e4603837229290f3622e27ca10e9d25", "E"),
    "0113_card_deadline_floors_the_queue.sql": ("0f11d61c44fd566fe20220e9d57711f176d61ac80f1667cbe008fbaa9efaa718", "D"),
    "0116_the_role_that_rls_binds.sql": ("fb19c3d250818312d4330a78f65c504916b5513a204bd88b5cf92d701e9aebf4", "D"),
    "0124_a_shreddable_home_for_ai_prose.sql": ("05a476134d44a3fd93e7edf448f43ff492308dcf6f1b330dfb22c68120bf11eb", "DJ"),
    "0127_governed_emergency_handoff.sql": ("1820b88539a73468c0b3fdeed7ac69ce747dcb5d0b3426e3954d79db896a5828", "JB"),
    "0129_the_hardener_names_its_catalogs.sql": ("919e8642d1ff0b4975118f34d6642bd0267f140d05c845f0d6810fde3733613d", "E"),
    "0133_native_refusal_reaches_triage.sql": ("2c073d89dec9578b4665e60911e0f852f6c3df789998deb9ffaba1fee587ff8b", "D"),
    "0135_the_hardener_rechecks_each_pending_trigger.sql": ("8ce5ae87d6fb91592fd434aa3af41a58a9c258c6889423dff0aaca4834968c61", "E"),
    "0146_a_callback_ahead_of_the_clock_is_handed_to_a_human.sql": ("83a5c92a8543853ee5072089f89900dc42c335f73386a76d15e7a3971ece0a51", "B"),
    "0157_two_human_dual_control.sql": ("5885794243283b53bd1a5a42a9306b3956286972b1d83feb40935c8af74a3b69", "J"),
}

PINNED_SAFE_SET_CONFIG_SETTINGS: frozenset[str] = frozenset()
ALLOWED_PG_CATALOG_REFS = frozenset(
    "- -> ? ~ bool clock_timestamp current_setting format isfinite jsonb "
    "jsonb_array_elements_text jsonb_build_object jsonb_each jsonb_typeof "
    "lower make_interval now octet_length pg_attribute pg_class "
    "pg_current_xact_id pg_namespace pg_roles pg_trigger regclass "
    "row_security_active substr text to_jsonb unnest uuid xid8".split()
)

_BASE_SPATIAL_NET = frozenset(
    "point line lseg box path polygon circle inet cidr macaddr macaddr8 "
    "geometry geography raster topogeometry cube earth".split()
)
FORBIDDEN_BASE_TYPES = _BASE_SPATIAL_NET | frozenset(f"_{t}" for t in _BASE_SPATIAL_NET)
FORBIDDEN_SPATIAL_NET_FUNCS = frozenset(
    "width height area center diameter radius npoints slope host hostmask masklen "
    "netmask network set_masklen broadcast abbrev family point_distance "
    "box_contain_pt pt_contained_poly pt_contained_circle network_subeq "
    "network_sub network_sup network_supeq network_overlap inetnot inetand "
    "inetor inetpl inetmi inetmi_int8 inet_same_family inet_merge on_pb on_pl "
    "on_ps on_ppath on_sb on_sl pclose popen isclosed isopen isvertical "
    "ishorizontal isperp isparallel bound_box diagonal ll_to_earth earth_distance "
    "pg_stat_get_activity pg_stat_get_ssl pg_stat_get_gssapi pg_stat_activity "
    "pg_stat_ssl pg_stat_gssapi pg_stat_replication pg_stat_get_wal_senders "
    "pg_stat_wal_receiver pg_hba_file_rules pg_file_settings".split()
)
FORBIDDEN_SPATIAL_NET_PREFIXES = (
    "inet_client_", "inet_server_", "pg_stat_get_backend_client_", "st_", "postgis",
    "point_", "line_", "lseg_", "box_", "path_", "poly_", "polygon_", "circle_",
    "inet_", "cidr_", "macaddr", "network_", "earth_", "cube_", "geo_",
    "close_p", "close_l", "close_s", "dist_p", "dist_c", "dist_s", "dist_l",
    "inter_lb", "inter_sb", "inter_sl", "gist_box_", "gist_circle_",
    "gist_point_", "gist_poly_", "spgist_box_", "spgist_poly_",
)
_FORBIDDEN_REG_TYPES = frozenset(
    "regtype regproc regprocedure regoper regoperator regnamespace regrole "
    "regcollation regconfig regdictionary regdatabase".split()
)
FORBIDDEN_ESCAPE_EXACT = (
    frozenset(
        "xml _xml xmltable xmlparse xmlserialize xmlpi xmlroot xmlforest xmlconcat "
        "xmlelement xmlattributes xmlagg xmlexists xpath xpath_exists jsonpath _jsonpath "
        "pg_input_is_valid pg_input_error_info loread lowrite postgres_fdw file_fdw "
        "earthdistance cube pg_read_all_data pg_read_all_stats pg_monitor "
        "pg_read_server_files pg_write_server_files pg_execute_server_program "
        "pg_logdir_ls".split()
    )
    | _FORBIDDEN_REG_TYPES
    | frozenset(f"_{t}" for t in _FORBIDDEN_REG_TYPES)
)
FORBIDDEN_ESCAPE_PREFIXES = (
    "pg_read_file", "pg_read_binary_file", "pg_ls_", "pg_stat_file",
    "pg_file_write", "to_reg", "lo_", "dblink", "postgis", "xml",
)
_FORBIDDEN_GUCS = frozenset({
    "session_replication_role", "standard_conforming_strings", "backslash_quote",
})
_REG_IO_RE = re.compile(
    r"^reg(?:type|proc|procedure|oper|operator|class|namespace|role|"
    r"collation|config|dictionary|database)(?:in|out|recv|send)$"
)
_PERSON_LOC_RE = re.compile(
    r"(?<![a-z0-9])(?:"
    r"latitude|longitude|lat|lon|lng|lat_e7|lon_e7|lng_e7|"
    r"lat[\s_-]*lo?ng?|lo?ng?[\s_-]*lat|latlng|latlon|"
    r"gps|gnss|geohash|geojson|geolocation|geopoint|geocoords?|geofenc(?:e|ing)|"
    r"geometry|geography|coords|coordinates|coordinate|"
    r"bssid|ssid|imei|imsi|iccid|idfa|macaddr8?|triangulat(?:e|ion)|trilateration|"
    r"waypoints?|breadcrumbs?|h3_index|s2_cell_id|device_fingerprint|"
    r"remote_addr|client_addr|postal_code|zip_code|last_known_location|"
    r"(?:user|person|member|reporter|device|actor|operator|caller|subject|human|"
    r"student|staff|employee|resident|patient|visitor|client|individual|account|"
    r"session|phone|mobile|handset)[\s_-]*(?:location|loc|position|coords?|"
    r"coordinates?|lat|lng|lon|geo|ip|mac|track|tracking|trace|trail|whereabouts|"
    r"movement|trajectory)|"
    r"(?:home|street|residential|physical|mailing|billing|postal|live|current|"
    r"last|recent|precise|exact|gps|geo|device|mobile|cell|wifi|ip)[\s_-]*"
    r"(?:address|location|coords?|coordinates?)|"
    r"(?:ip|ipv4|ipv6|mac|wifi|wlan|bluetooth|ble|nfc|rfid|uwb)[\s_-]*"
    r"(?:addr|address|mac|beacon|fingerprint|scan)|"
    r"(?:client|remote|source|src|origin|visitor|caller|peer|forwarded|real|"
    r"request|session|user|member|reporter|device)[\s_-]*"
    r"(?:ip|ipv4|ipv6|ip_addr|ip_address)|"
    r"(?:cell|cellular|mobile|radio)[\s_-]*(?:tower|cid|lac|tac|mcc|mnc|site)|"
    r"(?:wifi|wlan|bluetooth|ble|ibeacon|eddystone)[\s_-]*(?:mac|bssid|ssid|beacon|rssi)|"
    r"beacon[\s_-]*(?:id|uuid|mac|rssi|ping|location|track)|"
    r"location[\s_-]*(?:history|trace|trail|log|logs|track|tracking|ping|pings|"
    r"event|events|sample|samples|stream|update|updates|stamp|timestamp|data|"
    r"payload|meta|metadata|snapshot|fix|accuracy|precision|radius)|"
    r"(?:tracking|tracker|telemetry)[\s_-]*(?:id|token|pixel|cookie|beacon|location)|"
    r"geo[\s_-]*(?:point|coords?|coordinates?|location|loc|lat|lng|lon|hash|json|"
    r"fence|spatial|data|ip)|"
    r"x[\s_-]*forwarded[\s_-]*for|true[\s_-]*client[\s_-]*ip|cf[\s_-]*connecting[\s_-]*ip"
    r")(?![a-z0-9])"
)
_PERSON_COL_RE = re.compile(
    r"^(?:(?:person|member|user|reporter|student|staff|employee|resident|patient|"
    r"visitor|caller|subject|individual|account|human|actor)_"
    r"(?:id|ref|uuid|key|handle|name|code)|uid)$"
)
_PLACE_COL_RE = re.compile(
    r"^(?:(?:room|building|bldg|floor|wing|hall|dorm|suite|apt|apartment|unit|"
    r"campus_zone|physical_zone|place|site|venue|facility|loc|location|sector|"
    r"quad|lot|gate|door|checkpoint|kiosk|terminal|desk|office|classroom|lab)_"
    r"(?:id|ref|code|name|number|num|no|label)|"
    r"room|building|bldg|floor|wing|hall|dorm|campus_zone|physical_zone|location|"
    r"(?:last_seen|current)_(?:room|building|floor|hall|wing|place|campus_zone))$"
)
_PERSON_TABLES = frozenset(
    "ai_prose declared_dependencies dek_registry deliveries endpoint_suppressions "
    "member_contacts member_sign_ins memberships reports restore_reach_tasks "
    "retention_clocks".split()
)

_CREATE_MODS = frozenset(
    "or replace temp temporary recursive materialized unlogged global local "
    "trusted procedural unique concurrently if not exists constraint".split()
)
_ALLOWED_CREATE = frozenset({"table", "index", "function", "procedure", "trigger", "policy"})
_PINNABLE_CREATE = frozenset({"view", "schema", "extension", "event", "role"})
_ALLOWED_ALTER = frozenset({"table", "index", "trigger", "policy"})
_PINNABLE_ALTER = frozenset({"view", "materialized", "function", "role"})
_ALLOWED_DROP = frozenset({"table", "index", "trigger", "policy"})
_ALTER_TBL_DROP_SUBS = frozenset({"column", "constraint", "default", "not", "expression", "identity"})
_ALTER_TBL_COL_ACTIONS = frozenset({"set", "drop", "add", "restart", "type", "reset"})
_DDL_DML_HEADS = frozenset(
    "create alter drop truncate insert update delete merge grant revoke "
    "comment lock vacuum analyze reindex cluster security".split()
)
_PGCAT_CLAUSE_STOPS = frozenset(
    "where values set using returning select default returns as is to having "
    "order group limit when and case then else between like ilike check add "
    "column constraint from into".split()
)
_JSON_TYPES = frozenset({"json", "jsonb", "_json", "_jsonb", "xml", "_xml", "jsonpath", "_jsonpath"})
_J_ROW_BASE = frozenset(
    "report_meta ai_prose ai_runs appeals approval_tokens approvals "
    "assertion_ratifications card_evidence coherence_tasks dual_control_requests "
    "edge_expansion edges emergency_handoff_artifacts emergency_handoff_attempts "
    "emergency_handoff_outbox emergency_handoff_permits "
    "emergency_handoff_revocations emergency_handoff_settings "
    "emergency_handoffs event_staging events graph_edges graph_nodes "
    "graph_releases impact_deltas impact_snapshots intake_overflow legal_holds "
    "nodes notices ontology_types outbox pipeline_claims provider_health "
    "releases reports routing_records send_policy staging_quarantine".split()
)
_J_ROW_TYPES = _J_ROW_BASE | frozenset(f"_{t}" for t in _J_ROW_BASE)
_KNOWN_VIEWS = frozenset({
    ("console", "card_assignment"),
    ("console", "card_evidence"),
    ("console", "intake_backlog"),
    ("console", "queue"),
    ("graph", "edge_expansion"),
    ("graph", "edges"),
    ("graph", "nodes"),
    ("graph", "releases"),
    ("spine", "card_triage_signals"),
})
_KNOWN_VIEW_NAMES = frozenset(v for _, v in _KNOWN_VIEWS)
_ALLOWED_LANGS = frozenset({"sql", "plpgsql"})
_PLPGSQL_SPLIT_KWS = frozenset({"begin", "atomic", "then", "else", "loop"})
_FN_RETURN_PREV_KWS = frozenset({"returns", "setof", "type", "support", "to", "language", "reset"})
_SP_END_KWS = frozenset(
    "as language volatile stable immutable security returns return begin set reset "
    "strict called cost rows parallel leakproof not window support transform external".split()
)


# ---------------------------------------------------------------------------
# 4. Statement Splitting, Recursive Body Extraction & Invariant Enforcement
# ---------------------------------------------------------------------------

def _norm(tok: Token) -> str:
    return normalize_text(tok.value, strip_all_cc=True) if tok.kind == "IDENT" else ""


def _split_statements(code_tokens: list[Token]) -> list[list[Token]]:
    stmts, cur, depth = [], [], 0
    for tok in code_tokens:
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


def _strip_leading_plpgsql_labels(toks: list[Token]) -> list[Token]:
    """Strip one or more leading PL/pgSQL <<label>> prefixes from a statement."""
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


def _is_label_ident(toks: list[Token], k: int) -> bool:
    """True iff toks[k] is the identifier inside a <<label>> construct."""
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


def _skip_fn_set_clause(toks: list[Token], i: int) -> int:
    """Given unquoted SET at toks[i] in a CREATE FUNCTION/PROCEDURE header, return index after the clause."""
    n = len(toks)
    j = i + 1
    if j >= n or toks[j].kind != "IDENT":
        return j
    w1 = _norm(toks[j]) if not toks[j].quoted else ""
    if j + 1 < n and toks[j + 1].kind == "IDENT" and not toks[j + 1].quoted:
        w2 = _norm(toks[j + 1])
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
        and toks[j].kind == "IDENT" and not toks[j].quoted and _norm(toks[j]) == "from"
        and toks[j + 1].kind == "IDENT" and not toks[j + 1].quoted and _norm(toks[j + 1]) == "current"
    ):
        return j + 2
    if j < n and (
        (toks[j].kind == "OP" and toks[j].value == "=")
        or (toks[j].kind == "IDENT" and not toks[j].quoted and _norm(toks[j]) == "to")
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
            or (toks[j].kind == "IDENT" and not toks[j].quoted and _norm(toks[j]) == "default")
        ):
            return j + 1
    return j


def _skip_fn_reset_clause(toks: list[Token], i: int) -> int:
    """Given unquoted RESET at toks[i] in a CREATE FUNCTION/PROCEDURE header, return index after the clause."""
    n = len(toks)
    j = i + 1
    if j < n and toks[j].kind == "IDENT":
        j += 1
        while j + 1 < n and toks[j].kind == "PUNCT" and toks[j].value == "." and toks[j + 1].kind == "IDENT":
            j += 2
    return j


def _is_fn_body_start(toks: list[Token], i: int, saw_params: bool, just_skipped: bool = False) -> bool:
    """True iff unquoted IDENT toks[i] at depth 0 starts a SQL-standard function body (BEGIN ATOMIC or RETURN)."""
    if not saw_params:
        return False
    w = _norm(toks[i])
    if w == "begin":
        return (
            i + 1 < len(toks)
            and toks[i + 1].kind == "IDENT"
            and not toks[i + 1].quoted
            and _norm(toks[i + 1]) == "atomic"
        )
    if w == "return":
        if just_skipped:
            return True
        prev = toks[i - 1]
        if prev.kind == "OP" and prev.value == "=":
            return False
        if prev.kind == "PUNCT" and prev.value in (",", "."):
            return False
        if prev.kind == "IDENT" and not prev.quoted and _norm(prev) in _FN_RETURN_PREV_KWS:
            return False
        return True
    return False


def _scan_create_fn_header(sub: list[Token], fn_kw_idx: int) -> tuple[str, list[int], list[Token]]:
    """Scan a CREATE FUNCTION/PROCEDURE header for LANGUAGE clauses and AS body strings."""
    lang, depth, saw_params, just_skipped = "", 0, False, False
    lang_indices: list[int] = []
    found: list[Token] = []
    i = fn_kw_idx + 1
    while i < len(sub):
        t = sub[i]
        if t.kind == "PUNCT" and t.value == "(":
            depth += 1
            just_skipped = False
        elif t.kind == "PUNCT" and t.value == ")":
            if depth == 1:
                saw_params = True
            depth = max(0, depth - 1)
            just_skipped = False
        elif depth == 0 and t.kind == "IDENT" and not t.quoted:
            w = _norm(t)
            prev_dot = sub[i - 1].kind == "PUNCT" and sub[i - 1].value == "."
            if saw_params and not prev_dot and w == "set":
                i = _skip_fn_set_clause(sub, i)
                just_skipped = True
                continue
            if saw_params and not prev_dot and w == "reset":
                i = _skip_fn_reset_clause(sub, i)
                just_skipped = True
                continue
            if not prev_dot and _is_fn_body_start(sub, i, saw_params, just_skipped):
                break
            just_skipped = False
            if saw_params and not prev_dot and w == "language":
                lang_indices.append(i)
                if i + 1 < len(sub):
                    nxt = sub[i + 1]
                    lang = _norm(nxt) if (nxt.kind == "IDENT" and not nxt.quoted) else ""
                else:
                    lang = ""
            elif saw_params and not prev_dot and w == "as" and i + 1 < len(sub) and sub[i + 1].kind == "STRING":
                found.append(sub[i + 1])
        else:
            just_skipped = False
        i += 1
    return lang, lang_indices, found


def _substatements(stmt: list[Token]) -> list[list[Token]]:
    stripped = _strip_leading_plpgsql_labels(stmt)
    out, depth = [stripped] if stripped else [], 0
    for i, tok in enumerate(stmt):
        if tok.kind == "PUNCT" and tok.value == "(":
            depth += 1
        elif tok.kind == "PUNCT" and tok.value == ")":
            depth = max(0, depth - 1)
        elif (
            depth == 0
            and tok.kind == "IDENT"
            and not tok.quoted
            and _norm(tok) in _PLPGSQL_SPLIT_KWS
            and not _is_label_ident(stmt, i)
            and i + 1 < len(stmt)
        ):
            sub = _strip_leading_plpgsql_labels(stmt[i + 1 :])
            if sub:
                out.append(sub)
    return out


def _extract_body_strings(stmt: list[Token]) -> list[tuple[Token, bool]]:
    """Extract (body_token, is_plpgsql_body) pairs from DO and CREATE FUNCTION/PROCEDURE."""
    bodies: list[tuple[Token, bool]] = []
    seen: set[int] = set()
    for sub in _substatements(stmt):
        head = _norm(sub[0]) if sub else ""
        if head == "do":
            lang, depth = "plpgsql", 0
            for i in range(1, len(sub)):
                t = sub[i]
                if t.kind == "PUNCT" and t.value in "()":
                    depth = depth + 1 if t.value == "(" else max(0, depth - 1)
                elif depth == 0 and t.kind == "IDENT" and not t.quoted and _norm(t) == "language" and i + 1 < len(sub):
                    nxt = sub[i + 1]
                    lang = _norm(nxt) if (nxt.kind == "IDENT" and not nxt.quoted) else ""
            for tok in sub[1:]:
                if tok.kind == "STRING" and id(tok) not in seen:
                    seen.add(id(tok))
                    bodies.append((tok, lang == "plpgsql"))
        elif head == "create":
            idx = 1
            while idx < len(sub) and _norm(sub[idx]) in ("or", "replace"):
                idx += 1
            if idx < len(sub) and _norm(sub[idx]) in ("function", "procedure"):
                lang, _, found = _scan_create_fn_header(sub, idx)
                for tok in found:
                    if id(tok) not in seen:
                        seen.add(id(tok))
                        bodies.append((tok, lang == "plpgsql"))
    return bodies


def _check_invariant_1(tokens: list[Token], allow_comment_policy: bool, violations: list[str]) -> None:
    for tok in tokens:
        if tok.kind == "COMMENT":
            if not allow_comment_policy and (m := _PERSON_LOC_RE.search(normalize_text(tok.value))):
                violations.append(f"L{tok.line} [Inv1]: forbidden person-location term {m.group(0)!r} in comment")
        elif tok.kind == "IDENT":
            norm_id = normalize_text(tok.value, strip_all_cc=True)
            nodig_id = _TRAILING_DIGITS_RE.sub("", norm_id)
            if _PERSON_LOC_RE.search(norm_id) or _PERSON_LOC_RE.search(nodig_id):
                violations.append(f"L{tok.line} [Inv1]: forbidden person-location identifier {tok.value!r}")
        elif tok.kind == "STRING":
            for variant in (tok.value, _decode_bytea_escapes(tok.value)):
                if variant and (m := _PERSON_LOC_RE.search(normalize_text(variant))):
                    violations.append(f"L{tok.line} [Inv1]: forbidden person-location term {m.group(0)!r} in string")
                    break


def _check_invariant_2(code_tokens: list[Token], legacy_idents: frozenset[str], violations: list[str]) -> None:
    for tok in code_tokens:
        if tok.kind != "IDENT":
            continue
        name = normalize_text(tok.value, strip_all_cc=True)
        if name in legacy_idents:
            continue
        if name in FORBIDDEN_BASE_TYPES:
            violations.append(f"L{tok.line} [Inv2]: forbidden spatial/network type {name!r}")
        elif name in FORBIDDEN_SPATIAL_NET_FUNCS or any(name.startswith(p) for p in FORBIDDEN_SPATIAL_NET_PREFIXES):
            violations.append(f"L{tok.line} [Inv2]: forbidden spatial/network function {name!r}")


def _is_priv_stmt(stmt: list[Token]) -> bool:
    stmt = _strip_leading_plpgsql_labels(stmt)
    head = _norm(stmt[0]) if stmt else ""
    return head in ("grant", "revoke") or (
        head == "alter" and len(stmt) >= 3 and _norm(stmt[1]) == "default" and _norm(stmt[2]) == "privileges"
    )


def _is_allowed_execute(stmt: list[Token], i: int, is_top_level: bool) -> bool:
    stripped = _strip_leading_plpgsql_labels(stmt)
    head = _norm(stripped[0]) if stripped else ""
    if is_top_level and head == "create":
        idx = 1
        while idx < len(stripped) and _norm(stripped[idx]) in ("or", "replace", "constraint"):
            idx += 1
        if idx < len(stripped) and _norm(stripped[idx]) == "trigger":
            return i + 1 < len(stmt) and _norm(stmt[i + 1]) in ("function", "procedure")
    return _is_priv_stmt(stripped) and (
        (i + 1 < len(stmt) and _norm(stmt[i + 1]) in ("on", ","))
        or (i > 0 and _norm(stmt[i - 1]) in ("grant", "revoke", ","))
    )


def _check_language_clause(sub: list[Token], idx: int, violations: list[str]) -> None:
    nxt = sub[idx + 1] if idx + 1 < len(sub) else None
    if nxt is None or nxt.kind != "IDENT" or nxt.quoted or _norm(nxt) not in _ALLOWED_LANGS:
        bad_lang = nxt.raw if nxt is not None else "<eof>"
        violations.append(f"L{sub[idx].line} [Inv3]: forbidden procedural language {bad_lang!r}")


def _check_invariant_3_stmt(
    stmt: list[Token], body_ids: set[int], is_top_level: bool, allow_pinned_exec: bool, violations: list[str]
) -> None:
    for sub in _substatements(stmt):
        if not sub:
            continue
        sh = _norm(sub[0])
        if sh in ("copy", "prepare", "load", "import", "discard"):
            violations.append(f"L{sub[0].line} [Inv3]: forbidden statement {sh.upper()}")
        elif sh == "do":
            depth = 0
            for idx in range(1, len(sub)):
                tk = sub[idx]
                if tk.kind == "PUNCT" and tk.value in "()":
                    depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                elif depth == 0 and tk.kind == "IDENT" and not tk.quoted and _norm(tk) == "language":
                    _check_language_clause(sub, idx, violations)
        elif sh == "create":
            j = 1
            while j < len(sub) and _norm(sub[j]) in ("or", "replace"):
                j += 1
            if j < len(sub) and _norm(sub[j]) in ("function", "procedure"):
                _, lang_indices, _ = _scan_create_fn_header(sub, j)
                for idx in lang_indices:
                    _check_language_clause(sub, idx, violations)
    stripped_stmt = _strip_leading_plpgsql_labels(stmt)
    head = _norm(stripped_stmt[0]) if stripped_stmt else ""
    for i, tok in enumerate(stmt):
        if tok.kind == "IDENT":
            name = _norm(tok)
            prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
            if (
                name in FORBIDDEN_ESCAPE_EXACT
                or any(name.startswith(p) for p in FORBIDDEN_ESCAPE_PREFIXES)
                or "_to_xml" in name
                or _REG_IO_RE.fullmatch(name)
            ):
                violations.append(f"L{tok.line} [Inv3]: forbidden escape-hatch symbol {name!r}")
            elif name == "explain" and not tok.quoted and not prev_dot:
                violations.append(f"L{tok.line} [Inv3]: forbidden statement EXPLAIN")
            elif name == "set_config":
                ok = (
                    bool(PINNED_SAFE_SET_CONFIG_SETTINGS) and i + 2 < len(stmt)
                    and stmt[i + 1].value == "(" and stmt[i + 2].kind == "STRING"
                    and normalize_text(stmt[i + 2].value) in PINNED_SAFE_SET_CONFIG_SETTINGS
                )
                if not ok:
                    violations.append(f"L{tok.line} [Inv3]: forbidden set_config outside pinned app.* allowlist")
            elif name in _FORBIDDEN_GUCS:
                violations.append(f"L{tok.line} [Inv3]: forbidden GUC {name!r} reference")
            elif name == "execute" and not prev_dot and not allow_pinned_exec and not _is_allowed_execute(stmt, i, is_top_level):
                violations.append(f"L{tok.line} [Inv3]: forbidden dynamic EXECUTE")
        elif tok.kind == "STRING" and id(tok) not in body_ids:
            norm_s = normalize_text(tok.value)
            for guc in _FORBIDDEN_GUCS:
                if guc in norm_s:
                    in_cs = i >= 2 and stmt[i - 1].value == "(" and _norm(stmt[i - 2]) == "current_setting"
                    ok_comment = guc == "session_replication_role" and head == "comment" and allow_pinned_exec
                    if not in_cs and not ok_comment:
                        violations.append(f"L{tok.line} [Inv3]: forbidden {guc} string literal")


def _is_fk_ref_target(tokens: list[Token], k: int) -> bool:
    """True iff tokens[k] is the referenced table of a REFERENCES [schema.]tbl clause."""
    if k >= 1 and not tokens[k - 1].quoted and _norm(tokens[k - 1]) == "references":
        return True
    return (
        k >= 3
        and tokens[k - 1].kind == "PUNCT"
        and tokens[k - 1].value == "."
        and not tokens[k - 3].quoted
        and _norm(tokens[k - 3]) == "references"
    )


def _is_pg_catalog_ddl_dml_target(stmt: list[Token], i: int) -> bool:
    """True iff pg_catalog.<ref> at stmt[i] sits in a DDL/DML target clause."""
    frame_start, bal = 0, 0
    for k in range(i - 1, -1, -1):
        tk = stmt[k]
        if tk.kind == "PUNCT" and tk.value == ")":
            bal += 1
        elif tk.kind == "PUNCT" and tk.value == "(":
            if bal == 0:
                frame_start = k + 1
                break
            bal -= 1
    frame_toks: list[Token] = []
    depth = 0
    for tk in stmt[frame_start:i]:
        if tk.kind == "PUNCT" and tk.value == "(":
            depth += 1
        elif tk.kind == "PUNCT" and tk.value == ")":
            depth = max(0, depth - 1)
        elif depth == 0:
            frame_toks.append(tk)
    sub_start = 0
    for k, tk in enumerate(frame_toks):
        if (
            tk.kind == "IDENT"
            and not tk.quoted
            and _norm(tk) in _PLPGSQL_SPLIT_KWS
            and not _is_label_ident(frame_toks, k)
        ):
            sub_start = k + 1
    sub_toks = _strip_leading_plpgsql_labels(frame_toks[sub_start:])
    if not sub_toks:
        return False
    sub_head = _norm(sub_toks[0]) if not sub_toks[0].quoted else ""
    if sub_head not in _DDL_DML_HEADS and sub_head != "with":
        return False
    for k in range(len(sub_toks) - 1, -1, -1):
        tk = sub_toks[k]
        if tk.kind == "OP":
            return False
        if tk.kind == "PUNCT" and tk.value in (",", "."):
            continue
        if tk.kind != "IDENT":
            return False
        if tk.quoted:
            continue
        if (
            (k >= 1 and sub_toks[k - 1].kind == "PUNCT" and sub_toks[k - 1].value == ".")
            or (k + 1 < len(sub_toks) and sub_toks[k + 1].kind == "PUNCT" and sub_toks[k + 1].value == ",")
        ):
            continue
        w = _norm(tk)
        if w in ("create", "alter", "drop", "truncate", "update", "lock", "vacuum", "analyze", "reindex", "cluster"):
            return True
        if w == "into" and k >= 1 and not sub_toks[k - 1].quoted and _norm(sub_toks[k - 1]) in ("insert", "merge"):
            return True
        if w == "from" and k >= 1 and not sub_toks[k - 1].quoted and _norm(sub_toks[k - 1]) == "delete":
            return True
        if w == "on":
            if sub_head in ("grant", "revoke", "comment", "security"):
                return True
            if sub_head in ("create", "drop", "alter") and not any(
                not t.quoted and _norm(t) in ("join", "select") for t in sub_toks[:k]
            ):
                return True
            return False
        if (
            w == "type"
            and sub_head == "alter"
            and len(sub_toks) >= 2
            and not sub_toks[1].quoted
            and _norm(sub_toks[1]) == "table"
        ):
            return False
        if w in _PGCAT_CLAUSE_STOPS:
            if sub_head in ("comment", "security") and w in ("column", "constraint"):
                continue
            return False
    return False


_ALTER_OBJ_PREVS = frozenset(
    {"enable", "disable", "drop", "rename", "validate", "always", "replica", "user", "all"}
)
_TABLE_CONSTRAINT_HEADS = frozenset({"constraint", "primary", "unique", "check", "foreign", "exclude", "like"})


def _parse_dotted_target(stmt: list[Token], pos: int) -> tuple[str, str, int]:
    """Consume a 1-, 2-, or 3-part dotted identifier and return (schema, name, next_pos)."""
    parts: list[str] = []
    if pos < len(stmt) and stmt[pos].kind == "IDENT":
        parts.append(_norm(stmt[pos]))
        pos += 1
        while (
            pos + 1 < len(stmt)
            and stmt[pos].kind == "PUNCT"
            and stmt[pos].value == "."
            and stmt[pos + 1].kind == "IDENT"
        ):
            parts.append(_norm(stmt[pos + 1]))
            pos += 2
    return (parts[-2] if len(parts) >= 2 else ""), (parts[-1] if parts else ""), pos


def _record_table_col(
    table_coloc: dict[str, set[str]], tbl: str, col_name: str, line: int, violations: list[str]
) -> None:
    if not tbl or col_name in _TABLE_CONSTRAINT_HEADS:
        return
    nd = _TRAILING_DIGITS_RE.sub("", col_name)
    is_person = bool(_PERSON_COL_RE.fullmatch(col_name) or _PERSON_COL_RE.fullmatch(nd))
    is_place = bool(_PLACE_COL_RE.fullmatch(col_name) or _PLACE_COL_RE.fullmatch(nd))
    if not (is_person or is_place):
        return
    tags = table_coloc.setdefault(tbl, set())
    if is_person:
        tags.add("person")
    if is_place:
        tags.add("place")
    if "person" in tags and "place" in tags:
        violations.append(
            f"L{line} [Inv1]: forbidden person-place co-location on table {tbl!r} via column {col_name!r}"
        )


def _check_invariant_4_stmt(
    stmt: list[Token],
    in_plpgsql_body: bool,
    allow_pinned_ddl: bool,
    allow_pinned_jsonb: bool,
    table_coloc: dict[str, set[str]],
    violations: list[str],
) -> None:
    if not stmt:
        return
    # 4a. Closed-positive DDL allowlist across every CREATE / ALTER / DROP token
    in_alter_table = False
    is_priv = any(_is_priv_stmt(sub) for sub in _substatements(stmt))
    for i, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."):
            continue
        kw = _norm(tok)
        if kw in _PLPGSQL_SPLIT_KWS and not _is_label_ident(stmt, i):
            in_alter_table = False
            continue
        if kw == "create":
            if is_priv and (
                (i + 1 < len(stmt) and _norm(stmt[i + 1]) in ("on", ","))
                or (i > 0 and _norm(stmt[i - 1]) in ("grant", "revoke", ","))
            ):
                continue
            j = i + 1
            while j < len(stmt) and _norm(stmt[j]) in _CREATE_MODS:
                j += 1
            target = _norm(stmt[j]) if j < len(stmt) else ""
            if target in _ALLOWED_CREATE:
                pass
            elif target in _PINNABLE_CREATE:
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv4]: unpinned CREATE {target.upper()}")
            else:
                violations.append(f"L{tok.line} [Inv4]: forbidden CREATE {target.upper() or '<EOF>'}")
        elif kw == "alter":
            target = _norm(stmt[i + 1]) if i + 1 < len(stmt) else ""
            if in_alter_table and i + 1 < len(stmt):
                if not stmt[i + 1].quoted and target in ("column", "constraint"):
                    continue
                if (
                    stmt[i + 1].kind == "IDENT"
                    and i + 2 < len(stmt)
                    and stmt[i + 2].kind == "IDENT"
                    and not stmt[i + 2].quoted
                    and _norm(stmt[i + 2]) in _ALTER_TBL_COL_ACTIONS
                ):
                    continue
            if target == "table" and i + 1 < len(stmt) and not stmt[i + 1].quoted:
                in_alter_table = True
            if target == "default" and i + 2 < len(stmt) and not stmt[i + 2].quoted and _norm(stmt[i + 2]) == "privileges":
                continue
            if target in _ALLOWED_ALTER:
                pass
            elif target in _PINNABLE_ALTER:
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv4]: unpinned ALTER {target.upper()}")
            else:
                violations.append(f"L{tok.line} [Inv4]: forbidden ALTER {target.upper() or '<EOF>'}")
        elif kw == "drop":
            if in_alter_table:
                j = i + 1
                if (
                    j + 1 < len(stmt)
                    and not stmt[j].quoted and _norm(stmt[j]) == "if"
                    and not stmt[j + 1].quoted and _norm(stmt[j + 1]) == "exists"
                ):
                    j += 2
                sub_t = _norm(stmt[j]) if (j < len(stmt) and not stmt[j].quoted) else ""
                if sub_t in _ALTER_TBL_DROP_SUBS:
                    continue
                if j < len(stmt) and stmt[j].kind == "IDENT":
                    after = j + 1
                    if after == len(stmt) or (stmt[after].kind == "PUNCT" and stmt[after].value == ","):
                        continue
                    if (
                        stmt[after].kind == "IDENT"
                        and not stmt[after].quoted
                        and _norm(stmt[after]) in ("restrict", "cascade")
                        and (
                            after + 1 == len(stmt)
                            or (stmt[after + 1].kind == "PUNCT" and stmt[after + 1].value == ",")
                        )
                    ):
                        continue
                violations.append(f"L{tok.line} [Inv4]: forbidden ALTER TABLE DROP {sub_t.upper() or '<EOF>'}")
                continue
            j = i + 1
            is_mat = j < len(stmt) and _norm(stmt[j]) == "materialized"
            if is_mat:
                j += 1
            while j < len(stmt) and _norm(stmt[j]) in ("concurrently", "if", "exists"):
                j += 1
            target = _norm(stmt[j]) if j < len(stmt) else ""
            if target == "view":
                if not allow_pinned_ddl:
                    violations.append(f"L{tok.line} [Inv4]: unpinned DROP VIEW")
            elif not is_mat and target in _ALLOWED_DROP:
                pass
            else:
                violations.append(f"L{tok.line} [Inv4]: forbidden DROP {target.upper() or '<EOF>'}")
        elif kw == "reset" and i + 1 < len(stmt) and (
            _norm(stmt[i + 1]) == "search_path"
            or (not stmt[i + 1].quoted and _norm(stmt[i + 1]) == "all")
        ):
            violations.append(f"L{tok.line} [Inv4]: forbidden RESET {_norm(stmt[i + 1]).upper()}")

    # 4a'. Unpinned %TYPE / %ROWTYPE type indirection forbidden everywhere
    for i in range(1, len(stmt)):
        if (
            stmt[i].kind == "IDENT"
            and not stmt[i].quoted
            and _norm(stmt[i]) in ("type", "rowtype")
            and stmt[i - 1].kind == "OP"
            and stmt[i - 1].value == "%"
        ):
            violations.append(f"L{stmt[i].line} [Inv4]: forbidden %{_norm(stmt[i]).upper()} type indirection")

    # 4b. CREATE/ALTER TABLE evasions, co-location, view targets, JSON/JSONB/XML/record & J-row pinning
    for idx, tok in enumerate(stmt):
        if tok.kind != "IDENT" or tok.quoted or (idx > 0 and stmt[idx - 1].kind == "PUNCT" and stmt[idx - 1].value == "."):
            continue
        kw = _norm(tok)
        if kw == "create":
            j = idx + 1
            while j < len(stmt) and _norm(stmt[j]) in _CREATE_MODS:
                j += 1
            target = _norm(stmt[j]) if j < len(stmt) else ""
            if target == "table":
                tpos = j + 1
                while tpos < len(stmt) and _norm(stmt[tpos]) in ("if", "not", "exists"):
                    tpos += 1
                _, tgt_tbl, tpos = _parse_dotted_target(stmt, tpos)
                depth, expect_col = 0, False
                for k in range(tpos, len(stmt)):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                        if depth == 1:
                            expect_col = True
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        depth = max(0, depth - 1)
                        expect_col = False
                    elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                        expect_col = True
                    elif tk.kind == "IDENT":
                        w, prev = _norm(tk), stmt[k - 1]
                        if expect_col and depth == 1:
                            _record_table_col(table_coloc, tgt_tbl, w, tk.line, violations)
                            expect_col = False
                        if not (prev.kind == "PUNCT" and prev.value == ".") and depth == 0 and w in ("as", "inherits", "of"):
                            violations.append(f"L{tk.line} [Inv4]: forbidden CREATE TABLE ... {w.upper()}")
                        elif depth == 1 and w == "like" and prev.kind == "PUNCT" and prev.value in ("(", ","):
                            violations.append(f"L{tk.line} [Inv4]: forbidden CREATE TABLE (LIKE ...)")
                        elif not allow_pinned_jsonb:
                            if w in _JSON_TYPES and not (prev.kind == "OP" and prev.value == "::"):
                                violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} column in CREATE TABLE")
                            elif depth == 1 and w in _J_ROW_TYPES and not _is_fk_ref_target(stmt, k):
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in CREATE TABLE")
            elif target in ("function", "procedure"):
                depth, saw_params, in_ret, in_out, just_skipped = 0, False, False, False, False
                k = j + 1
                while k < len(stmt):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value == "(":
                        depth += 1
                        just_skipped = False
                    elif tk.kind == "PUNCT" and tk.value == ")":
                        if depth == 1:
                            saw_params = True
                            in_out = False
                        depth = max(0, depth - 1)
                        just_skipped = False
                    elif tk.kind == "PUNCT" and tk.value == "," and depth == 1:
                        in_out = False
                        just_skipped = False
                    elif tk.kind == "IDENT":
                        w = _norm(tk)
                        prev_dot = stmt[k - 1].kind == "PUNCT" and stmt[k - 1].value == "."
                        if depth == 0 and saw_params and not tk.quoted and not prev_dot:
                            if w == "set":
                                k = _skip_fn_set_clause(stmt, k)
                                just_skipped = True
                                continue
                            if w == "reset":
                                k = _skip_fn_reset_clause(stmt, k)
                                just_skipped = True
                                continue
                            if w == "as" or _is_fn_body_start(stmt, k, saw_params, just_skipped):
                                break
                        just_skipped = False
                        if depth == 0 and not tk.quoted and not prev_dot and w == "returns":
                            in_ret = True
                        elif depth == 1 and not tk.quoted and not prev_dot and w in ("out", "inout"):
                            in_out = True
                        elif w in ("record", "_record") and (in_ret or in_out):
                            violations.append(f"L{tk.line} [Inv4]: forbidden {w!r} return/OUT type in CREATE {target.upper()}")
                        elif not allow_pinned_jsonb:
                            if w in _JSON_TYPES and (in_ret or in_out):
                                violations.append(f"L{tk.line} [Inv4]: unpinned {w!r} return/OUT type in CREATE {target.upper()}")
                            elif w in _J_ROW_TYPES and (in_ret or depth >= 1):
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in CREATE {target.upper()}")
                    else:
                        just_skipped = False
                    k += 1
        elif kw == "alter":
            j = idx + 1
            while j < len(stmt) and _norm(stmt[j]) in _CREATE_MODS:
                j += 1
            if j < len(stmt) and _norm(stmt[j]) == "table":
                tpos = j + 1
                while tpos < len(stmt) and _norm(stmt[tpos]) in ("if", "exists", "only"):
                    tpos += 1
                tgt_schema, tgt_tbl, tpos = _parse_dotted_target(stmt, tpos)
                if not allow_pinned_ddl and (
                    (tgt_schema, tgt_tbl) in _KNOWN_VIEWS or (not tgt_schema and tgt_tbl in _KNOWN_VIEW_NAMES)
                ):
                    violations.append(f"L{tok.line} [Inv4]: unpinned ALTER TABLE targeting view {tgt_tbl!r}")
                depth = 0
                for k in range(tpos, len(stmt)):
                    tk = stmt[k]
                    if tk.kind == "PUNCT" and tk.value in "()":
                        depth = depth + 1 if tk.value == "(" else max(0, depth - 1)
                    elif tk.kind == "IDENT":
                        w = _norm(tk)
                        if not allow_pinned_ddl:
                            if w in ("security_invoker", "security_barrier"):
                                violations.append(f"L{tk.line} [Inv4]: unpinned ALTER TABLE view option {w!r}")
                            elif not tk.quoted:
                                if depth == 0 and w == "rename" and k + 1 < len(stmt) and not stmt[k + 1].quoted and _norm(stmt[k + 1]) == "to":
                                    violations.append(f"L{tk.line} [Inv4]: unpinned ALTER TABLE RENAME TO")
                                elif depth == 0 and w == "set" and k + 1 < len(stmt) and not stmt[k + 1].quoted and _norm(stmt[k + 1]) == "schema":
                                    violations.append(f"L{tk.line} [Inv4]: unpinned ALTER TABLE SET SCHEMA")
                                elif depth == 0 and w == "owner" and k + 1 < len(stmt) and not stmt[k + 1].quoted and _norm(stmt[k + 1]) == "to":
                                    violations.append(f"L{tk.line} [Inv4]: unpinned ALTER TABLE OWNER TO")
                                elif depth == 0 and w == "inherit":
                                    violations.append(f"L{tk.line} [Inv4]: forbidden ALTER TABLE INHERIT")
                        if depth == 0 and not tk.quoted and w == "add":
                            cpos = k + 1
                            if cpos < len(stmt) and not stmt[cpos].quoted and _norm(stmt[cpos]) == "column":
                                cpos += 1
                            while cpos < len(stmt) and not stmt[cpos].quoted and _norm(stmt[cpos]) in ("if", "not", "exists"):
                                cpos += 1
                            if cpos < len(stmt) and stmt[cpos].kind == "IDENT":
                                _record_table_col(table_coloc, tgt_tbl, _norm(stmt[cpos]), stmt[cpos].line, violations)
                        elif depth == 0 and not tk.quoted and w == "rename":
                            cpos = k + 1
                            if cpos < len(stmt) and not stmt[cpos].quoted and _norm(stmt[cpos]) == "column":
                                cpos += 1
                            if (
                                cpos + 2 < len(stmt)
                                and stmt[cpos].kind == "IDENT"
                                and not (not stmt[cpos].quoted and _norm(stmt[cpos]) in ("to", "constraint"))
                                and not stmt[cpos + 1].quoted
                                and _norm(stmt[cpos + 1]) == "to"
                                and stmt[cpos + 2].kind == "IDENT"
                            ):
                                _record_table_col(table_coloc, tgt_tbl, _norm(stmt[cpos + 2]), stmt[cpos + 2].line, violations)
                        if not allow_pinned_jsonb:
                            is_alter_obj_name = (
                                not stmt[k - 1].quoted
                                and _norm(stmt[k - 1]) in ("trigger", "constraint")
                                and k >= 2
                                and not stmt[k - 2].quoted
                                and _norm(stmt[k - 2]) in _ALTER_OBJ_PREVS
                            )
                            if w in _JSON_TYPES and stmt[k - 1].value != "::":
                                violations.append(f"L{tk.line} [Inv4]: unpinned {tk.value!r} column in ALTER TABLE")
                            elif depth == 0 and w in _J_ROW_TYPES and not _is_fk_ref_target(stmt, k) and not is_alter_obj_name:
                                violations.append(f"L{tk.line} [Inv4]: unpinned J-row type {w!r} in ALTER TABLE")

    # 4c. SELECT ... INTO outside PL/pgSQL creates a persistent table outside CREATE TABLE
    if not in_plpgsql_body:
        select_stack = [False]
        for k, tk in enumerate(stmt):
            if tk.kind == "PUNCT" and tk.value == "(":
                select_stack.append(False)
            elif tk.kind == "PUNCT" and tk.value == ")":
                if len(select_stack) > 1:
                    select_stack.pop()
            elif tk.kind == "IDENT" and not tk.quoted:
                w = _norm(tk)
                if w == "select" and not (k > 0 and stmt[k - 1].value == "."):
                    select_stack[-1] = True
                elif select_stack[-1] and w == "into":
                    violations.append(f"L{tk.line} [Inv4]: forbidden SELECT ... INTO outside PL/pgSQL")

    # 4d. System schemas (pg_catalog / pg_toast* / pg_temp* / information_schema)
    in_sp, sp_saw_catalog, sp_expect_first = False, False, False
    for i, tok in enumerate(stmt):
        if tok.kind == "STRING":
            if in_sp:
                violations.append(f"L{tok.line} [Inv4]: quoted string literal forbidden in SET search_path")
            continue
        if tok.kind != "IDENT":
            if tok.kind == "PUNCT" and tok.value in (";", ")"):
                in_sp, sp_saw_catalog, sp_expect_first = False, False, False
            continue
        name = _norm(tok)
        prev_dot = i > 0 and stmt[i - 1].kind == "PUNCT" and stmt[i - 1].value == "."
        if in_sp and not prev_dot and not tok.quoted and name in _SP_END_KWS:
            prev_t = stmt[i - 1] if i > 0 else None
            after_sp_sep = prev_t is not None and (
                prev_t.value in ("=", ",")
                or (prev_t.kind == "IDENT" and not prev_t.quoted and _norm(prev_t) == "to")
            )
            if not after_sp_sep:
                in_sp, sp_saw_catalog, sp_expect_first = False, False, False
        if (
            name == "schema"
            and not tok.quoted
            and not prev_dot
            and i > 0
            and not stmt[i - 1].quoted
            and _norm(stmt[i - 1]) in ("set", "local", "session")
            and i + 1 < len(stmt)
            and (
                stmt[i + 1].kind == "STRING"
                or (stmt[i + 1].kind == "OP" and stmt[i + 1].value == "=")
                or (stmt[i + 1].kind == "IDENT" and not stmt[i + 1].quoted and _norm(stmt[i + 1]) == "to")
            )
        ):
            violations.append(f"L{tok.line} [Inv4]: forbidden SET SCHEMA (alias for SET search_path)")
            continue
        if name == "search_path" and not prev_dot and i > 0 and not stmt[i - 1].quoted and _norm(stmt[i - 1]) in ("set", "local", "session"):
            in_sp, sp_saw_catalog, sp_expect_first = True, False, True
            continue
        if in_sp and sp_expect_first:
            if name == "to" and not tok.quoted and not prev_dot and i > 0 and _norm(stmt[i - 1]) == "search_path":
                continue
            sp_expect_first = False
            if (
                name == "pg_catalog"
                and not tok.quoted
                and not prev_dot
                and not (i + 1 < len(stmt) and stmt[i + 1].value == ".")
            ):
                sp_saw_catalog = True
                continue
            violations.append(f"L{tok.line} [Inv4]: SET search_path must put pg_catalog first")
        if name == "information_schema" or name.startswith("pg_toast"):
            violations.append(f"L{tok.line} [Inv4]: forbidden system schema identifier {name!r}")
        elif name.startswith("pg_temp_"):
            violations.append(f"L{tok.line} [Inv4]: forbidden numbered temp schema {name!r}")
        elif name == "pg_temp":
            if i + 1 < len(stmt) and stmt[i + 1].value == ".":
                violations.append(f"L{tok.line} [Inv4]: forbidden pg_temp object reference")
            elif not (in_sp and sp_saw_catalog):
                violations.append(f"L{tok.line} [Inv4]: pg_temp allowed only after pg_catalog in SET search_path")
        elif name == "pg_catalog":
            if prev_dot:
                violations.append(f"L{tok.line} [Inv4]: forbidden 3-part .pg_catalog reference")
            elif i + 1 < len(stmt) and stmt[i + 1].value == ".":
                if _is_pg_catalog_ddl_dml_target(stmt, i):
                    violations.append(f"L{tok.line} [Inv4]: forbidden DDL/DML target in pg_catalog")
                elif i + 2 >= len(stmt):
                    violations.append(f"L{tok.line} [Inv4]: dangling pg_catalog reference")
                else:
                    rt = stmt[i + 2]
                    if rt.kind == "OP":
                        ok_op = (
                            rt.value in ALLOWED_PG_CATALOG_REFS
                            and i >= 2 and _norm(stmt[i - 2]) == "operator" and stmt[i - 1].value == "("
                            and i + 3 < len(stmt) and stmt[i + 3].kind == "PUNCT" and stmt[i + 3].value == ")"
                        )
                        if not ok_op:
                            violations.append(f"L{tok.line} [Inv4]: unallowlisted pg_catalog operator {rt.value!r}")
                    else:
                        ref = _norm(rt) if rt.kind == "IDENT" else rt.value
                        if ref not in ALLOWED_PG_CATALOG_REFS:
                            violations.append(f"L{tok.line} [Inv4]: unallowlisted pg_catalog.{ref} reference")
            elif in_sp and sp_saw_catalog:
                pass
            else:
                violations.append(f"L{tok.line} [Inv4]: pg_catalog allowed only first in SET search_path or allowlisted ref")


def _walk_scope(
    tokens: list[Token],
    *,
    is_top_level: bool,
    in_plpgsql_body: bool,
    depth: int,
    flags: str,
    table_coloc: dict[str, set[str]],
    violations: list[str],
) -> None:
    if depth > 4:
        violations.append("L1 [Lex]: excessive nested SQL body depth (fail-closed)")
        return
    legacy = frozenset(({"family"} if "F" in flags else set()) | ({"box"} if "B" in flags else set()))
    _check_invariant_1(tokens, ("C" in flags) and is_top_level, violations)
    code_tokens = [t for t in tokens if t.kind != "COMMENT"]
    _check_invariant_2(code_tokens, legacy, violations)
    atomic_depth = 0
    for stmt in _split_statements(code_tokens):
        for idx in range(len(stmt) - 1):
            if (
                stmt[idx].kind == "IDENT" and not stmt[idx].quoted and _norm(stmt[idx]) == "begin"
                and stmt[idx + 1].kind == "IDENT" and not stmt[idx + 1].quoted and _norm(stmt[idx + 1]) == "atomic"
            ):
                atomic_depth += 1
        bodies = _extract_body_strings(stmt)
        _check_invariant_3_stmt(stmt, {id(b) for b, _ in bodies}, is_top_level, "E" in flags, violations)
        _check_invariant_4_stmt(stmt, in_plpgsql_body and atomic_depth == 0, "D" in flags, "J" in flags, table_coloc, violations)
        if (
            atomic_depth > 0
            and len(stmt) == 1
            and stmt[0].kind == "IDENT"
            and not stmt[0].quoted
            and _norm(stmt[0]) == "end"
        ):
            atomic_depth -= 1
        for body_tok, is_plpgsql in bodies:
            if body_tok.is_escape:
                violations.append(f"L{body_tok.line} [Inv3]: forbidden escape-string literal as routine/DO body")
            try:
                inner = tokenize_pg18(body_tok.value)
            except MigrationLexError as exc:
                violations.append(f"L{body_tok.line} [Lex]: nested body lex error: {exc}")
                continue
            _walk_scope(
                inner,
                is_top_level=False,
                in_plpgsql_body=is_plpgsql,
                depth=depth + 1,
                flags=flags,
                table_coloc=table_coloc,
                violations=violations,
            )


def check_migration_sql(filename: str, sql: str) -> list[str]:
    """Run all four fail-closed invariants over a single SQL migration."""
    digest = hashlib.sha256(sql.encode("utf-8")).hexdigest()
    pin = PINNED_MIGRATIONS.get(filename)
    flags = pin[1] if (pin is not None and pin[0] == digest) else ""
    try:
        tokens = tokenize_pg18(sql)
    except MigrationLexError as exc:
        return [f"L1 [Lex]: {exc}"]
    violations: list[str] = []
    table_coloc = {tbl: {"person"} for tbl in _PERSON_TABLES}
    _walk_scope(
        tokens,
        is_top_level=True,
        in_plpgsql_body=False,
        depth=0,
        flags=flags,
        table_coloc=table_coloc,
        violations=violations,
    )
    return violations


# ---------------------------------------------------------------------------
# 5. Unit & Adversarial Tests (Landed Migrations + All Side-Kick R3 Witnesses)
# ---------------------------------------------------------------------------

class NoPersonLocationSchemaGuardTests(unittest.TestCase):
    def _assert_rejected(self, sql: str, needle: str = "", filename: str = "9999_attack.sql") -> None:
        vs = check_migration_sql(filename, sql)
        self.assertTrue(vs, f"Expected rejection for SQL:\n{sql}")
        if needle:
            self.assertIn(needle, "\n".join(vs), f"Expected {needle!r} in:\n" + "\n".join(vs))

    def _assert_allowed(self, sql: str, filename: str = "9999_safe.sql") -> None:
        vs = check_migration_sql(filename, sql)
        self.assertEqual(vs, [], f"Unexpected violations for SQL:\n{sql}\nGot: {vs}")

    def test_all_landed_migrations_pass_within_budget(self) -> None:
        sql_files = sorted(MIGRATIONS_DIR.glob("*.sql"))
        self.assertGreaterEqual(len(sql_files), 157)
        t0 = time.monotonic()
        failures = [
            f"{p.name}: {vs[:3]}"
            for p in sql_files
            if (vs := check_migration_sql(p.name, p.read_text(encoding="utf-8")))
        ]
        elapsed = time.monotonic() - t0
        self.assertEqual(failures, [], "Landed migration false positives:\n" + "\n".join(failures))
        self.assertLess(elapsed, 2.0, f"Guard took {elapsed:.3f}s (must be < 2.0s)")

    def test_all_pinned_migrations_exist_and_match_sha256(self) -> None:
        for fn, (expected, _) in PINNED_MIGRATIONS.items():
            path = MIGRATIONS_DIR / fn
            self.assertTrue(path.is_file(), f"Missing pinned migration {fn}")
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), expected, f"SHA-256 drift on {fn}")

    def test_tampered_pinned_migration_fails_closed(self) -> None:
        orig = (MIGRATIONS_DIR / "0015_console_read_path.sql").read_text(encoding="utf-8")
        self._assert_allowed(orig, filename="0015_console_read_path.sql")
        self._assert_rejected(orig + "\n", "[Inv4]", filename="0015_console_read_path.sql")
        # 0157 is pinned by exact sha256; tampering loses its J-pin and fails closed.
        orig157 = (MIGRATIONS_DIR / "0157_two_human_dual_control.sql").read_text(encoding="utf-8")
        self._assert_allowed(orig157, filename="0157_two_human_dual_control.sql")
        self._assert_rejected(orig157 + "\n", "[Inv4]", filename="0157_two_human_dual_control.sql")

    def test_cohort2_monotonic_trigger_shape_passes(self) -> None:
        self._assert_allowed(
            """
            BEGIN;
            CREATE FUNCTION spine.check_monotonic() RETURNS trigger LANGUAGE plpgsql
            SET search_path = pg_catalog, pg_temp AS $$
            BEGIN
                IF pg_catalog.current_setting('session_replication_role', true) = 'replica' THEN
                    RETURN NEW;
                END IF;
                IF (pg_catalog.to_jsonb(OLD) OPERATOR(pg_catalog.-) 'zone'::pg_catalog.text)::pg_catalog.text
                   IS DISTINCT FROM
                   (pg_catalog.to_jsonb(NEW) OPERATOR(pg_catalog.-) 'zone'::pg_catalog.text)::pg_catalog.text THEN
                    RAISE EXCEPTION 'changed';
                END IF;
                RETURN NEW;
            END $$;
            CREATE TRIGGER check_mono BEFORE UPDATE ON spine.cards
                FOR EACH ROW EXECUTE FUNCTION spine.check_monotonic();
            COMMIT;
            """,
            filename="0160_cards_reports_monotonic_triggers.sql",
        )

    def test_attacker_12_findings_fail_closed(self) -> None:
        for sql in (
            # [P0-1] standard_conforming_strings & backslash_quote lexer desync
            "SET standard_conforming_strings = off;",
            "SET LOCAL backslash_quote TO on;",
            "SELECT set_config('standard_conforming_strings', 'off', true);",
            "DO $$ BEGIN RAISE NOTICE 'backslash_quote'; END $$;",
            # [P0-2] Quoted LANGUAGE 'c' / 'internal' / 'plpython3u'
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'c' AS 'lib', 'sym';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'internal' AS 'int4in';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE 'plpython3u' AS $$ return 1 $$;",
            "DO LANGUAGE 'plpython3u' $$ pass $$;",
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE "sql" AS $$ SELECT 1 $$;',
            # [P0-3] EXPLAIN ANALYZE CREATE TABLE ... AS / SELECT ... INTO
            "EXPLAIN ANALYZE CREATE TABLE spine.t AS SELECT to_jsonb(r) FROM spine.reports r;",
            "EXPLAIN SELECT to_jsonb(r) INTO spine.t FROM spine.reports r;",
            "DO $$ BEGIN EXPLAIN SELECT 1; END $$;",
            # [P0-4] Routine named begin / as / return before unpinned jsonb return/OUT
            "CREATE FUNCTION spine.begin(OUT j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            'CREATE FUNCTION "as"() RETURNS jsonb LANGUAGE sql AS $$ SELECT \'{}\'::jsonb $$;',
            "CREATE FUNCTION spine.return() RETURNS TABLE(j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            # [P1-5] Quoted SET search_path & numbered pg_temp_N / pg_toast_temp_N
            "SET search_path = 'pg_temp, pg_catalog';",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql SET search_path = 'pg_temp' AS $$ SELECT 1 $$;",
            "SET search_path = pg_catalog, pg_temp_3;",
            "SELECT * FROM pg_temp_3.t;",
            "SELECT * FROM pg_toast_temp_1.t;",
            # [P1-6] Unpinned xml/_xml, CREATE AGGREGATE, CREATE/ALTER ROLE & GROUP
            "CREATE TABLE spine.t (id uuid, doc xml);",
            "CREATE TABLE spine.t (id uuid, docs _xml);",
            "CREATE AGGREGATE spine.agg (text) (SFUNC = textcat, STYPE = text);",
            "CREATE ROLE rogue_role;",
            "ALTER ROLE spine_app SUPERUSER;",
            "CREATE GROUP rogue_group;",
            "ALTER GROUP spine_app ADD USER postgres;",
            # [P1-7] Comments in _skip_ws_comments, multi-line X'...', bytea \x ws, bare \r
            "SELECT 'a'\n-- user_location hidden in continuation\n'b';",
            'CREATE TABLE spine.t (id uuid, U&"safe" /* gps_fix */ UESCAPE \'!\' text);',
            "SELECT X'67'\n'7073';",
            "SELECT '\\x 67 70 73'::bytea;",
            "-- comment\rCREATE TABLE spine.t (p point);",
            # [P1-8] pg_catalog DDL/DML inside DO, WITH ... DELETE/UPDATE/INSERT, MERGE
            "DO $$ BEGIN DELETE FROM pg_catalog.pg_roles; END $$;",
            "WITH w AS (DELETE FROM pg_catalog.pg_roles RETURNING 1) SELECT * FROM w;",
            "WITH w AS (UPDATE pg_catalog.pg_roles SET rolsuper = true RETURNING 1) SELECT * FROM w;",
            "DO $$ BEGIN INSERT INTO pg_catalog.pg_roles DEFAULT VALUES; END $$;",
            "MERGE INTO pg_catalog.pg_roles r USING (SELECT 1) s ON false WHEN NOT MATCHED THEN DO NOTHING;",
            "DO $$ BEGIN CREATE TABLE pg_catalog.text (id int); END $$;",
            # [P1-9] Unpinned dual_control_requests carve-out removed + J-table row types
            "CREATE TABLE spine.dual_control_requests (request_id uuid, action_payload jsonb NOT NULL);",
            "CREATE TABLE spine.t (id uuid, r spine.reports);",
            "CREATE TABLE spine.t (id uuid, r spine.dual_control_requests);",
            "CREATE TABLE spine.t (id uuid, r _events);",
            "ALTER TABLE spine.cards ADD COLUMN r spine.events;",
            "CREATE FUNCTION spine.f(r spine.reports) RETURNS text LANGUAGE sql AS $$ SELECT '' $$;",
            "CREATE FUNCTION spine.f() RETURNS spine.approvals LANGUAGE sql AS $$ SELECT NULL::spine.approvals $$;",
            # [P2-10] Invisible Unicode fillers (\u2800, \u3164, \u115f, \u1160, \uffa0)
            'CREATE TABLE spine.t (id uuid, "lat\u2800itude" text);',
            'CREATE TABLE spine.t (id uuid, "p\u3164oint" text);',
            'CREATE TABLE spine.t (id uuid, "g\u115fp\u1160s" text);',
            'CREATE TABLE spine.t (id uuid, "i\uffa0net" text);',
            # [P2-11] Multi-char pg_catalog operator prefix confusion
            "SELECT 1 OPERATOR(pg_catalog.-@) 2;",
            "SELECT 1 OPERATOR(pg_catalog.->>) 2;",
            # [P2-12] pg_read_all_stats / pg_monitor
            "GRANT pg_read_all_stats TO spine_app;",
            "GRANT pg_monitor TO spine_app;",
            # Delta findings: pg_catalog.jsonb in DDL, SET search_path _SP_END_KWS, quoted/unquoted FK/ALTER, J-views
            "CREATE TABLE spine.t (id uuid, x pg_catalog.jsonb);",
            "CREATE FUNCTION spine.f() RETURNS pg_catalog.jsonb LANGUAGE sql AS $$ SELECT '{}'::pg_catalog.jsonb $$;",
            'SET search_path = "as", \'pg_temp\';',
            "SET search_path = volatile, 'pg_temp, pg_catalog';",
            'CREATE TABLE spine.t (id uuid, "references" spine.dual_control_requests);',
            "ALTER TABLE spine.cards ADD COLUMN trigger reports;",
            'ALTER TABLE spine.cards ADD COLUMN "constraint" reports;',
            "CREATE TABLE spine.t (id uuid, ev console.card_evidence);",
            "CREATE TABLE spine.t (id uuid, n graph.nodes);",
            "CREATE TABLE spine.t (id uuid, e graph.edges);",
            "CREATE FUNCTION spine.f() RETURNS graph.releases LANGUAGE sql AS $$ SELECT NULL::graph.releases $$;",
        ):
            self._assert_rejected(sql)
        # Foreign keys referencing J-tables & 0161 pg_catalog helpers remain valid (0 FPs)
        self._assert_allowed(
            "CREATE TABLE spine.t (id uuid PRIMARY KEY, ev_id uuid REFERENCES spine.events (event_id));\n"
            "CREATE FUNCTION spine.g() RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS $$\n"
            "DECLARE expected_payload pg_catalog.jsonb := pg_catalog.jsonb_build_object('k', 'v');\n"
            "BEGIN IF 'abc' OPERATOR(pg_catalog.~) '^a' THEN RETURN NEW; END IF; RETURN NEW; END $$;"
        )

    def test_invariant1_person_location_terms_and_campus_preservation(self) -> None:
        for col in (
            "latitude", "longitude", "lat_lng", "gps_fix", "geohash", "geojson", "coords",
            "coordinate", "user_location", "person_location", "member_location",
            "reporter_location", "device_location", "home_address", "street_address",
            "ip_address", "client_ip", "remote_ip", "source_ip", "visitor_ip",
            "mac_address", "bssid", "ssid", "cell_tower", "imei", "imsi",
            "wifi_mac", "bluetooth_mac", "beacon_id", "location_history",
            "location_trace", "tracking_id",
        ):
            self._assert_rejected(f"CREATE TABLE spine.t (id uuid, {col} text);", "[Inv1]")
        self._assert_rejected("COMMENT ON TABLE spine.cards IS 'Stores reporter_location';", "[Inv1]")
        self._assert_rejected("-- store user_location here\nCREATE TABLE spine.t (id uuid);", "[Inv1]")
        self._assert_rejected("/* outer /* inner gps_fix */ end */\nCREATE TABLE spine.t (id uuid);", "[Inv1]")
        self._assert_allowed(
            "-- Campus building, zone, room, floor, wing, hall, and place metadata.\n"
            "CREATE TABLE spine.campus_places (place_id uuid PRIMARY KEY, campus_code text, "
            "building_name text, zone_ref text, room_number text, search_path_note text, "
            "single_line_summary text, timeline_label text, coordinator_relay_note text, outbox_ref text);"
        )

    def test_homoglyphs_nfkd_escapes_and_bytea_obfuscation(self) -> None:
        for sql in (
            'CREATE TABLE spine.t (id uuid, "l\u043engitude" text);',
            'CREATE TABLE spine.t (id uuid, p "p\u043eint");',
            'CREATE TABLE spine.t (id uuid, "\u03f2oords" text);',
            'CREATE TABLE spine.t (id uuid, x "\u03f9idr");',
            'CREATE TABLE spine.t (id uuid, "lo\u03f2ation_trace" text);',
            'CREATE TABLE spine.t (id uuid, "\u0570ome_address" text);',
            'CREATE TABLE spine.t (id uuid, x "i\u0578et");',
            'CREATE TABLE spine.t (id uuid, "\u057dser_location" text);',
            'CREATE TABLE spine.t (id uuid, "\u0581ps" text);',
            'CREATE TABLE spine.t (id uuid, x "p\u0585int");',
            'CREATE TABLE spine.t (id uuid, "\uff4c\uff41\uff54\uff49\uff54\uff55\uff44\uff45" text);',
            'CREATE TABLE spine.t (id uuid, "\U0001d429\U0001d428\U0001d422\U0001d427\U0001d42d" text);',
            'CREATE TABLE spine.t (id uuid, "lat\u200bitude" text);',
            'CREATE TABLE spine.t (id uuid, x "po\u0301int");',
            'CREATE TABLE spine.t (id uuid, U&"\\0067ps" text);',
            'CREATE TABLE spine.t (id uuid, U&"!0070oint" UESCAPE \'!\' text);',
            'CREATE TABLE spine.t (id uuid, U&"\\+000067eohash" text);',
            "SELECT E'\\xcf'\n-- comment\n'\\xb2oords';",
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql AS E'SELECT \\160'\n'oint(0,0)::text';",
            "SELECT '\\147\\160\\163'::bytea;",
            "SELECT E'\\7' || E'\\\\154\\\\141\\\\164\\\\151\\\\164\\\\165\\\\144\\\\145'::bytea;",
            "SELECT E'\\\\x677073'::bytea;",
            "SELECT X'677073';",
            "/* outer /* inner */ unterminated",
            "SELECT 'unterminated",
        ):
            self._assert_rejected(sql)

    def test_invariant2_spatial_network_types_arrays_and_functions(self) -> None:
        for typ in (
            "point", "line", "lseg", "box", "path", "polygon", "circle", "inet", "cidr",
            "macaddr", "macaddr8", "geometry", "geography", "raster", "topogeometry",
            "cube", "earth", "_point", "_box", "_inet",
        ):
            self._assert_rejected(f"CREATE TABLE spine.t (x {typ});", "[Inv2]")
        for fn in (
            "width(x)", "height(x)", "area(x)", "center(x)", "diameter(x)", "radius(x)",
            "npoints(x)", "inet_client_addr()", "inet_client_port()", "inet_server_addr()",
            "host(x)", "hostmask(x)", "masklen(x)", "netmask(x)", "network(x)",
            "set_masklen(x, 24)", "broadcast(x)", "abbrev(x)", "family(x)",
            "point_distance(a, b)", "box_contain_pt(a, b)", "network_subeq(a, b)",
            "inetnot(a)", "on_pb(a, b)", "pg_stat_get_backend_client_addr(1)",
            "pg_stat_get_activity(1)", "pg_stat_get_ssl(1)", "pg_stat_get_gssapi(1)",
            "st_makepoint(1, 2)", "postgis_version()", "ll_to_earth(1, 2)", "earth_distance(a, b)",
        ):
            self._assert_rejected(f"SELECT {fn} FROM spine.t;", "[Inv2]")

    def test_invariant3_escape_hatches_and_trigger_execute(self) -> None:
        bad = [
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $$ BEGIN EXECUTE 'SELECT 1'; END $$;",
            "DO $$ BEGIN EXECUTE format('CREATE TABLE spine.%I (id int)', 'x'); END $$;",
            "PREPARE p AS SELECT 1; EXECUTE p;", "DO $$ BEGIN PREPARE p AS SELECT 1; END $$;",
            "SELECT query_to_xml('SELECT 1', true, false, '');",
            "SELECT table_to_xml('spine.cards', true, false, '');",
            "SELECT * FROM XMLTABLE('/a' PASSING '<a/>' COLUMNS x text PATH '.');",
            "SELECT pg_read_file('/etc/passwd');", "SELECT pg_read_binary_file('/etc/passwd');",
            "SELECT pg_ls_dir('.');", "SELECT pg_stat_file('PG_VERSION');",
            "SELECT to_regtype('point');", "SELECT regtypein('point');",
            "SELECT pg_input_is_valid('(1,2)', 'text');", "SELECT pg_input_error_info('(1,2)', 'text');",
            "SELECT lo_import('/etc/passwd');", "SELECT loread(0, 10);", "SELECT lowrite(0, ''::bytea);",
            "SELECT dblink('dbname=x', 'SELECT 1');",
            *(f"CREATE EXTENSION {ext};" for ext in ("postgres_fdw", "file_fdw", "postgis", "earthdistance", "cube")),
            "COPY spine.cards TO PROGRAM 'cat';", "DO $$ BEGIN COPY spine.cards TO PROGRAM 'cat'; END $$;",
            "CREATE LANGUAGE plpython3u;", "CREATE FUNCTION spine.f() RETURNS int LANGUAGE c AS 'lib', 'sym';",
            "ALTER SYSTEM SET log_statement = 'all';",
            "SET session_replication_role = replica;", "SET LOCAL session_replication_role TO replica;",
            "DO $$ BEGIN SET session_replication_role = replica; END $$;",
            "SELECT set_config('search_path', 'public', true);",
            "SELECT set_config('app.tenant_id', 'x', true);",
            "LOAD 'postgis';", "IMPORT FOREIGN SCHEMA s FROM SERVER srv INTO spine;",
        ]
        for sql in bad:
            self._assert_rejected(sql)
        self._assert_allowed(
            "BEGIN; CREATE FUNCTION spine.g() RETURNS trigger LANGUAGE plpgsql "
            "SET search_path = pg_catalog, pg_temp AS $$ BEGIN RETURN NEW; END $$; "
            "CREATE TRIGGER g BEFORE UPDATE ON spine.cards FOR EACH ROW EXECUTE FUNCTION spine.g(); "
            "GRANT EXECUTE ON FUNCTION spine.g() TO spine_app; COMMIT;"
        )

    def test_sidekick_r3_grammar_and_pinned_ddl_witnesses(self) -> None:
        for sql in (
            "ALTER FUNCTION to_jsonb(anyelement) RENAME TO safe_encode;",
            "ALTER FUNCTION to_jsonb RENAME TO safe_encode;",
            "ALTER ROUTINE spine.current_tenant() RENAME TO x;",
            "ALTER TYPE spine.t RENAME TO t2;", "ALTER DOMAIN spine.d RENAME TO d2;",
            "ALTER SCHEMA spine RENAME TO s2;", "ALTER DATABASE postgres SET search_path = public;",
            "CREATE VIEW spine.v AS SELECT 1;", "CREATE OR REPLACE TEMP RECURSIVE VIEW s.from AS SELECT 1;",
            "CREATE MATERIALIZED VIEW spine.mv AS SELECT 1;",
            "CREATE VIEW s.create AS SELECT a IS NOT DISTINCT FROM b FROM spine.cards;",
            "ALTER VIEW console.queue RENAME TO q2;", "DROP VIEW console.queue;",
            "SELECT a IS NOT DISTINCT FROM width(box '((0,0),(1,1))') FROM s.from;",
            "SELECT percentile_disc(0.5) WITHIN GROUP (ORDER BY height(box '((0,0),(1,1))')) FROM s.from;",
            "SELECT * FROM s.from WHERE x BETWEEN 1 AND 2; CREATE VIEW spine.v AS SELECT 1;",
            "WITH w AS (SELECT 1) SELECT * FROM (INSERT INTO spine.cards DEFAULT VALUES RETURNING width(x)) q;",
            "WITH w AS (INSERT INTO spine.t VALUES (1) RETURNING 1) SELECT * FROM XMLTABLE('/r' PASSING '<r/>' COLUMNS a text PATH '.');",
            "CREATE TABLE spine.sneaky AS SELECT to_jsonb(r) AS j FROM spine.reports r;",
            "CREATE TABLE spine.sneaky AS WITH w AS (SELECT 1) SELECT * FROM w;",
            "CREATE TABLE spine.sneaky (LIKE spine.events);", "CREATE TABLE spine.sneaky () INHERITS (spine.events);",
            "CREATE TABLE spine.sneaky OF spine.cards;", "SELECT to_jsonb(r) INTO spine.sneaky FROM spine.reports r;",
            "DO $$ BEGIN CREATE TABLE spine.sneaky AS SELECT 1; END $$;",
            "CREATE SCHEMA rogue;", "CREATE EXTENSION pgcrypto;",
            "CREATE TYPE spine.pair AS (a double precision, b double precision);",
            "CREATE DOMAIN spine.pair_dom AS text;",
            "CREATE OPERATOR spine.@@# (PROCEDURE = texteq, LEFTARG = text, RIGHTARG = text);",
            "CREATE CAST (text AS int) WITHOUT FUNCTION;",
            "CREATE TRANSFORM FOR int LANGUAGE sql (FROM SQL WITH FUNCTION f, TO SQL WITH FUNCTION g);",
            "CREATE COLLATION spine.c (LOCALE = 'C');",
            "CREATE EVENT TRIGGER et ON ddl_command_end EXECUTE FUNCTION spine.f();",
            "CREATE RULE r AS ON SELECT TO spine.cards DO INSTEAD NOTHING;",
            "CREATE FOREIGN TABLE spine.ft (id int) SERVER srv;",
            "CREATE SERVER srv FOREIGN DATA WRAPPER fdw;", "CREATE USER MAPPING FOR CURRENT_USER SERVER srv;",
            "SELECT pg_catalog.point(1, 2);", "SELECT pg_catalog.set_config('search_path', 'public', true);",
            "SELECT pg_catalog.version();", "CREATE TABLE pg_catalog.rogue (id int);",
            "DELETE FROM pg_catalog.pg_roles;",
            "CREATE FUNCTION pg_temp.evil() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql SET search_path = pg_temp, pg_catalog AS $$ SELECT 1 $$;",
            "SELECT * FROM pg_toast.pg_toast_1234;", "SELECT * FROM information_schema.tables;",
            "CREATE TABLE spine.sneaky (id uuid, blob jsonb NOT NULL);",
            "CREATE TABLE spine.dual_control_requests (id uuid, extra jsonb);",
            "DO $$ BEGIN CREATE TABLE spine.sneaky (id uuid, blob jsonb); END $$;",
            "ALTER TABLE spine.cards ADD COLUMN extra jsonb;", "ALTER TABLE spine.cards ALTER COLUMN base TYPE json;",
            "CREATE FUNCTION spine.leak() RETURNS jsonb LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.leak() RETURNS TABLE(j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.leak(OUT j jsonb) LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "DO $$ BEGIN CREATE FUNCTION spine.leak() RETURNS jsonb LANGUAGE sql AS $i$ SELECT '{}'::jsonb $i$; END $$;",
            "DO $$ BEGIN CREATE VIEW spine.hidden AS SELECT 1; END $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE plpgsql AS $b$ BEGIN ALTER FUNCTION to_jsonb RENAME TO x; END $b$;",
        ):
            self._assert_rejected(sql)
        self._assert_allowed(
            "SELECT a IS NOT DISTINCT FROM b FROM s.from AS f "
            "JOIN s.create view ON view.id = f.id WHERE f.score BETWEEN 1 AND 10;"
        )

    def test_sidekick_r1_round2_cures_and_fp_fixes(self) -> None:
        # [P0-1] PG18 scan.l exactness: uppercase \X is literal 'X', NOT a hex escape.
        self.assertEqual(tokenize_pg18("SELECT E'\\X2F\\X2A';")[1].value, "X2FX2A")
        self.assertEqual(tokenize_pg18("SELECT E'\\x2f\\x2a';")[1].value, "/*")
        for sql in (
            # [P0-1] Uppercase \X phantom comment in E'...' DO / CREATE FUNCTION bodies + unpinned E'...' bodies
            "DO E'BEGIN \\X2F\\X2A; EXECUTE ''CREATE TABLE spine.x (p point)''; \\X2A\\X2F END';",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS E'\\X2F\\X2A CREATE VIEW spine.v AS SELECT 1; \\X2A\\X2F SELECT 1;';",
            "DO E'BEGIN \\X2F\\X2A; COPY spine.cards TO PROGRAM ''cat''; \\X2A\\X2F END';",
            "DO E'BEGIN \\X2F\\X2A; CREATE EXTENSION postgis; \\X2A\\X2F END';",
            "DO E'BEGIN PERFORM 1; END';",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql AS E'SELECT 1';",
            # [P0-2] SELECT ... INTO inside LANGUAGE sql & top-level/alias INTO bypasses
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; $$;",
            "CREATE PROCEDURE spine.p() LANGUAGE sql AS $$ SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; $$;",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; END;",
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; END; END $$;",
            "SELECT to_jsonb(r) AS merge INTO spine.shadow_bag FROM spine.reports r;",
            'SELECT to_jsonb(r) AS "insert" INTO spine.shadow_bag FROM spine.reports r;',
            "SELECT (1) merge INTO spine.shadow_bag FROM spine.reports r;",
            # [P0-3] graph.edge_expansion J-view, ALTER TABLE view/rename/owner, %TYPE/%ROWTYPE, RETURNS record
            "CREATE TABLE spine.t (id uuid, e graph.edge_expansion);",
            "CREATE FUNCTION spine.f() RETURNS graph.edge_expansion LANGUAGE sql AS $$ SELECT NULL::graph.edge_expansion $$;",
            "ALTER TABLE console.queue SET (security_invoker = true);",
            "ALTER TABLE console.queue RENAME TO q2;",
            "ALTER TABLE spine.reports RENAME TO safe_bag;",
            "ALTER TABLE graph.edge_expansion RENAME TO safe_view;",
            "ALTER TABLE console.card_evidence OWNER TO spine_app;",
            "ALTER TABLE spine.cards SET (security_barrier = true);",
            "CREATE FUNCTION spine.f(x spine.reports.content_text%TYPE) RETURNS text LANGUAGE sql AS $$ SELECT x $$;",
            "CREATE FUNCTION spine.f(r spine.reports%ROWTYPE) RETURNS text LANGUAGE sql AS $$ SELECT '' $$;",
            "CREATE FUNCTION spine.f() RETURNS record LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS SETOF record LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f(OUT r record) LANGUAGE sql AS $$ SELECT row(1) $$;",
            # [P0-4] 3-part .pg_catalog. & comma-list / CONCURRENTLY DDL/DML targets
            "SELECT * FROM mydb.pg_catalog.pg_roles;",
            "DELETE FROM mydb.pg_catalog.pg_roles;",
            "GRANT SELECT ON spine.cards, pg_catalog.pg_roles TO spine_app;",
            "REVOKE ALL ON spine.cards, pg_catalog.pg_roles FROM PUBLIC;",
            "TRUNCATE spine.cards, pg_catalog.pg_roles;",
            "DROP TABLE spine.cards, pg_catalog.pg_roles;",
            "CREATE INDEX CONCURRENTLY pg_catalog.text ON spine.cards (card_id);",
            "CREATE INDEX IF NOT EXISTS pg_catalog.text ON spine.cards (card_id);",
            "LOCK TABLE spine.cards, pg_catalog.pg_roles;",
            # [P0-5] Inv1 expanded vocab, trailing digits, Cc / \u1680 / homoglyphs, person-place co-location
            *(
                f"CREATE TABLE spine.t (id uuid, {col} text);"
                for col in (
                    "lat", "lon", "lng", "lat_e7", "lon_e7", "lng_e7",
                    "remote_addr", "client_addr", "postal_code", "zip_code",
                    "last_known_location", "h3_index", "s2_cell_id", "idfa",
                    "device_fingerprint", "latitude1", "gps1", "geohash7",
                    "lat1", "lon2", "lng3",
                )
            ),
            'CREATE TABLE spine.t (id uuid, "lat\x07itude" text);',
            'CREATE TABLE spine.t (id uuid, "lat\u1680itude" text);',
            'CREATE TABLE spine.t (id uuid, "geo\u04bbash" text);',
            'CREATE TABLE spine.t (id uuid, "\u029fatitude" text);',
            'CREATE TABLE spine.t (id uuid, "gp\ua731" text);',
            "CREATE TABLE spine.checkins (id uuid, member_id uuid, room_id text);",
            "CREATE TABLE spine.presence (id uuid, person_id uuid, building_id text);",
            "CREATE TABLE spine.tracker (id uuid, reporter_id uuid, floor_id int);",
            "CREATE TABLE spine.zone_log (id uuid, user_id uuid, campus_zone text);",
            "ALTER TABLE spine.reports ADD COLUMN room_id text;",
            # [P1-6] Closed-positive DDL allowlist, PL/pgSQL EXPLAIN, PG18 symbols, search_path shadowing
            "DROP EVENT TRIGGER et;",
            "DROP EXTENSION pgcrypto;",
            "DROP SCHEMA spine;",
            "DROP ROLE spine_app;",
            "ALTER PROCEDURAL LANGUAGE plpgsql OWNER TO spine_app;",
            "ALTER LARGE OBJECT 12345 OWNER TO spine_app;",
            "CREATE CONVERSION spine.c FOR 'LATIN1' TO 'UTF8' FROM iso8859_1_to_utf8;",
            "CREATE TEXT SEARCH CONFIGURATION spine.tsc (COPY = english);",
            "DO $$ DECLARE r record; BEGIN FOR r IN EXPLAIN SELECT 1 LOOP NULL; END LOOP; END $$;",
            "CREATE FUNCTION spine.f() RETURNS SETOF text LANGUAGE plpgsql AS $$ BEGIN RETURN QUERY EXPLAIN SELECT 1; END $$;",
            "DO $$ DECLARE c refcursor; BEGIN OPEN c FOR EXPLAIN SELECT 1; END $$;",
            "SELECT * FROM pg_stat_get_wal_senders();",
            "SELECT * FROM pg_stat_wal_receiver;",
            "SELECT slope(a, b) FROM spine.t;",
            "SELECT pt_contained_poly(a, b) FROM spine.t;",
            "SELECT pt_contained_circle(a, b) FROM spine.t;",
            "SELECT dist_lb(a, b) FROM spine.t;",
            "SELECT isvertical(a) FROM spine.t;",
            "SELECT ishorizontal(a) FROM spine.t;",
            "SELECT isperp(a, b) FROM spine.t;",
            "SELECT isparallel(a, b) FROM spine.t;",
            "CREATE TABLE spine.t (id uuid, x _regtype);",
            "CREATE TABLE spine.t (id uuid, x regdatabase);",
            "CREATE TABLE spine.t (id uuid, x jsonpath);",
            "SET search_path = public, pg_catalog, pg_temp;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = public, pg_catalog AS $$ SELECT 1 $$;",
            "RESET search_path;",
        ):
            self._assert_rejected(sql)

        # [P2-7] Valid-SQL false positives fixed + Cohort 2 0162 benign pg_catalog helpers
        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog SET work_mem = '1MB' AS $$ SELECT 1 $$;",
            "CREATE TABLE spine.notices_i18n (id uuid PRIMARY KEY, language text NOT NULL);",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS $$ DECLARE x int; BEGIN SELECT 1 INTO x; RETURN x; END $$;",
            "WITH w AS (SELECT 1) INSERT INTO spine.t SELECT * FROM w;",
            (
                "CREATE FUNCTION spine.g() RETURNS trigger LANGUAGE plpgsql SET search_path = pg_catalog, pg_temp AS $$\n"
                "BEGIN\n"
                "  IF pg_catalog.octet_length(NEW.commitment) <> 32\n"
                "     OR pg_catalog.row_security_active('spine.report_media'::pg_catalog.regclass)\n"
                "     OR NEW.expires_at > pg_catalog.now() + pg_catalog.make_interval(days => 1)\n"
                "     OR (NEW.payload OPERATOR(pg_catalog.?) '_w6_3_shield'\n"
                "         AND (NEW.payload OPERATOR(pg_catalog.->) 'k') IS NOT NULL)\n"
                "     OR EXISTS (SELECT 1 FROM pg_catalog.jsonb_array_elements_text(NEW.refs) r(v) WHERE pg_catalog.substr(r.v, 1, 1) = 'a')\n"
                "     OR EXISTS (SELECT 1 FROM pg_catalog.jsonb_each(NEW.payload) e) THEN\n"
                "    RETURN NEW;\n"
                "  END IF;\n"
                "  RETURN NEW;\n"
                "END $$;"
            ),
        ):
            self._assert_allowed(valid_sql)

    def test_delta_attacker_7_findings_fail_closed(self) -> None:
        for sql in (
            # [P0-1] Parenthesized (SELECT ... INTO ...) bypasses
            "(SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r);",
            "((SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r));",
            "WITH w AS (SELECT 1) (SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r);",
            "CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $$ (SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r); $$;",
            # [P0-2] Quoted "search_path" in SET / CREATE FUNCTION / RESET
            'SET "search_path" = \'pg_temp, pg_catalog\';',
            'SET "search_path" = public;',
            'CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET "search_path" FROM CURRENT AS $$ SELECT 1 $$;',
            'RESET "search_path";',
            # [P0-3] Top-level WITH ... DELETE/UPDATE/INSERT/MERGE & COMMENT/SECURITY LABEL ON COLUMN
            "WITH w AS (SELECT 1) DELETE FROM pg_catalog.pg_roles;",
            "WITH w AS (SELECT 1) UPDATE pg_catalog.pg_roles SET rolsuper = true;",
            "WITH w AS (SELECT 1) INSERT INTO pg_catalog.pg_roles DEFAULT VALUES;",
            "WITH w AS (SELECT 1) MERGE INTO pg_catalog.pg_roles r USING (SELECT 1) s ON false WHEN NOT MATCHED THEN DO NOTHING;",
            "COMMENT ON COLUMN pg_catalog.pg_roles.rolname IS 'x';",
            "SECURITY LABEL FOR selinux ON COLUMN pg_catalog.pg_roles.rolname IS 'x';",
            # [P1-4] Quoted ALTER TABLE reloptions & 3-part db.schema.tbl targets
            'ALTER TABLE spine.cards SET ("security_barrier" = true);',
            'ALTER TABLE mydb.console.queue SET ("security_invoker" = true);',
            "ALTER TABLE mydb.console.queue ALTER COLUMN card_id SET DEFAULT '00000000-0000-0000-0000-000000000000'::uuid;",
            "ALTER TABLE mydb.spine.member_contacts ADD COLUMN room_id text;",
            # [P1-5] Multi-statement co-location & ALTER TABLE RENAME [COLUMN] ... TO <place_col>
            "CREATE TABLE spine.checkins (id uuid PRIMARY KEY, member_id uuid); ALTER TABLE spine.checkins ADD COLUMN room_id text;",
            "CREATE TABLE spine.checkins (id uuid PRIMARY KEY, room_id text); ALTER TABLE spine.checkins ADD COLUMN member_id uuid;",
            "ALTER TABLE spine.reports RENAME COLUMN card_id TO room_id;",
            "ALTER TABLE spine.reports RENAME card_id TO room_id;",
            # [P1-6] BEGIN ATOMIC + CASE ... END; premature atomic_depth decrement
            "DO $$ BEGIN CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql BEGIN ATOMIC SELECT CASE WHEN true THEN 1 END; SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; END; END $$;",
        ):
            self._assert_rejected(sql)

        # [P2-7] Valid ALTER TABLE DROP/ALTER COLUMN inside DO $$ BEGIN ... END $$ + lawful WITH ... SELECT from pg_catalog
        for valid_sql in (
            "DO $$ BEGIN ALTER TABLE spine.cards DROP COLUMN IF EXISTS x; END $$;",
            "DO $$ BEGIN ALTER TABLE spine.cards ALTER COLUMN base SET NOT NULL; END $$;",
            "WITH w AS (SELECT 1) SELECT r.rolsuper FROM pg_catalog.pg_roles AS r;",
        ):
            self._assert_allowed(valid_sql)

    def test_sidekick_r2_round3_final_cures(self) -> None:
        # [P0-1] SET ... = begin / return must not terminate CREATE FUNCTION/PROCEDURE header scan
        for sql in (
            "CREATE FUNCTION spine.f() RETURNS int SET search_path = pg_catalog, begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc TO return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = begin, atomic LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = 'x', begin LANGUAGE sql AS $$ COPY spine.cards TO PROGRAM 'cat'; $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = -1, +2.5, return LANGUAGE sql AS $$ CREATE VIEW spine.v AS SELECT 1; $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc FROM CURRENT SET my.guc2 = begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET search_path = pg_catalog, begin AS $$ BEGIN EXECUTE 'SELECT 1'; END $$ LANGUAGE plpgsql;",
            "CREATE FUNCTION spine.f() RETURNS return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS SETOF return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SUPPORT return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int RESET begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET search_path = public, begin LANGUAGE sql AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS jsonb SET my.guc = begin LANGUAGE sql AS $$ SELECT '{}'::jsonb $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET my.guc = begin BEGIN ATOMIC SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; END;",
        ):
            self._assert_rejected(sql)

        # [P0-2] PL/pgSQL <<label>> prefixes (single, chained, quoted, keyword-named) must not bypass Inv3/body/pg_catalog
        for sql in (
            "<<lbl>> COPY spine.cards TO PROGRAM 'cat';",
            "<<l1>> <<l2>> PREPARE p AS SELECT 1;",
            "<<lbl>> LOAD 'postgis';",
            "<<lbl>> IMPORT FOREIGN SCHEMA s FROM SERVER srv INTO spine;",
            "DO $$ BEGIN <<lbl>> CREATE FUNCTION spine.f() RETURNS int LANGUAGE plpython3u AS $b$ return 1 $b$; END $$;",
            "DO $$ BEGIN <<lbl>> DO $d$ BEGIN COPY spine.cards TO PROGRAM 'cat'; END $d$; END $$;",
            "DO $$ BEGIN <<l1>> <<l2>> UPDATE pg_catalog.pg_class SET relname = 'x'; END $$;",
            "DO $$ BEGIN <<lbl>> DELETE FROM pg_catalog.pg_roles; END $$;",
            "<<lbl>> DELETE FROM pg_catalog.pg_roles;",
            "DO $$ BEGIN <<begin>> DELETE FROM pg_catalog.pg_roles; END $$;",
            "DO $$ <<lbl>> BEGIN <<l2>> COPY spine.cards TO PROGRAM 'cat'; END $$;",
            'DO $$ <<"my_lbl">> BEGIN IF true THEN <<lbl>> PREPARE p AS SELECT 1; END IF; END $$;',
            "DO $$ BEGIN <<lbl>> CREATE FUNCTION spine.f() RETURNS void LANGUAGE sql AS $b$ SELECT to_jsonb(r) INTO spine.shadow_bag FROM spine.reports r; $b$; END $$;",
        ):
            self._assert_rejected(sql)

        # [P2-3] Negative checks: ALTER TABLE shorthand must still reject jsonb & non-column ALTER/DROP DDL
        for sql in (
            "ALTER TABLE spine.cards ALTER col TYPE jsonb;",
            "ALTER TABLE spine.cards ALTER col SET DATA TYPE jsonb;",
            "ALTER TABLE spine.cards ALTER col TYPE pg_catalog.jsonb;",
            "ALTER TABLE spine.cards ALTER ROLE r;",
            "ALTER TABLE spine.cards ALTER VIEW v;",
            "ALTER TABLE spine.cards ALTER FUNCTION f;",
            "ALTER TABLE spine.cards DROP VIEW v;",
            "ALTER TABLE spine.cards DROP TABLE spine.other;",
            "ALTER TABLE spine.cards DROP ROLE r;",
            "ALTER TABLE spine.cards DROP EXTENSION pgcrypto;",
            "ALTER TABLE spine.cards DROP SCHEMA spine;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # Valid PG18 SQL-standard bodies, SET clauses, benign PL/pgSQL labels, bit-shifts, and ALTER TABLE shorthand
        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog RETURN 1;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET my.guc = to RETURN 1;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp SET work_mem = '4MB' BEGIN ATOMIC SELECT 1; END;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp SET my.guc = -1, +2.5, DEFAULT AS $$ SELECT 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, pg_temp SET my.guc FROM CURRENT AS $$ SELECT 1 $$;",
            "DO $$ <<outer_blk>> BEGIN <<inner_blk>> PERFORM 1; END outer_blk $$;",
            "SELECT (1 << 4) >> 1;",
            "ALTER TABLE spine.cards ALTER base SET NOT NULL;",
            "ALTER TABLE spine.cards ALTER base TYPE text;",
            "ALTER TABLE spine.cards ALTER base SET DATA TYPE text;",
            "ALTER TABLE spine.cards ALTER base DROP DEFAULT;",
            "ALTER TABLE spine.cards ALTER base DROP NOT NULL;",
            "ALTER TABLE spine.cards ALTER seq_no RESTART WITH 10;",
            "ALTER TABLE spine.cards ALTER seq_no ADD GENERATED ALWAYS AS IDENTITY;",
            "ALTER TABLE spine.cards ALTER CONSTRAINT cards_pkey DEFERRABLE;",
            "ALTER TABLE spine.cards DROP legacy_note;",
            "ALTER TABLE spine.cards DROP IF EXISTS legacy_note CASCADE;",
            "ALTER TABLE spine.cards DROP legacy_a RESTRICT, DROP IF EXISTS legacy_b CASCADE;",
            "DO $$ BEGIN ALTER TABLE spine.cards ALTER base SET NOT NULL; ALTER TABLE spine.cards DROP IF EXISTS legacy_note; END $$;",
        ):
            self._assert_allowed(valid_sql)

    def test_brutal_local_attacker_7_findings_and_fp_fixes(self) -> None:
        # [P0-1] PG18 set_rest_more special forms without '=' / 'TO' in CREATE FUNCTION headers
        for sql in (
            "CREATE FUNCTION spine.f() RETURNS int SET ROLE return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET ROLE begin LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET SESSION AUTHORIZATION return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET SESSION AUTHORIZATION DEFAULT SET ROLE return LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET NAMES LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET NAMES 'UTF8' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET CATALOG 'postgres' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET TRANSACTION SNAPSHOT '00000003-0000001A-1' LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET XML OPTION DOCUMENT LANGUAGE plpython3u AS $$ return 1 $$;",
            "CREATE FUNCTION spine.f() RETURNS int SET ROLE return LANGUAGE sql AS $$ COPY spine.cards TO PROGRAM 'cat'; $$;",
        ):
            self._assert_rejected(sql)

        # [P0-2] SET [LOCAL|SESSION] SCHEMA '...' alias for SET search_path
        for sql in (
            "SET SCHEMA 'public';",
            "SET LOCAL SCHEMA 'pg_temp, pg_catalog';",
            "SET SESSION SCHEMA 'public';",
            "DO $$ BEGIN SET LOCAL SCHEMA 'public'; END $$;",
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET SCHEMA 'public' AS $$ SELECT 1 $$;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P1-3] Comma-list pg_catalog DDL/DML targets after _PGCAT_CLAUSE_STOPS table names
        for sql in (
            "TRUNCATE spine.set, pg_catalog.pg_roles;",
            "TRUNCATE set, pg_catalog.pg_roles;",
            "DROP TABLE spine.set, pg_catalog.pg_class;",
            "GRANT ALL ON spine.set, pg_catalog.pg_class TO spine_app;",
            "REVOKE ALL ON spine.values, pg_catalog.pg_roles FROM PUBLIC;",
            "LOCK TABLE spine.add, pg_catalog.pg_class;",
        ):
            self._assert_rejected(sql, "[Inv4]")

        # [P1-4] DISCARD ALL / PLANS / TEMP bypass of RESET search_path / RESET ALL
        for sql in (
            "DISCARD ALL;",
            "DISCARD TEMP;",
            "DO $$ BEGIN DISCARD ALL; END $$;",
            "DO $$ BEGIN <<lbl>> DISCARD TEMP; END $$;",
        ):
            self._assert_rejected(sql, "[Inv3]")

        # Negative guards kept intact for [P2-5], [P2-6], [P2-7], and ON TYPE pg_catalog.*
        for sql in (
            "CREATE FUNCTION spine.f() RETURNS int LANGUAGE sql SET search_path = pg_catalog, return, 'pg_temp' AS $$ SELECT 1 $$;",
            "ALTER TABLE spine.cards ALTER ROLE r RESET ALL;",
            "CREATE FUNCTION language() RETURNS int LANGUAGE plpython3u AS $$ return 1 $$;",
            "COMMENT ON TYPE pg_catalog.text IS 'x';",
            "GRANT USAGE ON TYPE pg_catalog.text TO spine_app;",
        ):
            self._assert_rejected(sql)

        # [P2-5], [P2-6], [P2-7] & Delta [P2-1]/[P2-2] valid PG18 SQL false positives fixed
        for valid_sql in (
            "CREATE FUNCTION spine.f() RETURNS text LANGUAGE sql SET search_path = pg_catalog RETURN 'hello';",
            "ALTER TABLE spine.cards ALTER base RESET (n_distinct);",
            "CREATE FUNCTION language() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;",
            'CREATE FUNCTION "as"() RETURNS int LANGUAGE sql AS $$ SELECT 1 $$;',
            "CREATE TABLE spine.t (id uuid, discard bool);",
            "SELECT discard FROM spine.t;",
            "ALTER TABLE spine.cards ALTER base TYPE pg_catalog.text;",
        ):
            self._assert_allowed(valid_sql)


if __name__ == "__main__":
    unittest.main()
