"""Recognize the assertions in an already retained fictional U7 source field."""
import bisect
import json
import re
import sys
import unicodedata
from datetime import date, datetime, time as dt_time, timedelta, timezone


def _char_class_from_chars(chars):
    """Build a compact regex character-class body from an iterable of single characters."""
    cps = sorted({ord(ch) for ch in chars})
    if not cps:
        return ""
    parts = []
    start = prev = cps[0]

    def _esc(cp):
        ch = chr(cp)
        if ch in "\\-[]^":
            return "\\" + ch
        if cp < 0x20 or cp == 0x7F:
            return f"\\x{cp:02x}"
        if cp < 0x100:
            return f"\\x{cp:02x}" if cp >= 0x80 else ch
        if cp < 0x10000:
            return f"\\u{cp:04x}"
        return f"\\U{cp:08x}"

    for cp in cps[1:]:
        if cp == prev + 1:
            prev = cp
        else:
            parts.append(_esc(start) if start == prev else f"{_esc(start)}-{_esc(prev)}")
            start = prev = cp
    parts.append(_esc(start) if start == prev else f"{_esc(start)}-{_esc(prev)}")
    return "".join(parts)


_CHANNEL_LABELS = {"channel", "source_channel", "source"}
_CLOCK_LABELS = {"received", "at"}
_LABELS = _CHANNEL_LABELS | _CLOCK_LABELS
_ASCII_SPACE = " \t\n\r\f\v"
_JSON_SPACE = " \t\n\r"
_DEFAULT_IGNORABLE_EXTRAS = frozenset(
    {"\u034f", "\u115f", "\u1160", "\u17b4", "\u17b5", "\u2800", "\u3164", "\uffa0"}
    | {chr(cp) for cp in range(0x180B, 0x1810)}
    | {chr(cp) for cp in range(0xFE00, 0xFE10)}
    | {chr(cp) for cp in range(0xE0100, 0xE01F0)}
)
_SIGN_UNAMBIG_CHARS = "+\uff0b\ufe62−\uff0d\ufe63-"
_DASH_BEFORE_DIGIT_EXTRAS = frozenset(
    "\u00b1\u207a\u207b\u2213\u208a\u208b\u02d6\u02d7\u2795\u2796\u2052\u2238\U00010d6e"
)


def _build_unicode_char_tables():
    zspace_chars = []
    dash_chars = []
    for cp in range(0x110000):
        if 0xD800 <= cp <= 0xDFFF:
            continue
        ch = chr(cp)
        cat = unicodedata.category(ch)
        if ch not in _ASCII_SPACE and (cat in ("Cc", "Cf", "Zs", "Zl", "Zp") or ch in _DEFAULT_IGNORABLE_EXTRAS):
            zspace_chars.append(ch)
        if ch not in _SIGN_UNAMBIG_CHARS and (cat == "Pd" or ch in _DASH_BEFORE_DIGIT_EXTRAS):
            dash_chars.append(ch)
    return "".join(zspace_chars), "".join(dash_chars)


_ZSPACE_NON_ASCII_CHARS, _DASH_BEFORE_DIGIT_CHARS = _build_unicode_char_tables()
_ZSPACE_NON_ASCII_BODY = _char_class_from_chars(_ZSPACE_NON_ASCII_CHARS)
_ZSPACE_NON_ASCII = rf"[{_ZSPACE_NON_ASCII_BODY}]"
_ZSPACE = rf"[\s{_ZSPACE_NON_ASCII_BODY}]"
_SIGN_UNAMBIG = rf"[{_char_class_from_chars(_SIGN_UNAMBIG_CHARS)}]"
_DASH_BEFORE_DIGIT = rf"[{_char_class_from_chars(_DASH_BEFORE_DIGIT_CHARS)}]"
_SIGN = rf"[{_char_class_from_chars(_SIGN_UNAMBIG_CHARS + _DASH_BEFORE_DIGIT_CHARS)}]"
_FULLWIDTH_ASCII_TABLE = str.maketrans(
    {cp: cp - 0xFEE0 for cp in range(0xFF01, 0xFF5F)}
    | {
        0x201A: "'",
        0x2018: "'",
        0x2019: "'",
        0x201C: '"',
        0x201D: '"',
        0x201E: '"',
        0x00AB: "<",
        0x00BB: ">",
        0x2039: "<",
        0x203A: ">",
        0x27E8: "<",
        0x27E9: ">",
        0x3008: "<",
        0x3009: ">",
        0x300A: "<",
        0x300B: ">",
        0x300C: "[",
        0x300D: "]",
        0x300E: "[",
        0x300F: "]",
        0x3010: "[",
        0x3011: "]",
        0x3014: "[",
        0x3015: "]",
        0x3016: "[",
        0x3017: "]",
        0x3018: "[",
        0x3019: "]",
        0x301A: "[",
        0x301B: "]",
        0xFE50: ",",
        0xFE55: ":",
        0xFE59: "(",
        0xFE5A: ")",
        0xFE5B: "{",
        0xFE5C: "}",
        0xFE5D: "[",
        0xFE5E: "]",
        0xFE64: "<",
        0xFE65: ">",
        0xFE66: "=",
        0xFF5F: "(",
        0xFF60: ")",
        0xFF62: "[",
        0xFF63: "]",
    }
)


def _fold_fullwidth_ascii(text):
    """Fold fullwidth ASCII homoglyphs and typographic quotes/guillemets/CJK brackets to ASCII in O(n) for zone detection."""
    return text if text.isascii() else text.translate(_FULLWIDTH_ASCII_TABLE)


def _fold_fullwidth_cached(text, _memo=None):
    """Like `_fold_fullwidth_ascii`, memoizing non-ASCII strings >= 64 chars in per-call `_memo`."""
    if text.isascii():
        return text
    if _memo is not None and len(text) >= 64:
        mkey = ("fw", text)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
        folded = text.translate(_FULLWIDTH_ASCII_TABLE)
        _memo[mkey] = folded
        return folded
    return text.translate(_FULLWIDTH_ASCII_TABLE)


_OFFSET = r"[+−-]\d{2}(?::?\d{2})?(?![:\d])"
_OFFSET_PREFIX_RE = re.compile(rf"^{_OFFSET}", re.ASCII)
_BASE_ZONE = rf"(?:UTC\s*{_OFFSET}|UTC(?!\s*[+−-]|[\d(])|Z(?!\s*[+−-]|[\d(])|{_OFFSET})"
_BAD_PAREN = rf"\s*\((?!\s*{_BASE_ZONE}\s*\))"
_ZONE = rf"(?:UTC\s*{_OFFSET}(?!{_BAD_PAREN})|(?:UTC|Z)(?!\s*[+−-]|[\d(]|{_BAD_PAREN})|{_OFFSET}(?!{_BAD_PAREN}))"
_PAREN_ANNOTATION = re.compile(rf"\(\s*{_BASE_ZONE}\s*\)(?=$|[\s,/])", re.I | re.ASCII)
_ANNOTATION_TOKEN = rf"(?:\(\s*{_BASE_ZONE}\s*\)|UTC\s*{_OFFSET}|{_OFFSET})"
_DATE = r"(?:\d{4}-\d{2}-\d{2}|\d{8})"
_CLOCK = r"(?:\d{2}(?::\d{2}){1,2}|\d{2}(?:\d{2}){0,2})"
_INSTANT = re.compile(
    rf"(?P<date>{_DATE})[T ](?P<clock>{_CLOCK})(?:[.,](?P<fraction>\d+))?"
    rf"(?:\s*(?P<zone>{_ZONE})|(?!\s*(?:UTC\b|Z\b|{_SIGN_UNAMBIG}|{_DASH_BEFORE_DIGIT}\d|\((?!\s*{_BASE_ZONE}\s*\)))))",
    re.I | re.ASCII,
)
_ANNOTATION = re.compile(rf"(?:\s++\(\s*({_BASE_ZONE})\s*\)|\s++({_BASE_ZONE}))$", re.I | re.ASCII)
_BARE_UTC_Z_END = re.compile(r"(?:UTC|Z)$", re.I | re.ASCII)
_UTC_OFFSET = re.compile(rf"UTC\s*{_OFFSET}$", re.I | re.ASCII)
_ZONE_ABBREVS = frozenset({
    "GMT", "EST", "EDT", "CST", "CDT", "MST", "MDT", "PST", "PDT",
    "AST", "ADT", "HST", "HDT", "AKST", "AKDT", "NST", "NDT",
    "CET", "CEST", "EET", "EEST", "WET", "WEST", "BST", "IST",
    "JST", "KST", "HKT", "SGT", "PKT", "MSK", "BRT", "ART",
    "AEST", "AEDT", "ACST", "ACDT", "AWST", "NZST", "NZDT",
    "SAST", "CAT", "EAT", "WAT", "ICT", "WIB", "WITA", "WIT",
    "PHT", "CHST", "SST",
})
_ZONE_ABBREV_ALT = "|".join(sorted(_ZONE_ABBREVS))
_ZONE_ABBREV_LOWER_ALT = "|".join(sorted(a.lower() for a in _ZONE_ABBREVS))


def _html_numeric_lookahead(group_name):
    return (
        rf"(?!(?-i:<(?!(?i:tz|timezone|ut|utc|gmt|{_ZONE_ABBREV_LOWER_ALT})\b|(?-i:[A-Z]{{2,4}}T\b))"
        rf"(?P<{group_name}>[A-Za-z][A-Za-z0-9]{{1,7}})>\d+</(?P={group_name})>(?=[.)\]}};!?]*(?:$|[\s,/\'\"=]))))"
    )


def _posix_angle_tz_body(group_name):
    return (
        rf"(?:<{_ZSPACE_NON_ASCII}*{_SIGN}[0-9]{{1,4}}(?::[0-9]{{2}})?> (?:[^\s,/=:'\"({{\[]|:(?=\d))*"
        .replace("> (", ">(")
        + rf"|{_html_numeric_lookahead(group_name)}<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>{_SIGN}?\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*)"
    )


_HTML_NUMERIC_TAG_RE = re.compile(
    rf"<(?!(?i:tz|timezone|ut|utc|gmt|{_ZONE_ABBREV_LOWER_ALT})\b|(?-i:[A-Z]{{2,4}}T\b))"
    rf"(?P<htag>[A-Za-z][A-Za-z0-9]{{1,7}})>\d+</(?P=htag)>",
    re.ASCII,
)
_TZ_SIGNED_OFFSET = (
    rf"(?:(?:{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T))(?:\d+(?:[A-Z]{{1,5}}\d*)?)?|(?:UTC|GMT|UT|Z)\d+(?:[A-Z]{{1,5}}\d*)?)"
    rf"{_ZSPACE_NON_ASCII}*{_SIGN}+{_ZSPACE_NON_ASCII}*\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))"
)
_POSIX_TZ_COLON = (
    rf"(?:UTC|GMT|UT|Z|{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T))"
    rf"\d+(?:[A-Z]{{1,5}}\d*)?:\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))"
)
_POSIX_ANGLE_TZ_BODY = _posix_angle_tz_body("htag_body")
_POSIX_ANGLE_TZ = rf"{_posix_angle_tz_body('htag_bad')}(?=$|[\s,/=({{[\'\"]|:(?!\d))"
_BAD_ZONE = (
    rf"(?:(?!Z\s+{_OFFSET}(?=$|[\s,/]))"
    rf"(?:UTC|GMT|UT|Z){_ZSPACE}*(?:{_SIGN}+{_ZSPACE}+\d(?:[^\s,/=:'\"({{\[]|:(?=\d))*|{_SIGN}(?:[^\s,/=:'\"({{\[]|:(?=\d))*)"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))|{_TZ_SIGNED_OFFSET}|{_POSIX_TZ_COLON}|{_POSIX_ANGLE_TZ})"
)
_GLUED_EMPTY_PUNCT = r"(?:[.)\]};!?>]|<>)"
_ZONE_OTHER_PREFIX = (
    rf"(?:{_ZSPACE}*{_GLUED_EMPTY_PUNCT}*(?:{_SIGN_UNAMBIG}|{_DASH_BEFORE_DIGIT}(?=\d)|(?:UTC|GMT|Z)\.+|(?:UT|tz|timezone){_ZSPACE}*{_SIGN}(?={_ZSPACE}*\d)|UT{_ZSPACE}*{_SIGN}|{_posix_angle_tz_body('htag_oth')})"
    rf"|(?:{_ZSPACE}+{_GLUED_EMPTY_PUNCT}*|{_GLUED_EMPTY_PUNCT}+)(?:UTC|GMT|Z|{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T))(?![A-Za-z_]))"
)
_CLOCK_LABEL = re.compile(r"\b(?:received|at)\b(?:\s*[:=]\s*|\s+)(?=\S)", re.I | re.ASCII)
_QUOTED = r"""(?:"(?:\\[\s\S]|[^"\\])*"|'(?:\\[\s\S]|[^'\\])*')"""
# Quoted values and complete timestamps are single tokens, including their
# decimal commas. A closing quote can only close the value that opened it.
_NAME = r"[a-z_][a-z_0-9]*"
_COMPOUND_NAME = rf"{_NAME}(?:[.-][a-z_0-9]+|\[\s*(?:\d+|{_NAME}(?:[.-][a-z_0-9]+)*|{_QUOTED})\s*\])*"
_KEY_EXPR = rf"(?P<key_name>{_COMPOUND_NAME}|{_QUOTED})(?P<key_op>(?:\s*[:=])+)"
_TOKEN = re.compile(
    rf"(?P<space>\s+)|"
    rf"(?P<instant>{_INSTANT.pattern})(?=$|[\s,/])|"
    rf"(?P<annotation>{_ANNOTATION_TOKEN})(?=$|[\s,/])|"
    rf"(?P<unknown>{_BAD_ZONE})|"
    rf"(?P<key>{_KEY_EXPR})|"
    rf"(?P<quoted>{_QUOTED})|(?P<unclosed>['\"][\s\S]*)|"
    rf"""(?P<word>{_COMPOUND_NAME})(?=$|[\s,:=/'"])|"""
    rf"(?P<assign>(?:\s*[:=])+)|(?P<separator>[,/])|"
    rf"(?P<other>(?:{_DATE}T|\d+:\d|{_ZONE_OTHER_PREFIX}|<[^>\s,/({{[:='\"]+(?::\d+)*>)(?:[^\s,/({{[:='\"]|:(?=\d))*|[^\s,/({{[:='\"]+)",
    re.I | re.ASCII,
)
def _reject_json_constant(token):
    raise ValueError(f"invalid JSON constant: {token}")


_JSON = json.JSONDecoder(object_pairs_hook=list, parse_constant=_reject_json_constant)  # preserves duplicate keys


_ZSPACE_CHARS = _ASCII_SPACE + _ZSPACE_NON_ASCII_CHARS
_ZSPACE_ASCII_CHARS = "".join(ch for ch in _ZSPACE_CHARS if ord(ch) < 128)
_ZSPACE_SET = frozenset(_ZSPACE_CHARS)
_ZSPACE_NON_ASCII_SET = frozenset(_ZSPACE_NON_ASCII_CHARS)
_SIGN_ALL_SET = frozenset(_SIGN_UNAMBIG_CHARS + _DASH_BEFORE_DIGIT_CHARS)
_ASSIGN_OP_RE = re.compile(r"(?:\s*[:=])+", re.ASCII)
_SIMPLE_OTHER_RE = re.compile(r"[^\s,/({[:='\"]+", re.ASCII)
_FW_CONTAINER_SCAN_RE = re.compile(r"""['"()\[\]{}]""", re.ASCII)
_WRAPPER_BRACKETS_RE = re.compile(r"[()\[\]{}]", re.ASCII)
_PAREN_ONLY_RE = re.compile(r"[()]", re.ASCII)
_BRACKET_ONLY_RE = re.compile(r"[\[\]]", re.ASCII)
_BRACE_ONLY_RE = re.compile(r"[{}]", re.ASCII)
_PAREN_OR_QUOTED_RE = re.compile(
    r'"[^"\\]*(?:\\[\s\S][^"\\]*)*"|\'[^\'\\]*(?:\\[\s\S][^\'\\]*)*\'|[()"\']',
    re.ASCII,
)
def _fw_chars_for(target_ch):
    out = []
    for cp, mapped in _FULLWIDTH_ASCII_TABLE.items():
        ch = chr(mapped) if isinstance(mapped, int) else mapped
        if ch == target_ch:
            out.append(chr(cp))
    return frozenset(out)


_FW_OPEN_P_RE = re.compile("[" + re.escape("".join(_fw_chars_for("("))) + "]")
_FW_OPEN_B_RE = re.compile("[" + re.escape("".join(_fw_chars_for("["))) + "]")
_FW_OPEN_C_RE = re.compile("[" + re.escape("".join(_fw_chars_for("{"))) + "]")
_UNICODE_ANGLE_OPEN_SET = _fw_chars_for("<")
_UNICODE_ANGLE_CLOSE_SET = _fw_chars_for(">")
_ALL_ANGLE_SINGLE_SET = _UNICODE_ANGLE_OPEN_SET | _UNICODE_ANGLE_CLOSE_SET | frozenset("<>")
_UNICODE_ANGLE_OPEN_RE = re.compile("[" + re.escape("".join(_UNICODE_ANGLE_OPEN_SET)) + "]")
_PAREN_GROUP_SCAN_RE = re.compile(r"""['"()]""", re.ASCII)
_ASCII_DIGIT_RE = re.compile(r"[0-9]", re.ASCII)
_NON_EMPTY_JSON_ASCII_RE = re.compile(r"[0-9A-Za-kmo-tv-z]", re.ASCII)
_JSON_ARR_STARTERS = frozenset('"{[-0123456789ntf]')
_INSTANT_TOKEN_RE = re.compile(rf"(?:{_INSTANT.pattern})(?=$|[\s,/])", re.I | re.ASCII)
_UNQUOTED_ANGLE_TOKEN_RE = re.compile(
    r'"[^"\\]*(?:\\[\s\S][^"\\]*)*"|\'[^\'\\]*(?:\\[\s\S][^\'\\]*)*\'|[<>"\']',
    re.ASCII,
)


def _zstrip(text):
    """Strip `_ZSPACE_CHARS` using the 1-byte ASCII fast path whenever `text.isascii()`."""
    return text.strip(_ZSPACE_ASCII_CHARS) if text.isascii() else text.strip(_ZSPACE_CHARS)


def _zlstrip(text):
    return text.lstrip(_ZSPACE_ASCII_CHARS) if text.isascii() else text.lstrip(_ZSPACE_CHARS)


_ASCII_SPACE_SET = frozenset(_ASCII_SPACE)
_DELIM_SET = frozenset(_ASCII_SPACE + ",/:=")
_KEY_SEP_SET = frozenset(_ASCII_SPACE + ",/")


def _is_delim(ch):
    return ch in _DELIM_SET


def _is_key_sep(ch):
    return ch in _KEY_SEP_SET


def _skip_quoted_checked(text, pos):
    """Return `(end_pos, is_closed)` for a single- or double-quoted span, respecting backslash escapes."""
    quote = text[pos]
    n = len(text)
    if pos + 1 < n and text[pos + 1] == quote:
        return pos + 2, True
    q = text.find(quote, pos + 1)
    if q == -1:
        return n, False
    bs = text.find("\\", pos + 1, q)
    if bs == -1:
        return q + 1, True
    pos = bs
    while pos < n:
        ch = text[pos]
        if ch == "\\":
            pos += 2
            continue
        if ch == quote:
            return pos + 1, True
        pos += 1
    return n, False


def _skip_quoted(text, pos):
    """Advance past a single- or double-quoted span, respecting backslash escapes."""
    return _skip_quoted_checked(text, pos)[0]


def _consume_glued_run(text, pos):
    """Consume an opaque glued sequence atomically across quotes, parens, braces, and brackets."""
    n = len(text)
    depth = 0
    while pos < n:
        ch = text[pos]
        if ch in ("'", '"'):
            pos = _skip_quoted(text, pos)
            continue
        if ch in "{[(":
            depth += 1
            pos += 1
            continue
        if ch in "}])":
            if depth > 0:
                depth -= 1
            pos += 1
            continue
        if depth == 0 and _is_delim(ch):
            if (
                ch == ":"
                and pos > 0
                and pos + 1 < n
                and "0" <= text[pos - 1] <= "9"
                and "0" <= text[pos + 1] <= "9"
            ):
                pos += 1
                continue
            break
        pos += 1
    return pos


def _consume_paren_group(text, pos, *, has_quotes=None):
    """Consume a non-annotation parenthesized group atomically across spaces, commas, nesting, and quotes."""
    n = len(text)
    if pos + 1 < n and text[pos + 1] == ")":
        if pos + 2 == n or text[pos + 2] in _DELIM_SET:
            return pos + 2
        return _consume_glued_run(text, pos + 2)
    depth = 0
    if has_quotes is None:
        has_quotes = '"' in text or "'" in text
    if not has_quotes:
        for m in _PAREN_ONLY_RE.finditer(text, pos):
            p = m.start()
            if text[p] == "(":
                depth += 1
            else:
                depth -= 1
                if depth == 0:
                    return _consume_glued_run(text, p + 1)
        return n
    for m in _PAREN_OR_QUOTED_RE.finditer(text, pos):
        p = m.start()
        if m.end() - p > 1:
            continue
        ch = text[p]
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return _consume_glued_run(text, p + 1)
        else:
            return n
    return n


_NO_GLUE_PREV = ("assign", "separator", "key", "opaque_key")


def _tokens_with_spans(text):
    tokens = []
    starts = []
    ends = []
    tokens_append = tokens.append
    starts_append = starts.append
    ends_append = ends.append
    token_match = _TOKEN.match
    name_head_match = _NAME_HEAD.match
    assign_op_match = _ASSIGN_OP_RE.match
    simple_other_match = _SIMPLE_OTHER_RE.match
    instant_token_match = _INSTANT_TOKEN_RE.match
    space_set = _ASCII_SPACE_SET
    delim_set = _DELIM_SET
    key_sep_set = _KEY_SEP_SET
    text_find = text.find
    has_quotes = '"' in text or "'" in text
    pos = 0
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch == " ":
            pos += 1
            while pos < n and text[pos] == " ":
                pos += 1
            continue
        if ch in space_set:
            pos += 1
            while pos < n and text[pos] in space_set:
                pos += 1
            continue
        if ch == "," or ch == "/":
            tokens_append(("separator", ch))
            starts_append(pos)
            ends_append(pos + 1)
            pos += 1
            continue
        if ch == ":" or ch == "=":
            ma = assign_op_match(text, pos)
            op_end = ma.end()
            tokens_append(("assign", ma[0]))
            starts_append(pos)
            ends_append(op_end)
            pos = op_end
            continue
        if "0" <= ch <= "9":
            mi = instant_token_match(text, pos)
            if mi is not None:
                mend = mi.end()
                tokens_append(("instant", mi[0]))
                starts_append(pos)
                ends_append(mend)
                pos = mend
                continue
        if (ch == "+" or ch == "-") and (pos + 1 == n or text[pos + 1] in space_set):
            tokens_append(("other", ch))
            starts_append(pos)
            ends_append(pos + 1)
            pos += 1
            continue
        if ch == ">":
            if pos + 1 == n or text[pos + 1] in key_sep_set:
                tokens_append(("other", ">"))
                starts_append(pos)
                ends_append(pos + 1)
                pos += 1
                continue
            if text[pos + 1] in ('"', "'"):
                end = _consume_glued_run(text, pos + 1)
                tokens_append(("unknown", text[pos:end]))
                starts_append(pos)
                ends_append(end)
                pos = end
                continue
        if ch == "<":
            if pos + 1 == n or text[pos + 1] in key_sep_set:
                tokens_append(("other", "<"))
                starts_append(pos)
                ends_append(pos + 1)
                pos += 1
                continue
            c1 = text[pos + 1]
            if (c1 == "+" or c1 == "-") and (pos + 2 == n or text[pos + 2] in space_set):
                tokens_append(("other", text[pos:pos + 2]))
                starts_append(pos)
                ends_append(pos + 2)
                pos += 2
                continue
            mo = simple_other_match(text, pos)
            if mo is not None:
                mend = mo.end()
                colon_ok = mend == n or text[mend] != ":" or (mend + 1 == n or not ("0" <= text[mend + 1] <= "9"))
                if colon_ok:
                    raw_lt = mo[0]
                    if "a" <= c1 <= "z" or "A" <= c1 <= "Z" or c1 == "_":
                        gt = raw_lt.find(">")
                        if (
                            gt == -1
                            or gt + 1 == len(raw_lt)
                            or "a" <= raw_lt[gt + 1] <= "z"
                            or "A" <= raw_lt[gt + 1] <= "Z"
                        ):
                            tokens_append(("other", raw_lt))
                            starts_append(pos)
                            ends_append(mend)
                            pos = mend
                            continue
                    elif ">" not in raw_lt:
                        tokens_append(("other", raw_lt))
                        starts_append(pos)
                        ends_append(mend)
                        pos = mend
                        continue
        if ch == '"' or ch == "'":
            q_end = text_find(ch, pos + 1)
            if q_end != -1:
                if text_find("\\", pos + 1, q_end) == -1:
                    end, closed = q_end + 1, True
                else:
                    end, closed = _skip_quoted_checked(text, pos)
            else:
                end, closed = n, False
            if not closed:
                prev_ok = (
                    pos == 0
                    or text[pos - 1] in delim_set
                    or (
                        bool(tokens)
                        and tokens[-1][0] == "word"
                        and tokens[-1][1].lower() in _LABELS
                        and not (len(tokens) >= 2 and tokens[-2][0] in ("key", "opaque_key", "assign"))
                    )
                )
                if not prev_ok and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                    tokens_append(("unknown", text[start:n]))
                    starts_append(start)
                    ends_append(n)
                else:
                    tokens_append(("unclosed", text[pos:n]))
                    starts_append(pos)
                    ends_append(n)
                pos = n
                continue
            is_key = False
            if end < n:
                ch_after = text[end]
                if ch_after == ":" or ch_after == "=":
                    is_key = True
                elif ch_after in space_set:
                    k_ws = end + 1
                    while k_ws < n and text[k_ws] in space_set:
                        k_ws += 1
                    if k_ws < n and (text[k_ws] == ":" or text[k_ws] == "="):
                        is_key = True
            if is_key:
                ma = assign_op_match(text, end)
                op_end = ma.end()
                glued_left = pos > 0 and text[pos - 1] not in key_sep_set
                valid_op = ma[0].strip() in (":", "=")
                if glued_left:
                    start = pos
                    if tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                        tokens.pop()
                        start = starts.pop()
                        ends.pop()
                    tokens_append(("opaque_key", text[start:op_end]))
                    starts_append(start)
                    ends_append(op_end)
                elif not valid_op:
                    tokens_append(("opaque_key", text[pos:op_end]))
                    starts_append(pos)
                    ends_append(op_end)
                else:
                    tokens_append(("key", _unquote(text[pos:end])))
                    starts_append(pos)
                    ends_append(op_end)
                pos = op_end
                continue
            prev_ok = (
                pos == 0
                or text[pos - 1] in delim_set
                or (
                    bool(tokens)
                    and tokens[-1][0] == "word"
                    and tokens[-1][1].lower() in _LABELS
                    and not (len(tokens) >= 2 and tokens[-2][0] in ("key", "opaque_key", "assign"))
                )
            )
            next_ok = end == n or text[end] in delim_set
            if not prev_ok or not next_ok:
                start = pos
                if not prev_ok and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                end = _consume_glued_run(text, end)
                tokens_append(("unknown", text[start:end]))
                starts_append(start)
                ends_append(end)
                pos = end
            else:
                tokens_append(("quoted", text[pos:end]))
                starts_append(pos)
                ends_append(end)
                pos = end
            continue
        if "a" <= ch <= "z" or "A" <= ch <= "Z" or ch == "_":
            mw = name_head_match(text, pos)
            wend = mw.end()
            if wend == n or text[wend] in ",/":
                tokens_append(("word", text[pos:wend]))
                starts_append(pos)
                ends_append(wend)
                pos = wend
                continue
            ch_after = text[wend]
            if ch_after in _ASCII_SPACE:
                word = text[pos:wend]
                if wend - pos > 3 or word.upper() not in ("UTC", "GMT", "UT", "Z"):
                    k_ws = wend + 1
                    while k_ws < n and text[k_ws] in _ASCII_SPACE:
                        k_ws += 1
                    if k_ws == n or text[k_ws] not in ":=":
                        tokens_append(("word", word))
                        starts_append(pos)
                        ends_append(wend)
                        pos = wend
                        continue
                    ma = assign_op_match(text, wend)
                    op_end = ma.end()
                    glued_left = pos > 0 and not _is_key_sep(text[pos - 1])
                    valid_op = ma[0].strip() in (":", "=")
                    if glued_left:
                        start = pos
                        if tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                            tokens.pop()
                            start = starts.pop()
                            ends.pop()
                        tokens_append(("opaque_key", text[start:op_end]))
                        starts_append(start)
                        ends_append(op_end)
                    elif not valid_op:
                        tokens_append(("opaque_key", text[pos:op_end]))
                        starts_append(pos)
                        ends_append(op_end)
                    else:
                        tokens_append(("key", word))
                        starts_append(pos)
                        ends_append(op_end)
                    pos = op_end
                    continue
            elif ch_after in ":=":
                word = text[pos:wend]
                if ch_after == "=" or word.isalpha():
                    ma = assign_op_match(text, wend)
                    op_end = ma.end()
                    glued_left = pos > 0 and not _is_key_sep(text[pos - 1])
                    valid_op = ma[0].strip() in (":", "=")
                    if glued_left:
                        start = pos
                        if tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                            tokens.pop()
                            start = starts.pop()
                            ends.pop()
                        tokens_append(("opaque_key", text[start:op_end]))
                        starts_append(start)
                        ends_append(op_end)
                    elif not valid_op:
                        tokens_append(("opaque_key", text[pos:op_end]))
                        starts_append(pos)
                        ends_append(op_end)
                    else:
                        tokens_append(("key", word))
                        starts_append(pos)
                        ends_append(op_end)
                    pos = op_end
                    continue
            elif ch_after == ">" and (wend + 1 == n or text[wend + 1] in _ASCII_SPACE or text[wend + 1] in ",/"):
                tokens_append(("other", text[pos:wend + 1]))
                starts_append(pos)
                ends_append(wend + 1)
                pos = wend + 1
                continue
        if ord(ch) >= 128 and ch not in _ZSPACE_NON_ASCII_SET and ch not in _SIGN_ALL_SET:
            mo = simple_other_match(text, pos)
            mend = mo.end()
            tokens_append(("other", mo[0]))
            starts_append(pos)
            ends_append(mend)
            pos = mend
            continue
        if ch in "{[":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            # An object or array is one value. Claims inside an unsupported
            # value or glued structure cannot spill into the surrounding receipt.
            try:
                value, end = _JSON.raw_decode(text, pos)
            except (ValueError, RecursionError):
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                tokens_append(("unknown", text[start:]))
                starts_append(start)
                ends_append(n)
                break
            glued_right = end < len(text) and not _is_delim(text[end])
            if glued_left or glued_right:
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                end = _consume_glued_run(text, end)
                tokens_append(("unknown", text[start:end]))
                starts_append(start)
                ends_append(end)
            else:
                kind = "object" if text[pos] == "{" else "array"
                tokens_append((kind, value))
                starts_append(pos)
                ends_append(end)
            pos = end
        elif ch == "(":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            ann = None if glued_left else _PAREN_ANNOTATION.match(text, pos)
            if ann:
                tokens_append(("annotation", ann[0]))
                starts_append(pos)
                ends_append(ann.end())
                pos = ann.end()
            else:
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                end = _consume_paren_group(text, pos, has_quotes=has_quotes)
                tokens_append(("unknown", text[start:end]))
                starts_append(start)
                ends_append(end)
                pos = end
        else:
            match = token_match(text, pos)
            kind, raw = match.lastgroup, match[0]
            if kind == "key":
                glued_left = pos > 0 and not _is_key_sep(text[pos - 1])
                valid_op = match["key_op"].strip() in (":", "=")
                if glued_left:
                    start = pos
                    if tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                        tokens.pop()
                        start = starts.pop()
                        ends.pop()
                    tokens_append(("opaque_key", text[start:match.end()]))
                    starts_append(start)
                    ends_append(match.end())
                elif not valid_op:
                    tokens_append(("opaque_key", raw))
                    starts_append(pos)
                    ends_append(match.end())
                else:
                    tokens_append(("key", _unquote(match["key_name"])))
                    starts_append(pos)
                    ends_append(match.end())
                pos = match.end()
            elif kind == "quoted":
                end = match.end()
                prev_ok = (
                    pos == 0
                    or _is_delim(text[pos - 1])
                    or (
                        bool(tokens)
                        and tokens[-1][0] == "word"
                        and tokens[-1][1].lower() in _LABELS
                        and not (len(tokens) >= 2 and tokens[-2][0] in ("key", "opaque_key", "assign"))
                    )
                )
                next_ok = end == len(text) or _is_delim(text[end])
                if not prev_ok or not next_ok:
                    start = pos
                    if not prev_ok and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                        tokens.pop()
                        start = starts.pop()
                        ends.pop()
                    end = _consume_glued_run(text, end)
                    tokens_append(("unknown", text[start:end]))
                    starts_append(start)
                    ends_append(end)
                    pos = end
                else:
                    tokens_append((kind, raw))
                    starts_append(pos)
                    ends_append(end)
                    pos = end
            elif kind == "unclosed":
                prev_ok = (
                    pos == 0
                    or _is_delim(text[pos - 1])
                    or (
                        bool(tokens)
                        and tokens[-1][0] == "word"
                        and tokens[-1][1].lower() in _LABELS
                        and not (len(tokens) >= 2 and tokens[-2][0] in ("key", "opaque_key", "assign"))
                    )
                )
                if not prev_ok and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                    ends.pop()
                    tokens_append(("unknown", text[start:match.end()]))
                    starts_append(start)
                    ends_append(match.end())
                else:
                    tokens_append(("unclosed", raw))
                    starts_append(pos)
                    ends_append(match.end())
                pos = match.end()
            elif kind != "space":
                tokens_append((kind, raw))
                starts_append(pos)
                ends_append(match.end())
                pos = match.end()
            else:
                pos = match.end()
    return tokens, starts, ends


def _tokens_with_starts(text):
    tokens, starts, _ = _tokens_with_spans(text)
    return tokens, starts


def _tokens(text):
    return _tokens_with_spans(text)[0]


_FULL_QUOTED_RE = re.compile(_QUOTED, re.ASCII)


def _is_full_quoted(text):
    if len(text) < 2:
        return False
    q = text[0]
    if (q != '"' and q != "'") or text[-1] != q:
        return False
    if "\\" not in text:
        return text.find(q, 1) == len(text) - 1
    return _FULL_QUOTED_RE.fullmatch(text) is not None


def _unquote(text):
    text = text.strip()
    return text[1:-1].strip() if _is_full_quoted(text) else text


def _strip_quotes(text):
    text = text.strip()
    while _is_full_quoted(text):
        text = text[1:-1].strip()
    return text


def _offset(zone):
    text = zone.upper().removeprefix("UTC").strip().replace("−", "-")
    if text in ("", "Z"):
        return timedelta()
    digits = text[1:].replace(":", "")
    hours, minutes = int(digits[:2]), int(digits[2:] or 0)
    if hours > 23 or minutes > 59:
        return None
    value = timedelta(hours=hours, minutes=minutes)
    return value if text[0] == "+" else -value


def _utc(match, offset):
    clock = match["clock"]
    digits = clock.replace(":", "")
    fraction = match["fraction"] or ""
    if digits.startswith("24"):
        if any(ch != "0" for ch in digits[2:]) or int(fraction or "0"):
            raise ValueError("hour 24 must be exact midnight")
        utc = datetime.combine(date.fromisoformat(match["date"]), dt_time(0, 0), tzinfo=timezone.utc)
        utc += timedelta(days=1) - offset
        return utc.isoformat(timespec="seconds")[:-6] + "Z"
    local = datetime.fromisoformat(match["date"] + "T" + clock)
    unit = {2: 3600, 4: 60, 6: 1}[len(digits)]
    seconds, remainder = divmod(int(fraction or "0") * unit, 10 ** len(fraction))
    local += timedelta(seconds=seconds)
    utc = local.replace(tzinfo=timezone(offset)).astimezone(timezone.utc)
    suffix = str(remainder).zfill(len(fraction)).rstrip("0") if remainder else ""
    return utc.isoformat(timespec="seconds")[:-6] + ("." + suffix if suffix else "") + "Z"


def _match_trailing_annotation(text, end):
    """Match `_ANNOTATION` at the right edge `text[:end]` in O(token_len) without scanning from index 0."""
    if end <= 0:
        return None
    if text[end - 1] == ")":
        lp = text.rfind("(", 0, end - 1)
        if lp <= 0:
            return None
        ws = lp
        while ws > 0 and text[ws - 1] in _ASCII_SPACE:
            ws -= 1
        if ws == lp:
            return None
        return _ANNOTATION.match(text, ws, end)
    t1 = end
    while t1 > 0 and text[t1 - 1] not in _ASCII_SPACE:
        t1 -= 1
    ws1 = t1
    while ws1 > 0 and text[ws1 - 1] in _ASCII_SPACE:
        ws1 -= 1
    if ws1 == t1:
        return None
    t0 = ws1
    while t0 > 0 and text[t0 - 1] not in _ASCII_SPACE:
        t0 -= 1
    if ws1 - t0 == 3 and text[t0:ws1].upper() == "UTC":
        ws0 = t0
        while ws0 > 0 and text[ws0 - 1] in _ASCII_SPACE:
            ws0 -= 1
        if ws0 < t0:
            m0 = _ANNOTATION.match(text, ws0, end)
            if m0:
                return m0
    return _ANNOTATION.match(text, ws1, end)


def _clock(text):
    """Return normalized assertions and intrinsic invalidity, or None for unknown syntax."""
    annotations = set()
    annotation_count = 0
    saw_bare_utc_z = False
    labeled = False
    while True:
        text = text.strip()
        while text and text[0] in ("'", '"') and _is_full_quoted(text):
            text = _unquote(text)
        if not text:
            return None if annotations else (set(), True)
        label = _CLOCK_LABEL.match(text)
        if label and not labeled:
            labeled = True
            text = text[label.end():].strip()
            continue
        end = len(text)
        stripped = []
        unquoted_next = False
        while end > 0:
            while end > 0 and text[end - 1].isspace():
                end -= 1
            if end == 0:
                break
            if text[0] in ("'", '"') and text[end - 1] == text[0] and _is_full_quoted(text[:end]):
                for _, g1, g2 in stripped:
                    if g2 and g2.upper() in ("UTC", "Z"):
                        saw_bare_utc_z = True
                    annotations.add(_offset(g1 or g2))
                    annotation_count += 1
                text = _unquote(text[:end])
                unquoted_next = True
                break
            extra = _match_trailing_annotation(text, end)
            if not extra:
                break
            prefix_end = extra.start()
            if (
                extra[2]
                and not _UTC_OFFSET.fullmatch(extra[2])
                and _BARE_UTC_Z_END.search(text, max(0, prefix_end - 3), prefix_end)
            ):
                return None
            stripped.append((end, extra[1], extra[2]))
            end = prefix_end
        if unquoted_next:
            continue
        match = None
        if stripped:
            last_end = stripped[-1][0]
            match = _INSTANT.fullmatch(text, 0, last_end)
            if match:
                stripped.pop()
        if match is None and end > 0:
            match = _INSTANT.fullmatch(text, 0, end)
        for _, g1, g2 in stripped:
            if g2 and g2.upper() in ("UTC", "Z"):
                saw_bare_utc_z = True
            annotations.add(_offset(g1 or g2))
            annotation_count += 1
        if match:
            break
        return None if (annotations or end > 0) else (set(), True)
    offsets = {_offset(match["zone"])} if match["zone"] else annotations
    try:
        zones = offsets | annotations
        if saw_bare_utc_z and (match["zone"] is not None or annotation_count > 1):
            return None
        instants = {_utc(match, offset) for offset in offsets if offset is not None}
        return instants, None in zones or len(zones) != 1
    except (ValueError, OverflowError):
        return set(), True


_IANA_AREAS = frozenset({
    "africa", "america", "antarctica", "arctic", "asia", "atlantic",
    "australia", "brazil", "canada", "chile", "etc", "europe",
    "indian", "mexico", "pacific", "systemv", "us",
})
_ZONE_META_KEYS = frozenset({"tz", "timezone", "ut"})
_XML_UNSIGNED_CLOCK_ATTR_NAMES = frozenset({
    "tz", "timezone", "time_zone", "time-zone", "zone",
    "offset", "utc_offset", "utc-offset", "tz_offset", "tz-offset",
    "utc", "gmt", "ut", "val", "value", "v",
})
_UPPER_TZ_ABBREV = re.compile(r"^[A-Z]{2,4}T$", re.ASCII)
_POSIX_TZ = re.compile(
    rf"^(?:(?i:UTC|GMT|UT|Z|{_ZONE_ABBREV_ALT})|[A-Z]{{2,4}}T)"
    rf"(?:{_SIGN}?\d+(?::\d+){{0,2}})"
    rf"(?:(?i:[A-Z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?$",
    re.ASCII,
)
_POSIX_RULE = rf"(?:M\d{{1,2}}\.\d\.\d|J?\d{{1,3}})(?:/{_SIGN}?\d+(?::\d+){{0,2}})?"
_POSIX_TZ_RULED = re.compile(
    rf"^(?:(?:(?i:UTC|GMT|UT|Z|{_ZONE_ABBREV_ALT})|[A-Z]{{2,4}}T){_SIGN}?\d+(?::\d+){{0,2}}"
    rf"(?:(?i:[A-Z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?"
    rf"|<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>{_SIGN}?\d+(?::\d+){{0,2}}"
    rf"(?:(?:<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>|[A-Za-z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?)"
    rf"(?:,{_POSIX_RULE}){{1,2}}$",
    re.ASCII,
)
_POSIX_ANGLE_TZ_BODY_RE = re.compile(_POSIX_ANGLE_TZ_BODY, re.I | re.ASCII)
_COMPOUND_NAME_RE = re.compile(_COMPOUND_NAME, re.I | re.ASCII)
_BAD_ZONE_RE = re.compile(_BAD_ZONE, re.I | re.ASCII)
_XML_META_TAG_OPEN = re.compile(
    r"^<\s*(?:[A-Za-z_][A-Za-z0-9_-]*:)?(tz|timezone|ut)(?:\s[^<>]*)?>",
    re.I | re.ASCII,
)
_XML_SIMPLE_TAG_RE = re.compile(
    r"<\s*(?:(/)\s*)?((?:[A-Za-z_][A-Za-z0-9_-]*:)?[A-Za-z_][A-Za-z0-9_-]*)\s*(?:(/)\s*)?>",
    re.ASCII,
)
_XML_TAG_NAME_RE = re.compile(
    r"(?:[A-Za-z_][A-Za-z0-9_-]*:)?[A-Za-z_][A-Za-z0-9_-]*",
    re.ASCII,
)
_ANGLE_OR_QUOTE_RE = re.compile(r"""['"<>]""", re.ASCII)
_ANGLE_ONLY_RE = re.compile(r"[<>]", re.ASCII)
_XML_ATTR_RE = re.compile(
    rf"""(?<![A-Za-z0-9_:-])(?P<name>[A-Za-z_][A-Za-z0-9_:-]*)(?>{_ZSPACE}*)[=:](?>{_ZSPACE}*)(?P<val>{_QUOTED}|[^\s"'=<>`]+)""",
    re.ASCII,
)
_ZONE_LIKE_OTHER = re.compile(
    rf"^{_ZSPACE}*+{_GLUED_EMPTY_PUNCT}*(?:{_SIGN_UNAMBIG}|{_DASH_BEFORE_DIGIT}\d|{_POSIX_ANGLE_TZ_BODY}"
    rf"|(?:UTC|GMT|Z|{_ZONE_ABBREV_ALT})(?![A-Za-z_])"
    rf"|UT(?={_ZSPACE}*{_SIGN}|\d)"
    rf"|(?:tz|timezone)(?={_ZSPACE}*{_SIGN}{_ZSPACE}*\d)"
    rf"|(?-i:[A-Z]{{2,4}}T)(?={_ZSPACE}*{_SIGN}|\d|$))",
    re.I | re.ASCII,
)


def _strip_trailing_assign_ops(s):
    """Strip trailing `(?:_ZSPACE*[:=])+` in O(len(s)) via a single right-to-left scan."""
    i = len(s)
    zspace = _ZSPACE_SET
    while i > 0:
        j = i - 1
        ch = s[j]
        if ch != ":" and ch != "=":
            break
        j -= 1
        while j >= 0 and s[j] in zspace:
            j -= 1
        i = j + 1
    return s[:i]
_CLOCK_WORD = re.compile(r"\b(?:received|at)\b", re.I | re.ASCII)
_LABEL_WORD = re.compile(r"\b(?:channel|source_channel|source|received|at)\b", re.I | re.ASCII)
_CLOCKS_ONLY_EMPTY_RE = re.compile(r"""[\s,/'"]*""", re.ASCII)
_IANA_OFFSET_STEM = re.compile(rf"(?:{_SIGN}|\.|[A-Za-z_])\d+$", re.ASCII)
_IANA_OFFSET_DIGITS = re.compile(
    rf"^{_ZSPACE_NON_ASCII}*\d+(?:{_ZSPACE_NON_ASCII}*:{_ZSPACE_NON_ASCII}*\d+)*",
    re.I | re.ASCII,
)
_ANGLE_REST_DIGITS = re.compile(rf"{_SIGN}?\d+(?::\d+)*", re.ASCII)
_NAME_HEAD = re.compile(_NAME, re.I | re.ASCII)
_COMPOUND_PART = re.compile(
    rf"(?P<dot>[.-])(?P<seg>[a-z_0-9]+)|\[\s*(?P<sub>\d+|{_NAME}(?:[.-][a-z_0-9]+)*|{_QUOTED})\s*\]",
    re.I | re.ASCII,
)


def _is_tz_abbrev(raw):
    if len(raw) < 2:
        return False
    upper = raw.upper()
    if upper in _ZONE_ABBREVS:
        return True
    if not raw.isalpha() and _POSIX_TZ.match(raw):
        return True
    return (
        3 <= len(raw) <= 5
        and raw[-1] == "T"
        and bool(_UPPER_TZ_ABBREV.match(raw))
        and raw.lower() not in _LABELS
        and raw.lower() != "via"
    )


def _is_zone_base_stem(stem, vocabulary_lower=frozenset()):
    low = stem.lower()
    if low in _LABELS or low in vocabulary_lower:
        return False
    return stem.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(stem)


def _zone_key_takes_digit_tail(raw):
    s = _zstrip(_fold_fullwidth_ascii(raw))
    return bool(s) and ((s[-1].isascii() and s[-1].isdigit()) or bool(_POSIX_TZ.match(s)))


def _parse_compound_zone_name(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Classify compound `word`/`key`: return `'zone'`, `'meta'`, or `None`."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return None
    if "." not in raw and "-" not in raw and "[" not in raw:
        return None
    if _memo is not None:
        mkey = ("pc", raw)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    head = _NAME_HEAD.match(raw)
    if not head or head.end() == len(raw):
        if _memo is not None:
            _memo[("pc", raw)] = None
        return None
    head_str = head.group(0)
    head_lower = head_str.lower()
    is_meta_head = head_lower in _ZONE_META_KEYS and head_lower not in vocabulary_lower
    is_zone_head = not is_meta_head and _is_zone_base_stem(head_str, vocabulary_lower)
    if not (is_zone_head or is_meta_head):
        # Allow arbitrary dotted/indexed prefix ending in a meta-zone key (e.g. `user.tz`, `a.b.tz[0]`, `user["tz"]`),
        # returning `"meta"` (never `"zone"`) so only explicit assignment to a zone/offset value triggers refusal.
        pos = head.end()
        n = len(raw)
        saw_meta_seg = False
        while pos < n:
            m = _COMPOUND_PART.match(raw, pos)
            if not m:
                if _memo is not None and _memo.get("_da", 0) == da0:
                    _memo[("pc", raw)] = None
                return None
            dot = m.group("dot")
            if dot is not None:
                seg = m.group("seg")
                seg_lower = seg.lower()
                if seg_lower in _ZONE_META_KEYS and seg_lower not in vocabulary_lower:
                    saw_meta_seg = True
                elif saw_meta_seg:
                    if not (
                        (seg.isascii() and seg.isdigit())
                        or _is_zone_base_stem(seg, vocabulary_lower)
                    ):
                        if _memo is not None and _memo.get("_da", 0) == da0:
                            _memo[("pc", raw)] = None
                        return None
            else:
                sub = m.group("sub")
                is_quoted_sub = _is_full_quoted(sub)
                sub_unq = _fold_fullwidth_ascii(_strip_quotes(sub)).strip(_ZSPACE_CHARS) if is_quoted_sub else sub
                sub_lower = sub_unq.lower()
                if sub_lower in _ZONE_META_KEYS and sub_lower not in vocabulary_lower:
                    saw_meta_seg = True
                elif saw_meta_seg:
                    if not (
                        (sub_unq.isascii() and sub_unq.isdigit())
                        or _is_empty_wrapper(sub_unq)
                        or _is_zone_text(sub, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                        or _is_unsigned_clock_text(sub, _memo=_memo)
                    ):
                        if _memo is not None and _memo.get("_da", 0) == da0:
                            _memo[("pc", raw)] = None
                        return None
            pos = m.end()
        res_m = "meta" if saw_meta_seg else None
        if _memo is not None and (res_m is not None or _memo.get("_da", 0) == da0):
            _memo[("pc", raw)] = res_m
        return res_m
    saw_explicit_zone = not is_meta_head
    pos = head.end()
    n = len(raw)
    saw_part = False
    res = None
    while pos < n:
        m = _COMPOUND_PART.match(raw, pos)
        if not m:
            if _memo is not None and _memo.get("_da", 0) == da0:
                _memo[("pc", raw)] = None
            return None
        saw_part = True
        dot = m.group("dot")
        if dot is not None:
            seg = m.group("seg")
            if _is_zone_base_stem(seg, vocabulary_lower):
                saw_explicit_zone = True
            elif seg.isascii() and seg.isdigit():
                if dot == "-" or len(seg) == 4:
                    saw_explicit_zone = True
            else:
                if _memo is not None and _memo.get("_da", 0) == da0:
                    _memo[("pc", raw)] = None
                return None
        else:
            sub = m.group("sub")
            if len(sub) <= 32:
                is_quoted_sub = _is_full_quoted(sub)
                sub_unq = _fold_fullwidth_ascii(_strip_quotes(sub)).strip(_ZSPACE_CHARS) if is_quoted_sub else sub
                sub_lower = sub_unq.lower()
                if len(sub_unq) == 4 and sub_unq.isascii() and sub_unq.isdigit():
                    saw_explicit_zone = True
                    pos = m.end()
                    continue
                if (sub_unq.isascii() and sub_unq.isdigit()) or _is_empty_wrapper(sub_unq):
                    pos = m.end()
                    continue
                if sub_lower in _ZONE_META_KEYS and sub_lower not in vocabulary_lower:
                    pos = m.end()
                    continue
            if _is_zone_text(sub, vocabulary_lower, _depth=_depth + 1, _memo=_memo) or _is_unsigned_clock_text(sub, _memo=_memo):
                saw_explicit_zone = True
            else:
                if _memo is not None and _memo.get("_da", 0) == da0:
                    _memo[("pc", raw)] = None
                return None
        pos = m.end()
    if saw_part:
        res = "zone" if saw_explicit_zone else "meta"
    if _memo is not None and (res is not None or _memo.get("_da", 0) == da0):
        _memo[("pc", raw)] = res
    return res


def _is_compound_zone_name(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Return True iff compound `word`/`key` (e.g. `UTC[\"-05:00\"]`, `tz[\"-05:00\"]`, `tz.UTC`, `tz-05`) has an explicit zone/offset claim."""
    return _parse_compound_zone_name(raw, vocabulary_lower, _depth=_depth, _memo=_memo) == "zone"


def _is_compound_meta_key(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Return True iff compound `key` (e.g. `tz.05`, `tz[0]`) is a meta-zone stem awaiting a zone/offset/digit-tail RHS."""
    return _parse_compound_zone_name(raw, vocabulary_lower, _depth=_depth, _memo=_memo) == "meta"


def _is_dangling_rhs(tokens, rhs_idx):
    """Return True when an explicit key/assign has no bindable value at `rhs_idx`."""
    return (
        rhs_idx >= len(tokens)
        or tokens[rhs_idx][0] in ("separator", "key", "opaque_key", "assign")
        or (rhs_idx + 1 < len(tokens) and tokens[rhs_idx + 1][0] == "assign")
    )


def _is_real_assignment(tokens, idx):
    """Return True only when `tokens[idx]` is followed by `assign` AND a bindable value token."""
    return (
        idx + 1 < len(tokens)
        and tokens[idx + 1][0] == "assign"
        and not _is_dangling_rhs(tokens, idx + 2)
    )


_OPEN_FOR_CLOSE = {")": "(", "]": "[", "}": "{"}


_FW_WRAPPER_TOKEN_RE = re.compile(
    r'"[^"\\]*(?:\\[\s\S][^"\\]*)*"|\'[^\'\\]*(?:\\[\s\S][^\'\\]*)*\'|[()\[\]{}"\']',
    re.ASCII,
)


def _compute_wrapper_spans(text, *, compute_empty_quotes=True):
    """Map matched `(`, `[`, `{` pairs and empty closed quote spans in a single O(n) pass."""
    if '"' not in text and "'" not in text:
        has_p = "(" in text
        has_b = "[" in text
        has_c = "{" in text
        if not has_p and not has_b and not has_c:
            return {}, {}, {}
        pairs = {}
        if has_p and not has_b and not has_c:
            st_p = []
            p_app = st_p.append
            p_pop = st_p.pop
            for m in _PAREN_ONLY_RE.finditer(text):
                pos = m.start()
                if text[pos] == "(":
                    p_app(pos)
                elif st_p:
                    pairs[p_pop()] = pos
            return pairs, {}, {}
        if has_b and not has_p and not has_c:
            st_b = []
            b_app = st_b.append
            b_pop = st_b.pop
            for m in _BRACKET_ONLY_RE.finditer(text):
                pos = m.start()
                if text[pos] == "[":
                    b_app(pos)
                elif st_b:
                    pairs[b_pop()] = pos
            return pairs, {}, {}
        st_p = []
        st_b = []
        st_c = []
        p_app, p_pop = st_p.append, st_p.pop
        b_app, b_pop = st_b.append, st_b.pop
        c_app, c_pop = st_c.append, st_c.pop
        for m in _WRAPPER_BRACKETS_RE.finditer(text):
            pos = m.start()
            ch = text[pos]
            if ch == "(":
                p_app(pos)
            elif ch == ")":
                if st_p:
                    pairs[p_pop()] = pos
            elif ch == "[":
                b_app(pos)
            elif ch == "]":
                if st_b:
                    pairs[b_pop()] = pos
            elif ch == "{":
                c_app(pos)
            elif st_c:
                pairs[c_pop()] = pos
        return pairs, {}, {}
    if not compute_empty_quotes and "(" not in text and "[" not in text and "{" not in text:
        return {}, {}, {}
    st_p = []
    st_b = []
    st_c = []
    p_app, p_pop = st_p.append, st_p.pop
    b_app, b_pop = st_b.append, st_b.pop
    c_app, c_pop = st_c.append, st_c.pop
    pairs = {}
    empty_q_end = {}
    empty_q_start = {}
    for m in _FW_WRAPPER_TOKEN_RE.finditer(text):
        pos = m.start()
        end = m.end()
        span_len = end - pos
        if span_len > 1:
            if compute_empty_quotes:
                if span_len == 2 or _is_empty_wrapper(text[pos + 1:end - 1]):
                    empty_q_end[pos] = end
                    empty_q_start[end - 1] = pos
            continue
        ch = text[pos]
        if ch == "(":
            p_app(pos)
        elif ch == ")":
            if st_p:
                pairs[p_pop()] = pos
        elif ch == "[":
            b_app(pos)
        elif ch == "]":
            if st_b:
                pairs[b_pop()] = pos
        elif ch == "{":
            c_app(pos)
        elif ch == "}":
            if st_c:
                pairs[c_pop()] = pos
        else:
            # Unclosed single/double quote consumes the remainder of `text`.
            break
    return pairs, empty_q_end, empty_q_start


def _get_wrapper_spans(text, _memo=None):
    """Return `_compute_wrapper_spans(text)`, memoizing strings >= 64 chars in per-call `_memo`."""
    if _memo is not None and len(text) >= 64:
        mkey = ("ws", text)
        cached = _memo.get(mkey)
        if cached is None:
            cached = _compute_wrapper_spans(text)
            _memo[mkey] = cached
        return cached
    return _compute_wrapper_spans(text)


def _compute_matching_closes(text, _memo=None):
    """Map each opener index `(`, `[`, `{` to its matching closer index in a single O(n) pass."""
    if _memo is not None and len(text) >= 64:
        return _get_wrapper_spans(text, _memo)[0]
    return _compute_wrapper_spans(text, compute_empty_quotes=False)[0]


_JSON_PRIM_CHARS = frozenset("-+.eEtruefalsn") | frozenset("01234") | frozenset("56789")
_JSON_STR_STOP_RE = re.compile(r'[\x00-\x1f"\\]')
_JSON_UHEX4_RE = re.compile(r"[0-9a-fA-F]{4}", re.ASCII)
_JSON_SIMPLE_ESCAPES = frozenset('"\\/bfnrt')
_JSON_NUM_RE = re.compile(r"-?(?:0|[1-9][0-9]*)(?:\.[0-9]+)?(?:[eE][+-]?[0-9]+)?", re.ASCII)
_JSON_NUM_START = frozenset("-") | frozenset("01234") | frozenset("56789")


def _skip_json_string_checked(text, pos, hi):
    """Scan a JSON double-quoted string in `text[pos:hi + 1]` per RFC 8259.

    Returns `(end_pos, -1)` on a valid closed string, or `(-1, fail_pos)` at the first
    unescaped control character (`ord(c) < 0x20`), invalid backslash escape, or unclosed quote.
    """
    end_limit = hi + 1
    p = pos + 1
    if p < end_limit and text[p] == '"':
        return p + 1, -1
    search = _JSON_STR_STOP_RE.search
    simple_esc = _JSON_SIMPLE_ESCAPES
    uhex_match = _JSON_UHEX4_RE.match
    while p < end_limit:
        m = search(text, p, end_limit)
        if m is None:
            return -1, pos
        idx = m.start()
        ch = text[idx]
        if ch == '"':
            return idx + 1, -1
        if ch == "\\":
            nxt = idx + 1
            if nxt >= end_limit:
                return -1, idx
            esc = text[nxt]
            if esc in simple_esc:
                p = nxt + 1
                continue
            if esc == "u" and nxt + 5 <= end_limit and uhex_match(text, nxt + 1) is not None:
                p = nxt + 5
                continue
            return -1, idx
        return -1, idx
    return -1, pos


def _fast_json_prefix_fail(text, lo, hi):
    """Iterative zero-recursion JSON structural pre-check for `text[lo:hi + 1]`.

    Returns the character index `p` of the first structural/lexical syntax error (avoiding O(N^2)
    `JSONDecodeError` line-counting overhead), or `-1` if valid and ready for exact `_JSON.raw_decode`.
    """
    json_space = _JSON_SPACE
    num_start = _JSON_NUM_START
    num_match = _JSON_NUM_RE.match
    max_int_digits = sys.get_int_max_str_digits()
    end_limit = hi + 1
    p = lo
    stack = []
    st_app = stack.append
    st_pop = stack.pop
    while True:
        while p <= hi and text[p] in json_space:
            p += 1
        if p > hi:
            return hi
        ch = text[p]
        if ch == "{":
            p += 1
            while p <= hi and text[p] in json_space:
                p += 1
            if p <= hi and text[p] == "}":
                p += 1
            else:
                if p > hi or text[p] != '"':
                    return p
                qend, qfail = _skip_json_string_checked(text, p, hi)
                if qfail >= 0 or qend > hi:
                    return qfail if qfail >= 0 else p
                p = qend
                while p <= hi and text[p] in json_space:
                    p += 1
                if p > hi or text[p] != ":":
                    return p
                p += 1
                st_app("{")
                continue
        elif ch == "[":
            p += 1
            while p <= hi and text[p] in json_space:
                p += 1
            if p <= hi and text[p] == "]":
                p += 1
            else:
                st_app("[")
                continue
        elif ch == '"':
            qend, qfail = _skip_json_string_checked(text, p, hi)
            if qfail >= 0:
                return qfail
            p = qend
        elif ch == "t":
            if text.startswith("true", p, end_limit):
                p += 4
            else:
                return p
        elif ch == "f":
            if text.startswith("false", p, end_limit):
                p += 5
            else:
                return p
        elif ch == "n":
            if text.startswith("null", p, end_limit):
                p += 4
            else:
                return p
        elif ch in num_start:
            mn = num_match(text, p, end_limit)
            if mn is None:
                return p
            n_end = mn.end()
            if max_int_digits > 0 and n_end - p > max_int_digits:
                num_slice = text[p:n_end]
                if "." not in num_slice and "e" not in num_slice and "E" not in num_slice:
                    digits_len = (n_end - p - 1) if ch == "-" else (n_end - p)
                    if digits_len > max_int_digits:
                        return p
            p = n_end
        else:
            return p
        while stack:
            while p <= hi and text[p] in json_space:
                p += 1
            if p > hi:
                return hi
            top = stack[-1]
            c2 = text[p]
            if top == "[":
                if c2 == ",":
                    p += 1
                    break
                if c2 == "]":
                    st_pop()
                    p += 1
                    continue
                return p
            if c2 == ",":
                p += 1
                while p <= hi and text[p] in json_space:
                    p += 1
                if p > hi or text[p] != '"':
                    return p
                qend, qfail = _skip_json_string_checked(text, p, hi)
                if qfail >= 0 or qend > hi:
                    return qfail if qfail >= 0 else p
                p = qend
                while p <= hi and text[p] in json_space:
                    p += 1
                if p > hi or text[p] != ":":
                    return p
                p += 1
                break
            if c2 == "}":
                st_pop()
                p += 1
                continue
            return p
        else:
            return -1 if p == end_limit else p


def _is_full_json_object_checked(text, lo, hi):
    """Return `(is_valid, fail_pos)` for whether `text[lo:hi + 1]` is a complete valid JSON object."""
    if text[lo] != "{" or text[hi] != "}":
        return False, -1
    fpos = _fast_json_prefix_fail(text, lo, hi)
    if fpos >= 0:
        return False, fpos
    try:
        _, end = _JSON.raw_decode(text, lo)
    except json.JSONDecodeError as exc:
        return False, exc.pos
    except (ValueError, RecursionError):
        return False, max(lo + 1, (lo + hi) // 2)
    return end == hi + 1, -1


def _is_full_json_value_checked(text, lo, hi):
    """Return `(is_valid, fail_pos)` for whether `text[lo:hi + 1]` is a complete valid JSON object or array."""
    if text[lo] == "{":
        return _is_full_json_object_checked(text, lo, hi)
    if text[lo] != "[" or text[hi] != "]":
        return False, -1
    fpos = _fast_json_prefix_fail(text, lo, hi)
    if fpos >= 0:
        return False, fpos
    try:
        _, end = _JSON.raw_decode(text, lo)
    except json.JSONDecodeError as exc:
        return False, exc.pos
    except (ValueError, RecursionError):
        return False, max(lo + 1, (lo + hi) // 2)
    return end == hi + 1, -1


def _is_full_json_object(text, lo, hi):
    """Return True iff `text[lo:hi + 1]` is a complete valid JSON object."""
    return _is_full_json_object_checked(text, lo, hi)[0]


_WRAPPER_NOISE_CHARS = _ZSPACE_CHARS + ".;!?)]}<>,/:="
_WRAPPER_TRAILING_NOISE = _ZSPACE_CHARS + ".;!?,/:=<>"
_WRAPPER_NOISE_SET = frozenset(_WRAPPER_NOISE_CHARS)
_WRAPPER_TRAILING_NOISE_SET = frozenset(_WRAPPER_TRAILING_NOISE)
_WRAPPER_START_SET = _WRAPPER_NOISE_SET | frozenset("([{\"'")
_EMPTY_WRAPPER_ASCII = _ZSPACE_ASCII_CHARS + "'\"()[]{}<>.;!?,/:="
_EMPTY_WRAPPER_ALL = _ZSPACE_CHARS + "'\"()[]{}<>.;!?,/:="
_EMPTY_WRAPPER_ALL_SET = frozenset(_EMPTY_WRAPPER_ALL)
_EMPTY_WRAPPER_SINGLE_SET = _EMPTY_WRAPPER_ALL_SET | frozenset(
    chr(cp) for cp, mapped in _FULLWIDTH_ASCII_TABLE.items()
    if (chr(mapped) if isinstance(mapped, int) else mapped) in _EMPTY_WRAPPER_ASCII
)
_EMPTY_WRAPPER_ASCII_SET = frozenset(_EMPTY_WRAPPER_ASCII)
_HAS_NONEMPTY_JSON_STR_RE = re.compile(
    r'"[\s()\[\]{}<>.;!?,/:=\']*+(?:\\[\s\S]|[^"\\\s()\[\]{}<>.;!?,/:=\'])[^"\\]*(?:\\[\s\S][^"\\]*)*"',
    re.ASCII,
)
_ZONE_SIGNAL_GLUED_CHARS = frozenset("0123456789+-/<\\tTzZgGmMwW\"'([{:=")
_INERT_GLUED_CHARS = frozenset(
    chr(c) for c in range(128) if chr(c) not in _ZSPACE_ASCII_CHARS and chr(c) not in _ZONE_SIGNAL_GLUED_CHARS
)
_SKIP_UNCLOSED_STARTERS = _WRAPPER_NOISE_SET | frozenset('\\(["\'{')
_NON_EMPTY_WRAPPER_RUN_RE = re.compile(rf"[^{_char_class_from_chars(_EMPTY_WRAPPER_ALL)}]+")
_NON_EMPTY_WRAPPER_ASCII_RUN_RE = re.compile(rf"[^{_char_class_from_chars(_EMPTY_WRAPPER_ASCII)}]+", re.ASCII)


def _build_non_empty_wrapper_runs(text, _memo=None):
    """Precompute sorted `(run_starts, run_ends)` of non-empty-wrapper runs in `text` in O(n)."""
    if _memo is not None and len(text) >= 64:
        mkey = ("ewr", text)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
    if text.isascii():
        folded = text
        rx = _NON_EMPTY_WRAPPER_ASCII_RUN_RE
    else:
        folded = _fold_fullwidth_ascii(text)
        rx = _NON_EMPTY_WRAPPER_RUN_RE
    run_starts = []
    run_ends = []
    rs_append = run_starts.append
    re_append = run_ends.append
    for m in rx.finditer(folded):
        rs_append(m.start())
        re_append(m.end())
    res = (run_starts, run_ends)
    if _memo is not None and len(text) >= 64:
        _memo[("ewr", text)] = res
    return res


def _is_empty_wrapper_span(run_starts, run_ends, a, b):
    """Return True in O(1)/O(log n) iff `text[a:b]` contains only empty-wrapper characters."""
    if a >= b or not run_starts:
        return True
    if len(run_starts) == 1:
        return run_ends[0] <= a or run_starts[0] >= b
    idx = bisect.bisect_right(run_ends, a)
    return idx >= len(run_starts) or run_starts[idx] >= b


def _peel_outer_wrappers(
    text, *, preserve_json_array=False, _memo=None, _lo_out=None, vocabulary_lower=frozenset()
):
    """Strip all consecutive full-span balanced `(...)`, `[...]`, and non-JSON `{...}` wrappers in O(n)."""
    lead_ws = len(text) - len(_zlstrip(text)) if _lo_out is not None else 0
    text = _zstrip(text)
    if (
        len(text) < 2
        or text[0] not in _WRAPPER_START_SET
        or text[-1] not in _WRAPPER_NOISE_SET
        or ("(" not in text and "[" not in text and "{" not in text)
    ):
        if _lo_out is not None:
            _lo_out.append(lead_ws)
        return text
    if _memo is not None and _lo_out is None:
        mkey = ("pow", preserve_json_array, text)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
    n_text = len(text)
    if text[0] == "{" and text[-1] == "}":
        k = 1
        while k < n_text - 1 and text[k] in _ASCII_SPACE:
            k += 1
        if k < n_text and (text[k] == '"' or text[k] == "}"):
            if _is_full_json_object_checked(text, 0, n_text - 1)[0]:
                if _memo is not None:
                    _memo[("pow", True, text)] = text
                    _memo[("pow", False, text)] = text
                if _lo_out is not None:
                    _lo_out.append(lead_ws)
                return text
    elif preserve_json_array and text[0] == "[" and text[-1] == "]":
        k = 1
        while k < n_text - 1 and text[k] in _ASCII_SPACE:
            k += 1
        if k < n_text and text[k] in _JSON_ARR_STARTERS:
            if _is_full_json_value_checked(text, 0, n_text - 1)[0]:
                if _memo is not None:
                    _memo[("pow", True, text)] = text
                if _lo_out is not None:
                    _lo_out.append(lead_ws)
                return text
    if _memo is not None and n_text >= 64:
        ws_key = ("ws", text)
        ws_cached = _memo.get(ws_key)
        if ws_cached is None:
            ws_cached = _compute_wrapper_spans(text)
            _memo[ws_key] = ws_cached
        pairs, empty_q_end, empty_q_start = ws_cached
    else:
        pairs, empty_q_end, empty_q_start = _get_wrapper_spans(text, _memo)
    if not pairs:
        if _memo is not None:
            _memo[("pow", True, text)] = text
            _memo[("pow", False, text)] = text
        if _lo_out is not None:
            _lo_out.append(lead_ws)
        return text
    open_for_close = None
    open_for_close_get = None
    has_angles = "<" in text and ">" in text
    angle_pairs = _compute_angle_closes(text) if has_angles else None
    angle_open_for_close = {c: o for o, c in angle_pairs.items()} if angle_pairs else None
    trans_end, trans_start = (
        _compute_transparent_xml_spans(text, vocabulary_lower, include_empty_meta=False, skip_quoted=True, _memo=_memo)
        if has_angles
        else (None, None)
    )
    pairs_get = pairs.get
    has_empty_q = bool(empty_q_end)
    empty_q_end_get = empty_q_end.get
    empty_q_start_get = empty_q_start.get
    noise_set = _WRAPPER_NOISE_SET
    tnoise_set = _WRAPPER_TRAILING_NOISE_SET
    ascii_space = _ASCII_SPACE
    json_arr_starters = _JSON_ARR_STARTERS
    has_dquote = '"' in text
    ew_runs = None
    lo, hi = 0, n_text - 1
    peeled_any = False
    json_fail_pos = -1
    touched_array_json = False
    while lo < hi:
        hit_json = False
        while lo < hi:
            while lo <= hi and text[lo] == " ":
                lo += 1
            while lo <= hi and text[hi] == " ":
                hi -= 1
            if lo >= hi:
                if (
                    lo == hi
                    and text[lo] in noise_set
                    and not (text[lo] == "<" and angle_pairs is not None and lo in angle_pairs)
                ):
                    lo += 1
                break
            close = pairs_get(lo)
            if close != hi:
                break
            ch_lo = text[lo]
            if ch_lo == "{":
                if not (lo < json_fail_pos <= hi):
                    k = lo + 1
                    while k < hi and text[k] in ascii_space:
                        k += 1
                    if k <= hi and ((has_dquote and text[k] == '"') or text[k] == "}"):
                        skip_j = False
                        if has_empty_q and text[k] == '"':
                            qe = empty_q_end_get(k)
                            if qe is not None:
                                q2 = qe
                                while q2 <= hi and text[q2] in ascii_space:
                                    q2 += 1
                                if q2 > hi or text[q2] != ":":
                                    skip_j = True
                        if not skip_j:
                            is_json, fpos = _is_full_json_object_checked(text, lo, hi)
                            if is_json:
                                hit_json = True
                                break
                            if fpos >= 0:
                                json_fail_pos = fpos
            elif preserve_json_array and ch_lo == "[":
                if not (lo < json_fail_pos <= hi):
                    k = lo + 1
                    while k < hi and text[k] in ascii_space:
                        k += 1
                    if k <= hi and text[k] in json_arr_starters:
                        touched_array_json = True
                        skip_j = False
                        if has_empty_q and text[k] == '"':
                            qe = empty_q_end_get(k)
                            if qe is not None:
                                q2 = qe
                                while q2 <= hi and text[q2] in ascii_space:
                                    q2 += 1
                                if q2 > hi or (text[q2] != "," and text[q2] != "]"):
                                    skip_j = True
                        if not skip_j:
                            is_json, fpos = _is_full_json_value_checked(text, lo, hi)
                            if is_json:
                                hit_json = True
                                break
                            if fpos >= 0:
                                json_fail_pos = fpos
            peeled_any = True
            lo += 1
            hi -= 1
        if hit_json or lo >= hi:
            break
        if open_for_close is None:
            open_for_close = {c: o for o, c in pairs.items()}
            open_for_close_get = open_for_close.get
        matched_full = False
        while lo <= hi:
            while lo <= hi and text[lo] in noise_set:
                if text[lo] == "<" and angle_pairs is not None and lo in angle_pairs:
                    break
                lo += 1
            while lo <= hi and (text[hi] in tnoise_set or (text[hi] in ")]}" and hi not in open_for_close)):
                if text[hi] == ">" and angle_open_for_close is not None and hi in angle_open_for_close:
                    break
                hi -= 1
            if lo >= hi:
                break
            if trans_end and lo in trans_end and trans_end[lo] <= hi + 1:
                lo = trans_end[lo]
                peeled_any = True
                continue
            if has_empty_q:
                qend = empty_q_end_get(lo)
                if qend is not None and qend <= hi:
                    lo = qend
                    continue
            close = pairs_get(lo)
            if close is not None:
                if close == hi:
                    matched_full = True
                    break
                if close < hi:
                    if close == lo + 1:
                        lo = close + 1
                        continue
                    ch_a = text[lo + 1]
                    ch_b = text[close - 1]
                    if not (
                        (ord(ch_a) < 128 and ch_a not in _EMPTY_WRAPPER_ASCII_SET)
                        or (ord(ch_b) < 128 and ch_b not in _EMPTY_WRAPPER_ASCII_SET)
                    ):
                        if ew_runs is None:
                            ew_runs = _build_non_empty_wrapper_runs(text, _memo)
                        if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], lo + 1, close):
                            lo = close + 1
                            continue
            if has_empty_q:
                qstart = empty_q_start_get(hi)
                if qstart is not None and qstart > lo:
                    hi = qstart - 1
                    continue
            if trans_start and hi in trans_start and trans_start[hi] >= lo:
                hi = trans_start[hi] - 1
                peeled_any = True
                continue
            op = open_for_close_get(hi)
            if op is not None and op > lo:
                if op + 1 == hi:
                    hi = op - 1
                    continue
                ch_a = text[op + 1]
                ch_b = text[hi - 1]
                if not (
                    (ord(ch_a) < 128 and ch_a not in _EMPTY_WRAPPER_ASCII_SET)
                    or (ord(ch_b) < 128 and ch_b not in _EMPTY_WRAPPER_ASCII_SET)
                ):
                    if ew_runs is None:
                        ew_runs = _build_non_empty_wrapper_runs(text, _memo)
                    if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], op + 1, hi):
                        hi = op - 1
                        continue
            break
        if lo >= hi or not matched_full:
            break
        ch_lo = text[lo]
        if ch_lo == "{":
            if not (lo < json_fail_pos <= hi):
                k = lo + 1
                while k < hi and text[k] in ascii_space:
                    k += 1
                if k <= hi and ((has_dquote and text[k] == '"') or text[k] == "}"):
                    skip_j = False
                    if has_empty_q and text[k] == '"':
                        qe = empty_q_end_get(k)
                        if qe is not None:
                            q2 = qe
                            while q2 <= hi and text[q2] in ascii_space:
                                q2 += 1
                            if q2 > hi or text[q2] != ":":
                                skip_j = True
                    if not skip_j:
                        is_json, fpos = _is_full_json_object_checked(text, lo, hi)
                        if is_json:
                            break
                        if fpos >= 0:
                            json_fail_pos = fpos
        elif preserve_json_array and ch_lo == "[":
            if not (lo < json_fail_pos <= hi):
                k = lo + 1
                while k < hi and text[k] in ascii_space:
                    k += 1
                if k <= hi and text[k] in json_arr_starters:
                    touched_array_json = True
                    skip_j = False
                    if has_empty_q and text[k] == '"':
                        qe = empty_q_end_get(k)
                        if qe is not None:
                            q2 = qe
                            while q2 <= hi and text[q2] in ascii_space:
                                q2 += 1
                            if q2 > hi or (text[q2] != "," and text[q2] != "]"):
                                skip_j = True
                    if not skip_j:
                        is_json, fpos = _is_full_json_value_checked(text, lo, hi)
                        if is_json:
                            break
                        if fpos >= 0:
                            json_fail_pos = fpos
        peeled_any = True
        lo += 1
        hi -= 1
    res = text[lo:hi + 1] if peeled_any else text
    if _lo_out is not None:
        _lo_out.append(lead_ws + (lo if peeled_any else 0))
    if _memo is not None:
        _memo[("pow", preserve_json_array, text)] = res
        if preserve_json_array and not touched_array_json:
            _memo[("pow", False, text)] = res
        elif not preserve_json_array and "[" not in text:
            _memo[("pow", True, text)] = res
    return res


def _peel_meta_wrappers(text, vocabulary_lower=frozenset(), *, _memo=None, _lo_out=None):
    """Peel consecutive leading `TZ`/`timezone`/zone-key + full-span/unclosed wrapper layers in a single O(n) pass."""
    n_text = len(text)
    if n_text < 4 or ("(" not in text and "[" not in text and "{" not in text):
        if _lo_out is not None:
            _lo_out.append(0)
        return text, False, False
    if text[0] == "{" and text[-1] == "}":
        k = 1
        while k < n_text - 1 and text[k] in _ASCII_SPACE:
            k += 1
        if k < n_text and (text[k] == '"' or text[k] == "}"):
            if _is_full_json_object_checked(text, 0, n_text - 1)[0]:
                if _lo_out is not None:
                    _lo_out.append(0)
                return text, False, False
    elif text[0] == "[" and text[-1] == "]":
        k = 1
        while k < n_text - 1 and text[k] in _ASCII_SPACE:
            k += 1
        if k < n_text and text[k] in _JSON_ARR_STARTERS:
            if _is_full_json_value_checked(text, 0, n_text - 1)[0]:
                if _lo_out is not None:
                    _lo_out.append(0)
                return text, False, False
    labels_or_vocab = _LABELS | vocabulary_lower
    meta_keys = _ZONE_META_KEYS
    name_match = _NAME_HEAD.match
    if text[0] not in _WRAPPER_START_SET:
        m0 = name_match(text, 0)
        if not m0:
            if _lo_out is not None:
                _lo_out.append(0)
            return text, False, False
        w0 = m0.group(0)
        w0_low = w0.lower()
        if not (
            (w0_low in meta_keys and w0_low not in vocabulary_lower)
            or (
                w0_low not in labels_or_vocab
                and (w0.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(w0))
            )
        ):
            if _lo_out is not None:
                _lo_out.append(0)
            return text, False, False
    pairs, empty_q_end, empty_q_start = _get_wrapper_spans(text, _memo)
    open_for_close = {c: o for o, c in pairs.items()}
    has_angles = "<" in text and ">" in text
    angle_pairs = _compute_angle_closes(text) if has_angles else None
    angle_open_for_close = {c: o for o, c in angle_pairs.items()} if angle_pairs else None
    trans_end, trans_start = (
        _compute_transparent_xml_spans(text, vocabulary_lower, include_empty_meta=False, skip_quoted=True, _memo=_memo)
        if has_angles
        else (None, None)
    )
    pairs_get = pairs.get
    open_for_close_get = open_for_close.get
    has_empty_q = bool(empty_q_end)
    empty_q_end_get = empty_q_end.get
    empty_q_start_get = empty_q_start.get
    noise_set = _WRAPPER_NOISE_SET
    tnoise_set = _WRAPPER_TRAILING_NOISE_SET
    zspace_set = _ZSPACE_SET
    ew_ascii = _EMPTY_WRAPPER_ASCII
    ew_runs = None
    lo, hi = 0, n_text - 1
    peeled_any = False
    need_meta_value = False
    saw_zone_key = False
    json_fail_pos = -1
    while lo < hi:
        while lo <= hi:
            while lo <= hi and text[lo] in noise_set:
                if text[lo] == "<" and angle_pairs is not None and lo in angle_pairs:
                    break
                lo += 1
            while lo <= hi and (text[hi] in tnoise_set or (text[hi] in ")]}" and hi not in open_for_close)):
                if text[hi] == ">" and angle_open_for_close is not None and hi in angle_open_for_close:
                    break
                hi -= 1
            if lo >= hi:
                break
            if trans_end and lo in trans_end and trans_end[lo] <= hi + 1:
                lo = trans_end[lo]
                continue
            if has_empty_q:
                qend = empty_q_end_get(lo)
                if qend is not None and qend <= hi:
                    lo = qend
                    continue
            close = pairs_get(lo)
            if close is not None:
                if close == hi:
                    break
                if close < hi:
                    p_chk = lo + 1
                    while p_chk < close and text[p_chk] == " ":
                        p_chk += 1
                    if p_chk >= close:
                        lo = close + 1
                        continue
                    ch_chk = text[p_chk]
                    if not (ord(ch_chk) < 128 and ch_chk not in ew_ascii):
                        if ew_runs is None:
                            ew_runs = _build_non_empty_wrapper_runs(text, _memo)
                        if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], lo + 1, close):
                            lo = close + 1
                            continue
            if has_empty_q:
                qstart = empty_q_start_get(hi)
                if qstart is not None and qstart > lo:
                    hi = qstart - 1
                    continue
            if trans_start and hi in trans_start and trans_start[hi] >= lo:
                hi = trans_start[hi] - 1
                continue
            op = open_for_close_get(hi)
            if op is not None and op > lo:
                p_chk = op + 1
                while p_chk < hi and text[p_chk] == " ":
                    p_chk += 1
                if p_chk >= hi:
                    hi = op - 1
                    continue
                ch_chk = text[p_chk]
                if not (ord(ch_chk) < 128 and ch_chk not in ew_ascii):
                    if ew_runs is None:
                        ew_runs = _build_non_empty_wrapper_runs(text, _memo)
                    if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], op + 1, hi):
                        hi = op - 1
                        continue
            break
        if lo >= hi:
            break
        if pairs_get(lo) == hi:
            if text[lo] in ("{", "["):
                if not (lo < json_fail_pos <= hi):
                    is_json, fpos = _is_full_json_value_checked(text, lo, hi)
                    if is_json:
                        break
                    if fpos >= 0:
                        json_fail_pos = fpos
            lo += 1
            hi -= 1
            continue
        word_end = None
        if text[lo] in ('"', "'"):
            qend, closed = _skip_quoted_checked(text, lo)
            if not closed or qend > hi:
                break
            word_raw = _clean_meta_key(text[lo:qend])
            word_end = qend
        else:
            m = name_match(text, lo, hi + 1)
            if not m:
                break
            word_raw = m.group(0)
            word_end = m.end()
        word_lower = word_raw.lower()
        is_meta_word = word_lower in meta_keys and word_lower not in vocabulary_lower
        is_zone_word = (
            not is_meta_word
            and word_lower not in labels_or_vocab
            and (word_raw.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(word_raw))
        )
        if not (is_meta_word or is_zone_word):
            break
        k = word_end
        saw_assign = False
        while k <= hi:
            ch_k = text[k]
            if trans_end and k in trans_end and trans_end[k] <= hi + 1:
                k = trans_end[k]
                continue
            if ch_k == ":" or ch_k == "=":
                saw_assign = True
                k += 1
                continue
            if ch_k in noise_set:
                k += 1
                continue
            if has_empty_q:
                qend = empty_q_end_get(k)
                if qend is not None and qend <= hi:
                    k = qend
                    continue
            close = pairs_get(k)
            if close is not None and close < hi:
                p_chk = k + 1
                while p_chk < close and text[p_chk] == " ":
                    p_chk += 1
                if p_chk >= close:
                    k = close + 1
                    continue
                ch_chk = text[p_chk]
                if not (ord(ch_chk) < 128 and ch_chk not in ew_ascii):
                    if ew_runs is None:
                        ew_runs = _build_non_empty_wrapper_runs(text, _memo)
                    if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], k + 1, close):
                        k = close + 1
                        continue
            break
        if k > hi or text[k] not in ("(", "[", "{"):
            break
        if is_zone_word and not saw_assign:
            break
        close = pairs_get(k)
        if close == hi:
            if text[k] in ("{", "["):
                if not (k < json_fail_pos <= hi):
                    is_json, fpos = _is_full_json_value_checked(text, k, hi)
                    if is_json:
                        break
                    if fpos >= 0:
                        json_fail_pos = fpos
            lo = k + 1
            hi -= 1
            peeled_any = True
            if is_meta_word:
                need_meta_value = True
            else:
                saw_zone_key = True
                need_meta_value = False
            continue
        if close is None:
            lo = k + 1
            peeled_any = True
            if is_meta_word:
                need_meta_value = True
            else:
                saw_zone_key = True
                need_meta_value = False
            continue
        break
    if _lo_out is not None:
        _lo_out.append(lo if peeled_any else 0)
    return (text[lo:hi + 1] if peeled_any else text), need_meta_value, saw_zone_key


def _decode_json_escaped_string(text, *, _full_checked=False):
    """If `text` is a single valid JSON double-quoted string containing `\\`, decode it once."""
    s = text if _full_checked else _zstrip(text)
    if len(s) >= 4 and s[0] == '"' and s[-1] == '"' and "\\" in s and (_full_checked or _is_full_quoted(s)):
        try:
            decoded = json.loads(s)
        except ValueError:
            return None
        if isinstance(decoded, str):
            return decoded
    return None


def _decode_json_escaped_body(text):
    """If `text` contains `\\` and is a valid JSON string interior (outer quotes already stripped), decode it."""
    if "\\" not in text or ('"' in text and '\\"' not in text):
        return None
    try:
        decoded = json.loads(f'"{text}"')
    except ValueError:
        return None
    return decoded if isinstance(decoded, str) else None


def _decode_key_raw(raw):
    """Decode a JSON-escaped `key` body whose outer double quotes were stripped during tokenization."""
    if "\\" in raw:
        decoded = _decode_json_escaped_body(raw)
        if decoded is not None:
            return decoded
    return raw


def _unquote_json(raw):
    """Peel outer quote layers one at a time, decoding JSON double- and single-quoted escapes before stripping quotes."""
    s = _zstrip(raw)
    while _is_full_quoted(s):
        if "\\" in s:
            decoded = (
                _decode_json_escaped_string(s, _full_checked=True)
                if s[0] == '"'
                else _decode_json_escaped_body(s[1:-1])
            )
            if decoded is not None:
                nxt = _zstrip(decoded)
                if len(nxt) < len(s):
                    s = nxt
                    continue
        nxt = _zstrip(s[1:-1])
        if len(nxt) < len(s):
            s = nxt
            continue
        break
    return s


def _peel_quotes_and_wrappers(
    text, *, preserve_json_array=False, _memo=None, _lo_out=None, vocabulary_lower=frozenset()
):
    """Iteratively peel one outer quote layer (decoding JSON escapes) or full-span balanced wrappers in O(n)."""
    if _memo is not None and _lo_out is None:
        mkey = ("pqw", preserve_json_array, text)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
    off = len(text) - len(_zlstrip(text)) if _lo_out is not None else 0
    exact = True
    inner = _zstrip(text)
    while inner:
        if _is_full_quoted(inner):
            if "\\" in inner:
                decoded = (
                    _decode_json_escaped_string(inner, _full_checked=True)
                    if inner[0] == '"'
                    else _decode_json_escaped_body(inner[1:-1])
                )
                if decoded is not None:
                    nxt = _zstrip(_fold_fullwidth_cached(decoded, _memo))
                    if len(nxt) < len(inner):
                        exact = False
                        inner = nxt
                        continue
            raw_unq = inner[1:-1]
            nxt = _zstrip(raw_unq)
            if len(nxt) < len(inner):
                if _lo_out is not None and exact:
                    off += 1 + (len(raw_unq) - len(_zlstrip(raw_unq)))
                inner = nxt
                continue
        sub_lo = [] if (_lo_out is not None and exact) else None
        raw_peeled = _peel_outer_wrappers(
            inner,
            preserve_json_array=preserve_json_array,
            _memo=_memo,
            _lo_out=sub_lo,
            vocabulary_lower=vocabulary_lower,
        )
        peeled = _zstrip(raw_peeled)
        if len(peeled) < len(inner):
            if sub_lo is not None:
                off += sub_lo[0] + (len(raw_peeled) - len(_zlstrip(raw_peeled)))
            inner = peeled
            continue
        break
    if _lo_out is not None:
        _lo_out.append(off)
    if _memo is not None:
        _memo[("pqw", preserve_json_array, text)] = inner
    return inner


def _is_empty_wrapper(text):
    if text.isascii():
        return not text.strip(_EMPTY_WRAPPER_ASCII)
    folded = _fold_fullwidth_ascii(text)
    if folded.isascii():
        return not folded.strip(_EMPTY_WRAPPER_ASCII)
    return not folded.strip(_EMPTY_WRAPPER_ALL)


def _is_empty_json_container(val):
    if not isinstance(val, list):
        return False
    stack = [val]
    while stack:
        cur = stack.pop()
        for elt in cur:
            if isinstance(elt, tuple) and len(elt) == 2:
                k, v = elt
                if not isinstance(k, str) or not _is_empty_wrapper(k):
                    return False
                if v is None:
                    continue
                if isinstance(v, list):
                    stack.append(v)
                elif isinstance(v, str):
                    if not _is_empty_wrapper(v):
                        return False
                else:
                    return False
            elif elt is None:
                continue
            elif isinstance(elt, list):
                stack.append(elt)
            elif isinstance(elt, str):
                if not _is_empty_wrapper(elt):
                    return False
            else:
                return False
    return True


def _precompute_json_tree_info(root):
    """Bottom-up O(N) pass computing `(empty_node_ids, wrapped_str_by_id)` for all list nodes in `root`."""
    order = []
    stack = [root]
    while stack:
        cur = stack.pop()
        if isinstance(cur, list):
            order.append(cur)
            if cur and isinstance(cur[0], tuple):
                for entry in cur:
                    if isinstance(entry, tuple) and len(entry) == 2 and isinstance(entry[1], list):
                        stack.append(entry[1])
            else:
                for elt in cur:
                    if isinstance(elt, list):
                        stack.append(elt)
    empty_ids = set()
    wrapped_str = {}
    for node in reversed(order):
        nid = id(node)
        if not node:
            empty_ids.add(nid)
            continue
        if isinstance(node[0], tuple):
            is_empty = True
            for entry in node:
                if not isinstance(entry, tuple) or len(entry) != 2:
                    is_empty = False
                    break
                k, v = entry
                if not isinstance(k, str) or not _is_empty_wrapper(k):
                    is_empty = False
                    break
                if v is None:
                    continue
                if isinstance(v, list):
                    if id(v) not in empty_ids:
                        is_empty = False
                        break
                elif isinstance(v, str):
                    if not _is_empty_wrapper(v):
                        is_empty = False
                        break
                else:
                    is_empty = False
                    break
            if is_empty:
                empty_ids.add(nid)
        else:
            non_empty_count = 0
            only_str = None
            can_wrap = True
            for elt in node:
                if elt is None:
                    continue
                if isinstance(elt, str):
                    if _is_empty_wrapper(elt):
                        continue
                    non_empty_count += 1
                    if non_empty_count == 1:
                        only_str = elt
                    else:
                        can_wrap = False
                        break
                elif isinstance(elt, list):
                    eid = id(elt)
                    if eid in empty_ids:
                        continue
                    non_empty_count += 1
                    if non_empty_count == 1 and eid in wrapped_str:
                        only_str = wrapped_str[eid]
                    else:
                        can_wrap = False
                        break
                else:
                    non_empty_count += 1
                    can_wrap = False
                    break
            if non_empty_count == 0:
                empty_ids.add(nid)
            elif non_empty_count == 1 and can_wrap and only_str is not None:
                wrapped_str[nid] = only_str
    return empty_ids, wrapped_str


def _is_empty_wrapper_token(tok, *, _memo=None):
    tk, tr = tok
    if tk == "other" or tk == "unknown":
        if len(tr) == 1:
            return tr in _EMPTY_WRAPPER_SINGLE_SET
        if tr.isascii():
            if not tr.strip(_EMPTY_WRAPPER_ASCII):
                return True
            s = tr
        else:
            s = _fold_fullwidth_cached(tr, _memo)
            if not (s.strip(_EMPTY_WRAPPER_ASCII) if s.isascii() else s.strip(_EMPTY_WRAPPER_ALL)):
                return True
        if len(s) >= 2 and (s[0] in _WRAPPER_START_SET or s[-1] in _WRAPPER_NOISE_SET) and (
            '"' in s or "\\" in s or "null" in s
        ):
            if s.isascii() and "\\" not in s and _NON_EMPTY_JSON_ASCII_RE.search(s) is not None:
                return False
            if s[0] in "([{" or s[-1] in ")]}":
                pairs = _compute_matching_closes(s)
                open_for_close = {c: o for o, c in pairs.items()}
                lo, hi = 0, len(s) - 1
                while lo <= hi:
                    if s[lo] in _WRAPPER_NOISE_SET or (s[lo] in "([{" and lo not in pairs):
                        lo += 1
                        continue
                    break
                while lo <= hi:
                    if s[hi] in _WRAPPER_TRAILING_NOISE_SET or (s[hi] in ")]}" and hi not in open_for_close):
                        hi -= 1
                        continue
                    break
                if lo > hi:
                    return True
                if lo > 0 or hi < len(s) - 1:
                    s = s[lo:hi + 1]
            inner = _peel_quotes_and_wrappers(s, preserve_json_array=True, _memo=_memo)
            if _is_empty_wrapper(inner):
                return True
            if inner.startswith(("{", "[")):
                if inner.isascii() and "\\" not in inner and _NON_EMPTY_JSON_ASCII_RE.search(inner) is not None:
                    return False
                try:
                    val, end = _JSON.raw_decode(inner, 0)
                except (ValueError, RecursionError):
                    return False
                return end == len(inner) and _is_empty_json_container(val)
        return False
    if tk == "quoted":
        if tr.isascii():
            if not tr.strip(_EMPTY_WRAPPER_ASCII):
                return True
            if "\\" not in tr and _NON_EMPTY_JSON_ASCII_RE.search(tr) is not None:
                return False
        else:
            s_q = _fold_fullwidth_cached(tr, _memo)
            if not (s_q.strip(_EMPTY_WRAPPER_ASCII) if s_q.isascii() else s_q.strip(_EMPTY_WRAPPER_ALL)):
                return True
        has_bs = "\\" in tr
        inner = _unquote_json(tr)
        if has_bs and _is_empty_wrapper(inner):
            return True
        if inner.startswith(("{", "[")):
            if inner.isascii() and "\\" not in inner and _NON_EMPTY_JSON_ASCII_RE.search(inner) is not None:
                return False
            try:
                val, end = _JSON.raw_decode(inner, 0)
            except (ValueError, RecursionError):
                return False
            return end == len(inner) and _is_empty_json_container(val)
        return False
    if tk == "array" or tk == "object":
        return _is_empty_json_container(tr)
    return False


def _extract_wrapped_array_from_text(tr, *, _memo=None):
    """If `tr` (after fullwidth folding & wrapper peeling) is a JSON array wrapping a single string, return it."""
    if not tr:
        return None
    s = tr if tr.isascii() else _fold_fullwidth_cached(tr, _memo)
    if "[" not in s or '"' not in s or _HAS_NONEMPTY_JSON_STR_RE.search(s) is None:
        return None
    inner = _peel_quotes_and_wrappers(s, preserve_json_array=True, _memo=_memo)
    if not inner.startswith("["):
        return None
    try:
        val, end = _JSON.raw_decode(inner, 0)
    except (ValueError, RecursionError):
        return None
    if end == len(inner) and isinstance(val, list):
        return _extract_wrapped_array_string(val)
    return None


_CMK_LEAD_STRIP_SET = frozenset("<([{>)]}.;!?")
_HAS_ZONE_SIGNAL_ASCII_RE = re.compile(r"[0-9+\-/\\tTzZgG]|[mM][sS][kK]|[wW][iI][bB]", re.ASCII)


def _clean_meta_key(raw, *, _memo=None):
    """Fold fullwidth/typographic wrappers, decode JSON escapes, peel quotes/wrappers, and strip `:`/`=` and opener/closer noise in O(n)."""
    if not raw or (raw.isascii() and raw.isalnum()):
        return raw
    if _memo is not None:
        mkey = ("cmk", raw)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
    s = _zstrip(raw) if raw.isascii() else _zstrip(_fold_fullwidth_cached(raw, _memo))
    if not s or (s.isascii() and s.isalnum()):
        if _memo is not None:
            _memo[("cmk", raw)] = s
        return s
    if "\\" in s and not _is_full_quoted(s):
        decoded_body = _decode_json_escaped_body(s)
        if decoded_body is not None:
            s = _zstrip(_fold_fullwidth_cached(decoded_body, _memo))
    if s and s.isascii() and "\\" not in s and s[0] not in ",/:=":
        # C-speed fast path: if leading wrappers/quotes/angles strip to a core containing no inner `([{`,
        # no trailing closer can match inside the core, so the cleaned key is the stripped core directly.
        ls = s.lstrip(_EMPTY_WRAPPER_ASCII)
        if not ls:
            if _memo is not None:
                _memo[("cmk", raw)] = ""
            return ""
        if len(ls) < len(s):
            core = ls.rstrip(_EMPTY_WRAPPER_ASCII)
            if "(" not in core and "[" not in core and "{" not in core:
                if _memo is not None:
                    _memo[("cmk", raw)] = core
                return core
    zspace_set = _ZSPACE_SET
    wrap_start = _WRAPPER_START_SET
    wrap_noise = _WRAPPER_NOISE_SET
    tnoise_set = _WRAPPER_TRAILING_NOISE_SET
    lead_strip = _CMK_LEAD_STRIP_SET
    while s and not (s.isascii() and s.isalnum()):
        if s[0] not in wrap_start and s[0] not in lead_strip and s[-1] not in ":=\"'":
            break
        n = len(s)
        has_wrap_or_q = (
            "(" in s or "[" in s or "{" in s or '"' in s or "'" in s
        )
        if has_wrap_or_q:
            pairs, empty_q_end, empty_q_start = _get_wrapper_spans(s, _memo)
            open_for_close = {c: o for o, c in pairs.items()} if pairs else {}
        else:
            pairs = {}
            empty_q_end = {}
            empty_q_start = {}
            open_for_close = {}
        pairs_get = pairs.get
        open_for_close_get = open_for_close.get
        has_empty_q = bool(empty_q_end)
        empty_q_end_get = empty_q_end.get
        empty_q_start_get = empty_q_start.get
        ew_runs = None
        has_bs = "\\" in s
        lo, hi = 0, n - 1
        had_wrap = False
        restarted = False
        while lo <= hi:
            while lo <= hi and s[lo] in zspace_set:
                lo += 1
            while lo <= hi and s[hi] in zspace_set:
                hi -= 1
            if lo > hi:
                break
            ch_hi = s[hi]
            if ch_hi == ":" or ch_hi == "=":
                hi -= 1
                continue
            ch_lo = s[lo]
            if ch_lo == ch_hi and (ch_lo == '"' or ch_lo == "'"):
                if lo < hi:
                    if not has_bs or s.find("\\", lo + 1, hi) == -1:
                        is_fq = s.find(ch_lo, lo + 1, hi) == -1
                    else:
                        qend, closed = _skip_quoted_checked(s, lo)
                        is_fq = closed and qend == hi + 1
                    if is_fq:
                        if has_bs and s.find("\\", lo + 1, hi) != -1:
                            decoded = (
                                _decode_json_escaped_string(s[lo:hi + 1], _full_checked=True)
                                if ch_lo == '"'
                                else _decode_json_escaped_body(s[lo + 1:hi])
                            )
                            if decoded is not None:
                                nxt = _zstrip(_fold_fullwidth_cached(decoded, _memo))
                                if len(nxt) < hi - lo + 1:
                                    s = nxt
                                    restarted = True
                                    break
                        lo += 1
                        hi -= 1
                        had_wrap = True
                        continue
            if pairs_get(lo) == hi:
                lo += 1
                hi -= 1
                had_wrap = True
                continue
            if lo < hi and ch_lo == "<" and ch_hi == ">":
                lo += 1
                hi -= 1
                had_wrap = True
                continue
            if has_empty_q:
                qend = empty_q_end_get(lo)
                if qend is not None and qend <= hi + 1:
                    lo = qend
                    had_wrap = True
                    continue
            close = pairs_get(lo)
            if close is not None and close < hi:
                if close == lo + 1:
                    lo = close + 1
                    had_wrap = True
                    continue
                ch_a = s[lo + 1]
                ch_b = s[close - 1]
                if not (
                    (ord(ch_a) < 128 and ch_a not in _EMPTY_WRAPPER_ASCII_SET)
                    or (ord(ch_b) < 128 and ch_b not in _EMPTY_WRAPPER_ASCII_SET)
                ):
                    if ew_runs is None:
                        ew_runs = _build_non_empty_wrapper_runs(s, _memo)
                    if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], lo + 1, close):
                        lo = close + 1
                        had_wrap = True
                        continue
            if had_wrap or ch_lo in wrap_start:
                if ch_hi in ")]}" and open_for_close_get(hi, -1) < lo:
                    hi -= 1
                    continue
                if has_empty_q:
                    qstart = empty_q_start_get(hi)
                    if qstart is not None and qstart > lo:
                        hi = qstart - 1
                        continue
                op = open_for_close_get(hi)
                if op is not None and op > lo:
                    if op + 1 == hi:
                        hi = op - 1
                        continue
                    ch_a = s[op + 1]
                    ch_b = s[hi - 1]
                    if not (
                        (ord(ch_a) < 128 and ch_a not in _EMPTY_WRAPPER_ASCII_SET)
                        or (ord(ch_b) < 128 and ch_b not in _EMPTY_WRAPPER_ASCII_SET)
                    ):
                        if ew_runs is None:
                            ew_runs = _build_non_empty_wrapper_runs(s, _memo)
                        if _is_empty_wrapper_span(ew_runs[0], ew_runs[1], op + 1, hi):
                            hi = op - 1
                            continue
                if ch_hi in tnoise_set:
                    hi -= 1
                    continue
            if ch_lo == '"' or ch_lo == "'":
                lo += 1
                continue
            if ch_hi == '"' or ch_hi == "'":
                hi -= 1
                continue
            if ch_lo in lead_strip:
                lo += 1
                had_wrap = True
                continue
            if ch_lo in wrap_noise and (had_wrap or ch_hi in wrap_noise):
                lo += 1
                continue
            break
        if not restarted:
            s = s[lo:hi + 1] if lo <= hi else ""
            break
    if _memo is not None:
        _memo[("cmk", raw)] = s
    return s


def _extract_wrapped_array_string(arr):
    """Unwrap nested single-element JSON arrays (ignoring empty wrappers) to a single string in O(N), or None."""
    if not isinstance(arr, list) or not arr or isinstance(arr[0], tuple):
        return None
    if len(arr) == 1 and isinstance(arr[0], str):
        return None if _is_empty_wrapper(arr[0]) else arr[0]
    _, wrapped_str = _precompute_json_tree_info(arr)
    return wrapped_str.get(id(arr))


def _parse_xml_tag_at(s, pos, n, unclosed_q=None, *, _skip_simple=False):
    """Parse one XML tag or construct starting at `s[pos] == '<'`; return `(kind, tag_lower, attr_or_payload, next_pos)` or `None`."""
    if pos + 2 >= n:
        return None
    c1 = s[pos + 1]
    if c1 == "!":
        if pos + 3 < n and s[pos + 2] == "-" and s[pos + 3] == "-":
            if unclosed_q is not None and "<!--" in unclosed_q:
                return None
            end_c = s.find("-->", pos + 4, n)
            if end_c == -1:
                if unclosed_q is not None:
                    unclosed_q.add("<!--")
                return None
            return "comment", "", "", end_c + 3
        if pos + 8 < n and s[pos + 2] == "[" and s[pos + 3:pos + 9].upper() == "CDATA[":
            if unclosed_q is not None and "<![CDATA[" in unclosed_q:
                return None
            end_cd = s.find("]]>", pos + 9, n)
            if end_cd == -1:
                if unclosed_q is not None:
                    unclosed_q.add("<![CDATA[")
                return None
            return "cdata", "", s[pos + 9:end_cd], end_cd + 3
        c2 = s[pos + 2]
        if ("A" <= c2 <= "Z") or ("a" <= c2 <= "z"):
            if unclosed_q is not None and "<!" in unclosed_q:
                return None
            q = pos + 3
            bracket_depth = 0
            while q < n:
                ch = s[q]
                if ch == '"' or ch == "'":
                    if unclosed_q is not None and ch in unclosed_q:
                        return None
                    close_q = s.find(ch, q + 1, n)
                    if close_q == -1:
                        if unclosed_q is not None:
                            unclosed_q.add(ch)
                        return None
                    q = close_q + 1
                    continue
                if ch == "[":
                    bracket_depth += 1
                    q += 1
                    continue
                if ch == "]" and bracket_depth > 0:
                    bracket_depth -= 1
                    q += 1
                    continue
                if ch == "<" and bracket_depth > 0:
                    if q + 3 < n and s[q + 1] == "!" and s[q + 2] == "-" and s[q + 3] == "-":
                        if unclosed_q is not None and "<!--" in unclosed_q:
                            return None
                        end_c = s.find("-->", q + 4, n)
                        if end_c == -1:
                            if unclosed_q is not None:
                                unclosed_q.add("<!--")
                            return None
                        q = end_c + 3
                        continue
                    if q + 1 < n and s[q + 1] == "?":
                        if unclosed_q is not None and "<?" in unclosed_q:
                            return None
                        end_pi = s.find("?>", q + 2, n)
                        if end_pi == -1:
                            if unclosed_q is not None:
                                unclosed_q.add("<?")
                            return None
                        q = end_pi + 2
                        continue
                if ch == ">" and bracket_depth == 0:
                    return "decl", "", "", q + 1
                q += 1
            if unclosed_q is not None:
                unclosed_q.add("<!")
            return None
        return None
    if c1 == "?":
        if unclosed_q is not None and "<?" in unclosed_q:
            return None
        end_pi = s.find("?>", pos + 2, n)
        if end_pi == -1:
            if unclosed_q is not None:
                unclosed_q.add("<?")
            return None
        return "pi", "", "", end_pi + 2
    if not _skip_simple:
        if c1 == "<" or c1 == ">" or (c1 == " " and s[pos + 2] == "<"):
            return None
        ms = _XML_SIMPLE_TAG_RE.match(s, pos, n)
        if ms:
            lead_slash, tag_raw, trail_slash = ms.group(1), ms.group(2), ms.group(3)
            if lead_slash and trail_slash:
                return None
            kind = "close" if lead_slash else ("self" if trail_slash else "open")
            return kind, tag_raw.lower(), "", ms.end()
    p = pos + 1
    while p < n and s[p] in _ZSPACE_SET:
        p += 1
    is_close = False
    if p < n and s[p] == "/":
        is_close = True
        p += 1
        while p < n and s[p] in _ZSPACE_SET:
            p += 1
    m = _XML_TAG_NAME_RE.match(s, p, n)
    if not m:
        return None
    tag = m.group(0).lower()
    name_end = m.end()
    if name_end >= n:
        return None
    ch_after = s[name_end]
    if is_close:
        if ch_after != ">" and ch_after not in _ZSPACE_SET:
            return None
    elif ch_after not in (">", "/") and ch_after not in _ZSPACE_SET:
        return None
    q = name_end
    gt = -1
    scan = _ANGLE_OR_QUOTE_RE.search
    while q < n:
        msq = scan(s, q, n)
        if msq is None:
            return None
        q = msq.start()
        ch = s[q]
        if ch == '"' or ch == "'":
            if is_close:
                return None
            if unclosed_q is not None and ch in unclosed_q:
                return None
            close_q = s.find(ch, q + 1, n)
            if close_q == -1:
                if unclosed_q is not None:
                    unclosed_q.add(ch)
                return None
            q = close_q + 1
            continue
        if ch == "<":
            return None
        gt = q
        break
    if gt == -1:
        return None
    if is_close:
        if _zstrip(s[name_end:gt]):
            return None
        return "close", tag, "", gt + 1
    k = gt - 1
    while k >= name_end and s[k] in _ZSPACE_SET:
        k -= 1
    is_self = k >= name_end and s[k] == "/"
    attr_end = k if is_self else gt
    attr_str = _zstrip(s[name_end:attr_end])
    return ("self" if is_self else "open"), tag, attr_str, gt + 1


def _compute_transparent_xml_spans(
    s,
    vocabulary_lower=frozenset(),
    *,
    include_empty_meta=False,
    skip_quoted=True,
    _memo=None,
):
    """Single-pass O(n) precomputation of transparent XML spans (comments, PIs, decls, empty CDATA,
    attr-free self-closing tags, and arbitrarily nested empty attr-free tags).

    Returns `(trans_end, trans_start)` mapping `open_lt -> end_pos` and `end_pos - 1 -> open_lt`.
    """
    if "<" not in s or ">" not in s:
        return {}, {}
    if _memo is not None and len(s) >= 32:
        mkey = ("txml", include_empty_meta, skip_quoted, s)
        cached = _memo.get(mkey)
        if cached is not None:
            return cached
    n = len(s)
    trans_end = {}
    trans_start = {}
    trans_stack = []
    unclosed_q = set()
    meta_keys = _ZONE_META_KEYS
    zspace_set = _ZSPACE_SET
    scan = _ANGLE_OR_QUOTE_RE.search if skip_quoted else None
    find_lt = s.find
    pos = 0
    while pos < n:
        if skip_quoted:
            m = scan(s, pos)
            if m is None:
                break
            idx = m.start()
            ch = s[idx]
            if ch == '"' or ch == "'":
                if trans_stack:
                    trans_stack.clear()
                pos = _skip_quoted(s, idx)
                continue
            if ch != "<":
                pos = idx + 1
                continue
            lt = idx
        else:
            lt = find_lt("<", pos)
            if lt == -1:
                break
        if trans_stack:
            c_pos = trans_stack[-1][2]
            while c_pos < lt and s[c_pos] in zspace_set:
                c_pos += 1
            if c_pos < lt:
                trans_stack.clear()
            else:
                trans_stack[-1][2] = lt
        if lt + 2 >= n:
            break
        c1 = s[lt + 1]
        if c1 == "<" or c1 == ">" or (
            c1 == " " and not ("a" <= s[lt + 2] <= "z" or "A" <= s[lt + 2] <= "Z" or s[lt + 2] in "_ /")
        ):
            if trans_stack:
                trans_stack.clear()
            pos = lt + 1
            continue
        parsed = _parse_xml_tag_at(s, lt, n, unclosed_q)
        if parsed is None:
            if trans_stack:
                trans_stack.clear()
            pos = lt + 1
            continue
        kind, tag, attr_str, nxt_pos = parsed
        if kind in ("comment", "pi", "decl"):
            trans_end[lt] = nxt_pos
            trans_start[nxt_pos - 1] = lt
            if trans_stack:
                trans_stack[-1][2] = nxt_pos
            pos = nxt_pos
            continue
        if kind == "cdata":
            if not _zstrip(attr_str):
                trans_end[lt] = nxt_pos
                trans_start[nxt_pos - 1] = lt
                if trans_stack:
                    trans_stack[-1][2] = nxt_pos
            elif trans_stack:
                trans_stack.clear()
            pos = nxt_pos
            continue
        tag_local = tag.rsplit(":", 1)[-1] if ":" in tag else tag
        is_meta = tag_local in meta_keys and tag_local not in vocabulary_lower
        if is_meta and not include_empty_meta:
            if trans_stack:
                trans_stack.clear()
            pos = nxt_pos
            continue
        if kind == "self" and not attr_str:
            trans_end[lt] = nxt_pos
            trans_start[nxt_pos - 1] = lt
            if trans_stack:
                trans_stack[-1][2] = nxt_pos
            pos = nxt_pos
            continue
        if kind == "open" and not attr_str:
            trans_stack.append([tag, lt, nxt_pos])
            pos = nxt_pos
            continue
        if kind == "close":
            if trans_stack and trans_stack[-1][0] == tag:
                _, open_lt, _ = trans_stack.pop()
                trans_end[open_lt] = nxt_pos
                trans_start[nxt_pos - 1] = open_lt
                if trans_stack:
                    trans_stack[-1][2] = nxt_pos
            elif trans_stack:
                trans_stack.clear()
            pos = nxt_pos
            continue
        if trans_stack:
            trans_stack.clear()
        pos = nxt_pos
    res = (trans_end, trans_start)
    if _memo is not None and len(s) >= 32:
        _memo[("txml", include_empty_meta, skip_quoted, s)] = res
    return res


def _strip_outer_transparent_xml(s, vocabulary_lower=frozenset(), *, _memo=None, _lo_out=None):
    """Strip leading and trailing transparent XML spans (comments, PIs, decls, empty CDATA, nested empty attr-free non-meta tags) in O(n)."""
    if "<" not in s or ">" not in s:
        if _lo_out is not None:
            _lo_out.append(0)
        return s
    trans_end, trans_start = _compute_transparent_xml_spans(
        s, vocabulary_lower, include_empty_meta=False, skip_quoted=True, _memo=_memo
    )
    if not trans_end:
        if _lo_out is not None:
            _lo_out.append(0)
        return s
    zspace_set = _ZSPACE_SET
    lo, hi = 0, len(s) - 1
    changed = False
    while lo <= hi:
        while lo <= hi and s[lo] in zspace_set:
            lo += 1
        while lo <= hi and s[hi] in zspace_set:
            hi -= 1
        if lo > hi:
            break
        if lo in trans_end and trans_end[lo] <= hi + 1:
            lo = trans_end[lo]
            changed = True
            continue
        if hi in trans_start and trans_start[hi] >= lo:
            hi = trans_start[hi] - 1
            changed = True
            continue
        break
    if not changed:
        if _lo_out is not None:
            _lo_out.append(0)
        return s
    if _lo_out is not None:
        _lo_out.append(lo)
    return s[lo:hi + 1] if lo <= hi else ""


def _blank_transparent_xml(s, vocabulary_lower=frozenset(), *, include_empty_meta=False, _memo=None):
    """Replace top-level transparent/empty XML spans with equal-length spaces (preserving char offsets) in O(n)."""
    if "<" not in s or ">" not in s:
        return s
    trans_end, _ = _compute_transparent_xml_spans(
        s, vocabulary_lower, include_empty_meta=include_empty_meta, skip_quoted=True, _memo=_memo
    )
    if not trans_end:
        return s
    chars = list(s)
    pos = 0
    n = len(s)
    while pos < n:
        end_p = trans_end.get(pos)
        if end_p is not None and end_p > pos:
            for k in range(pos, end_p):
                chars[k] = " "
            pos = end_p
            continue
        pos += 1
    return "".join(chars)


def _scan_xml_meta_tags(text, vocabulary_lower=frozenset(), *, _memo=None):
    """Single-pass O(n) scanner for `<tz ...>...</tz>` / `<timezone .../>` / `<ut ...>` XML meta-tag sequences."""
    if "<" not in text or ">" not in text:
        return None
    s = _zstrip(text)
    n = len(s)
    if not s or (s[0] != "<" and s[0] not in _EMPTY_WRAPPER_ALL_SET):
        return None
    trans_end, _ = _compute_transparent_xml_spans(
        s, vocabulary_lower, include_empty_meta=False, skip_quoted=False, _memo=_memo
    )
    stack = []
    open_counts = {}
    leaf_texts = []
    attr_strs = []
    unclosed_q = set()
    wrap_pairs = None
    json_fail_pos = -1
    pos = 0
    hi = n - 1
    saw_any = False
    has_trailing = False
    tail_pos = None
    spaced_trailing = False
    while pos <= hi:
        if not stack:
            before_ws = pos
            while pos <= hi and s[pos] in _ZSPACE_SET:
                pos += 1
            if pos > hi:
                break
            if saw_any and all(ch in _WRAPPER_TRAILING_NOISE_SET for ch in s[pos:hi + 1]):
                break
            glued_after_tag = saw_any and pos == before_ws
            if saw_any and s[pos] in ("(", "[", "{") and pos < hi:
                while hi > pos and s[hi] in _ZSPACE_SET:
                    hi -= 1
                if wrap_pairs is None:
                    wrap_pairs = _compute_matching_closes(s, _memo)
                if wrap_pairs.get(pos) == hi:
                    if s[pos] not in ("{", "["):
                        pos += 1
                        hi -= 1
                        continue
                    if pos < json_fail_pos <= hi:
                        pos += 1
                        hi -= 1
                        continue
                    is_j, fpos = _is_full_json_value_checked(s, pos, hi)
                    if not is_j:
                        if fpos >= 0:
                            json_fail_pos = fpos
                        pos += 1
                        hi -= 1
                        continue
            parsed = None
            skipped_transparent = False
            if s[pos] == "<":
                if trans_end and pos in trans_end and trans_end[pos] <= hi + 1:
                    pos = trans_end[pos]
                    continue
                cand = _parse_xml_tag_at(s, pos, hi + 1, unclosed_q)
                if cand is not None:
                    c_kind, c_tag, c_attr, c_nxt = cand
                    if c_kind in ("comment", "pi", "decl"):
                        pos = c_nxt
                        continue
                    c_local = c_tag.rsplit(":", 1)[-1]
                    if c_kind != "close" and c_local in _ZONE_META_KEYS and c_local not in vocabulary_lower:
                        parsed = cand
            if parsed is None and s[pos] in _EMPTY_WRAPPER_ALL_SET:
                scan_p = pos
                while scan_p <= hi and s[scan_p] in _EMPTY_WRAPPER_ALL_SET:
                    if s[scan_p] == "<":
                        if trans_end and scan_p in trans_end and trans_end[scan_p] <= hi + 1:
                            scan_p = trans_end[scan_p]
                            skipped_transparent = True
                            continue
                        cand = _parse_xml_tag_at(s, scan_p, hi + 1, unclosed_q)
                        if cand is not None:
                            c_kind, c_tag, c_attr, c_nxt = cand
                            c_local = c_tag.rsplit(":", 1)[-1]
                            if c_kind in ("comment", "pi", "decl"):
                                scan_p = c_nxt
                                skipped_transparent = True
                                continue
                            if c_kind != "close" and c_local in _ZONE_META_KEYS and c_local not in vocabulary_lower:
                                parsed = cand
                                pos = scan_p
                                break
                    scan_p += 1
                if parsed is None:
                    if scan_p > hi:
                        if saw_any:
                            break
                        return None
                    if skipped_transparent and scan_p > pos:
                        pos = scan_p
                        continue
                    if saw_any:
                        has_trailing = True
                        tail_pos = pos
                        spaced_trailing = not glued_after_tag
                        break
                    return None
            if parsed is None:
                if saw_any:
                    has_trailing = True
                    tail_pos = pos
                    spaced_trailing = not glued_after_tag
                    break
                return None
            kind, tag, attr_str, nxt_pos = parsed
            saw_any = True
            if attr_str:
                attr_strs.append(attr_str)
            if kind == "open":
                open_counts[tag] = open_counts.get(tag, 0) + 1
                stack.append([tag, nxt_pos, True, pos, bool(attr_str)])
            pos = nxt_pos
        else:
            lt = s.find("<", pos, hi + 1)
            if lt == -1:
                return None
            parsed = _parse_xml_tag_at(s, lt, hi + 1, unclosed_q)
            if parsed is None:
                pos = lt + 1
                continue
            kind, tag, attr_str, nxt_pos = parsed
            if kind in ("comment", "pi", "decl"):
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                stack[-1][1] = nxt_pos
                pos = nxt_pos
                continue
            if kind == "cdata":
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                cd_chunk = _zstrip(attr_str)
                if cd_chunk:
                    leaf_texts.append((cd_chunk, lt + 9, stack[-1][0].rsplit(":", 1)[-1]))
                    stack[-1][4] = True
                stack[-1][1] = nxt_pos
                pos = nxt_pos
                continue
            tag_local = tag.rsplit(":", 1)[-1]
            if kind == "close" and tag == stack[-1][0]:
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                popped = stack.pop()
                if popped[2]:
                    open_counts[popped[0]] -= 1
                if stack:
                    stack[-1][1] = nxt_pos
                    if popped[4]:
                        stack[-1][4] = True
                pos = nxt_pos
            elif (
                kind == "close"
                and tag_local in _ZONE_META_KEYS
                and tag_local not in vocabulary_lower
                and open_counts.get(tag, 0) > 0
            ):
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                any_content = False
                unwound = []
                while stack:
                    popped = stack.pop()
                    if popped[2]:
                        open_counts[popped[0]] -= 1
                    if popped[0] == tag:
                        any_content |= popped[4]
                        parent_local = popped[0].rsplit(":", 1)[-1]
                        for u_frame in reversed(unwound):
                            if u_frame[4]:
                                any_content = True
                            if not u_frame[2] or not u_frame[4]:
                                leaf_texts.append((f"<{u_frame[0]}>", u_frame[3], parent_local))
                                any_content = True
                        if stack:
                            stack[-1][1] = nxt_pos
                            if any_content:
                                stack[-1][4] = True
                        break
                    unwound.append(popped)
                pos = nxt_pos
            elif kind == "open":
                is_meta = tag_local in _ZONE_META_KEYS and tag_local not in vocabulary_lower
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                if attr_str:
                    attr_strs.append(attr_str)
                if is_meta:
                    open_counts[tag] = open_counts.get(tag, 0) + 1
                stack.append([tag, nxt_pos, is_meta, lt, bool(attr_str)])
                pos = nxt_pos
            elif kind == "self":
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                if attr_str:
                    attr_strs.append(attr_str)
                    stack[-1][4] = True
                stack[-1][1] = nxt_pos
                pos = nxt_pos
            elif kind == "close":
                if lt > stack[-1][1]:
                    chunk = _zstrip(s[stack[-1][1]:lt])
                    if chunk:
                        leaf_texts.append((chunk, stack[-1][1], stack[-1][0].rsplit(":", 1)[-1]))
                        stack[-1][4] = True
                stack[-1][1] = nxt_pos
                pos = nxt_pos
            else:
                pos = lt + 1
    if stack or not saw_any:
        return None
    return leaf_texts, attr_strs, has_trailing, (s[tail_pos:hi + 1] if tail_pos is not None else None), spaced_trailing, tail_pos


def _xml_attr_is_zone(attr_name, val, vocabulary_lower, _depth, _memo):
    if _is_zone_text(val, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
        return True
    if _is_unsigned_clock_text(val, _memo=_memo):
        if ":" in _fold_fullwidth_ascii(val):
            return True
        attr_local = attr_name.rsplit(":", 1)[-1].lower()
        if attr_local in _XML_UNSIGNED_CLOCK_ATTR_NAMES and attr_local not in vocabulary_lower:
            return True
    return False


def _xml_leaf_is_zone(tag_local, chunk, vocabulary_lower, _depth, _memo):
    if _is_zone_text(chunk, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
        return True
    if _is_unsigned_clock_text(chunk, _memo=_memo):
        if ":" in _fold_fullwidth_ascii(chunk):
            return True
        if tag_local in _XML_UNSIGNED_CLOCK_ATTR_NAMES and tag_local not in vocabulary_lower:
            return True
    return False


def _check_xml_meta_tags(text, vocabulary_lower=frozenset(), *, _depth=0, _fail_out=None, _memo=None):
    """Return `True`/`False` if `text` is a pure XML meta-tag sequence, or `None` if it is not XML meta tags."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return None
    if _memo is not None and _fail_out is None:
        mkey = ("xml", text)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    scanned = _scan_xml_meta_tags(text, vocabulary_lower, _memo=_memo)
    if scanned is None:
        if _memo is not None and _fail_out is None and _memo.get("_da", 0) == da0:
            _memo[("xml", text)] = None
        return None
    leaf_texts, attr_strs, has_trailing, tail_text, spaced_trailing, tail_pos = scanned
    if spaced_trailing:
        if tail_text and (
            _is_zone_text(tail_text, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            or (not leaf_texts and not attr_strs and _is_unsigned_clock_text(tail_text, _memo=_memo))
        ):
            if _memo is not None and _fail_out is None:
                _memo[("xml", text)] = True
            return True
        for attr_str in attr_strs:
            if _xml_attr_str_has_zone(attr_str, vocabulary_lower, _depth, _memo):
                if _memo is not None and _fail_out is None:
                    _memo[("xml", text)] = True
                return True
        if leaf_texts:
            seen_leaves = set()
            for chunk, _, tag_local in leaf_texts:
                lkey = (tag_local, chunk)
                if lkey in seen_leaves:
                    continue
                seen_leaves.add(lkey)
                if _xml_leaf_is_zone(tag_local, chunk, vocabulary_lower, _depth, _memo):
                    if _memo is not None and _fail_out is None:
                        _memo[("xml", text)] = True
                    return True
        if _fail_out is not None and tail_pos is not None:
            _fail_out.append(tail_pos)
        if _memo is not None and _fail_out is None and _memo.get("_da", 0) == da0:
            _memo[("xml", text)] = False
        return False
    for attr_str in attr_strs:
        if _xml_attr_str_has_zone(attr_str, vocabulary_lower, _depth, _memo):
            if _memo is not None and _fail_out is None:
                _memo[("xml", text)] = True
            return True
    if leaf_texts:
        first_fail_pos = None
        seen_leaves = set()
        for chunk, chunk_pos, tag_local in leaf_texts:
            lkey = (tag_local, chunk)
            if lkey in seen_leaves:
                continue
            seen_leaves.add(lkey)
            if _xml_leaf_is_zone(tag_local, chunk, vocabulary_lower, _depth, _memo):
                if _memo is not None and _fail_out is None:
                    _memo[("xml", text)] = True
                return True
            if first_fail_pos is None:
                first_fail_pos = chunk_pos
        if has_trailing:
            if tail_text and _is_zone_text(tail_text, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                if _memo is not None and _fail_out is None:
                    _memo[("xml", text)] = True
                return True
            if _memo is not None and _fail_out is None and _memo.get("_da", 0) == da0:
                _memo[("xml", text)] = None
            return None
        if _fail_out is not None and first_fail_pos is not None:
            _fail_out.append(first_fail_pos)
        elif _memo is not None and _memo.get("_da", 0) == da0:
            _memo[("xml", text)] = False
        return False
    if has_trailing:
        if tail_text and _is_zone_text(tail_text, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
            if _memo is not None and _fail_out is None:
                _memo[("xml", text)] = True
            return True
        if _memo is not None and _fail_out is None and _memo.get("_da", 0) == da0:
            _memo[("xml", text)] = None
        return None
    if _memo is not None and _fail_out is None and _memo.get("_da", 0) == da0:
        _memo[("xml", text)] = False
    return False


def _xml_attr_str_has_zone(attr_str, vocabulary_lower, _depth, _memo):
    if not attr_str or ("=" not in attr_str and ":" not in attr_str):
        return False
    for m in _XML_ATTR_RE.finditer(attr_str):
        if _xml_attr_is_zone(m.group("name"), m.group("val"), vocabulary_lower, _depth, _memo):
            return True
    return False


def _compute_xml_meta_spans(
    src_text, starts, start_idx, vocabulary_lower=frozenset(), *, _depth=0, _memo=None, s_fold=None
):
    """Single-pass O(n) precomputation of matched XML meta-tag spans, transparent XML constructs, and bottom-up zone validity."""
    if not src_text or start_idx >= len(starts):
        return "", {}, {}, {}
    if s_fold is None:
        s_fold = _fold_fullwidth_ascii(src_text)
    if "<" not in s_fold or ">" not in s_fold:
        return s_fold, {}, {}, {}
    n = len(s_fold)
    pos = starts[start_idx]
    stack = []
    open_counts = {}
    span_end_by_char = {}
    span_info = {}
    trans_end_by_char = {}
    trans_stack = []
    unclosed_q = set()
    attr_memo = {}
    leaf_memo = {}
    find_lt = s_fold.find
    simple_tag_match = _XML_SIMPLE_TAG_RE.match
    meta_keys = _ZONE_META_KEYS
    zspace_set = _ZSPACE_SET

    def _attr_has_zone(attr_str):
        cached = attr_memo.get(attr_str)
        if cached is None:
            cached = _xml_attr_str_has_zone(attr_str, vocabulary_lower, _depth, _memo)
            attr_memo[attr_str] = cached
        return cached

    def _add_leaf(frame, raw_slice, tag_local, slice_start=-1, slice_end=-1):
        chunk = _zstrip(raw_slice)
        if not chunk:
            return
        frame[5] = True
        if frame[10] == -1 and slice_start >= 0:
            if len(chunk) == len(raw_slice):
                frame[10] = slice_start
                frame[11] = slice_end
            else:
                lead_ws = len(raw_slice) - len(_zlstrip(raw_slice))
                rstripped = raw_slice.rstrip(_ZSPACE_ASCII_CHARS) if raw_slice.isascii() else raw_slice.rstrip(_ZSPACE_CHARS)
                trail_ws = len(raw_slice) - len(rstripped)
                frame[10] = slice_start + lead_ws
                frame[11] = slice_end - trail_ws
            frame[12] = tag_local
        if not frame[4] and (frame[6] or not frame[7]):
            lkey = (tag_local, chunk)
            is_z = leaf_memo.get(lkey)
            if is_z is None:
                is_z = _xml_leaf_is_zone(tag_local, chunk, vocabulary_lower, _depth, _memo)
                leaf_memo[lkey] = is_z
            if is_z:
                frame[7] = True
            else:
                frame[6] = False

    while pos < n:
        lt = find_lt("<", pos)
        if lt == -1 or lt + 2 >= n:
            break
        if not stack and trans_stack:
            c_pos = trans_stack[-1][2]
            while c_pos < lt and s_fold[c_pos] in zspace_set:
                c_pos += 1
            if c_pos < lt:
                trans_stack.clear()
            else:
                trans_stack[-1][2] = lt
        c1 = s_fold[lt + 1]
        if c1 == "<" or c1 == ">":
            if not stack and trans_stack:
                trans_stack.clear()
            pos = lt + 1
            continue
        if c1 == " ":
            c2 = s_fold[lt + 2]
            if not ("a" <= c2 <= "z" or "A" <= c2 <= "Z" or c2 in "_ /"):
                if not stack and trans_stack:
                    trans_stack.clear()
                pos = lt + 1
                continue
        if c1 == "!" or c1 == "?":
            parsed = _parse_xml_tag_at(s_fold, lt, n, unclosed_q, _skip_simple=True)
            if parsed is None:
                if not stack and trans_stack:
                    trans_stack.clear()
                pos = lt + 1
                continue
            kind, tag, attr_str, nxt_pos = parsed
        else:
            ms = simple_tag_match(s_fold, lt)
            if ms is not None:
                lead_slash, tag_raw, trail_slash = ms.group(1), ms.group(2), ms.group(3)
                if lead_slash and trail_slash:
                    if not stack and trans_stack:
                        trans_stack.clear()
                    pos = lt + 1
                    continue
                kind = "close" if lead_slash else ("self" if trail_slash else "open")
                tag = tag_raw.lower()
                attr_str = ""
                nxt_pos = ms.end()
            else:
                parsed = _parse_xml_tag_at(s_fold, lt, n, unclosed_q, _skip_simple=True)
                if parsed is None:
                    if not stack and trans_stack:
                        trans_stack.clear()
                    pos = lt + 1
                    continue
                kind, tag, attr_str, nxt_pos = parsed
        if kind in ("comment", "pi", "decl"):
            if stack:
                top = stack[-1]
                if lt > top[1]:
                    _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
                top[1] = nxt_pos
            else:
                trans_end_by_char[lt] = nxt_pos
                if trans_stack:
                    trans_stack[-1][2] = nxt_pos
            pos = nxt_pos
            continue
        if kind == "cdata":
            if stack:
                top = stack[-1]
                if lt > top[1]:
                    _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
                _add_leaf(top, attr_str, top[8], lt + 9, nxt_pos - 3)
                top[1] = nxt_pos
            elif not _zstrip(attr_str):
                trans_end_by_char[lt] = nxt_pos
                if trans_stack:
                    trans_stack[-1][2] = nxt_pos
            elif trans_stack:
                trans_stack.clear()
            pos = nxt_pos
            continue
        tag_local = tag.rsplit(":", 1)[-1] if ":" in tag else tag
        is_meta = tag_local in meta_keys and tag_local not in vocabulary_lower
        if not stack:
            if is_meta:
                if trans_stack:
                    trans_stack.clear()
                if kind == "open":
                    has_za = _attr_has_zone(attr_str) if attr_str else False
                    stack.append([tag, nxt_pos, True, lt, has_za, False, True, False, tag_local, bool(attr_str), -1, -1, ""])
                    open_counts[tag] = open_counts.get(tag, 0) + 1
                elif kind == "self":
                    has_za = _attr_has_zone(attr_str) if attr_str else False
                    span_end_by_char[lt] = nxt_pos
                    span_info[lt] = (has_za, False, True, False, bool(attr_str), -1, -1, "")
            elif kind == "self" and not attr_str:
                trans_end_by_char[lt] = nxt_pos
                if trans_stack:
                    trans_stack[-1][2] = nxt_pos
            elif kind == "open" and not attr_str:
                trans_stack.append([tag, lt, nxt_pos])
            elif kind == "close":
                if trans_stack and trans_stack[-1][0] == tag:
                    _, open_lt, _ = trans_stack.pop()
                    trans_end_by_char[open_lt] = nxt_pos
                    if trans_stack:
                        trans_stack[-1][2] = nxt_pos
                elif trans_stack:
                    trans_stack.clear()
            elif trans_stack:
                trans_stack.clear()
            pos = nxt_pos
            continue
        if kind == "close" and tag == stack[-1][0]:
            top = stack.pop()
            if lt > top[1]:
                _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
            if top[2]:
                open_counts[tag] -= 1
                span_end_by_char[top[3]] = nxt_pos
                span_info[top[3]] = (top[4], top[5], top[6], top[7], top[9], top[10], top[11], top[12])
            if stack:
                parent = stack[-1]
                parent[4] |= top[4]
                parent[7] |= top[7]
                parent[9] |= top[9]
                if top[5]:
                    parent[5] = True
                    parent[6] &= top[6]
                if parent[10] == -1 and top[10] != -1:
                    parent[10] = top[10]
                    parent[11] = top[11]
                    parent[12] = top[12]
                parent[1] = nxt_pos
            pos = nxt_pos
        elif kind == "close" and is_meta and open_counts.get(tag, 0) > 0:
            unwind_za = False
            unwind_leaf = False
            unwind_all = True
            unwind_zl = False
            unwind_any_attr = False
            unwind_fl_pos = -1
            unwind_fl_end = -1
            unwind_fl_tag = ""
            first_unclosed = True
            while stack:
                popped = stack.pop()
                if popped[2]:
                    open_counts[popped[0]] -= 1
                if popped[0] == tag:
                    popped[4] |= unwind_za
                    popped[7] |= unwind_zl
                    popped[9] |= unwind_any_attr
                    if unwind_leaf:
                        popped[5] = True
                        popped[6] &= unwind_all
                    if popped[10] == -1 and unwind_fl_pos != -1:
                        popped[10] = unwind_fl_pos
                        popped[11] = unwind_fl_end
                        popped[12] = unwind_fl_tag
                    span_end_by_char[popped[3]] = nxt_pos
                    span_info[popped[3]] = (
                        popped[4], popped[5], popped[6], popped[7], popped[9], popped[10], popped[11], popped[12]
                    )
                    if stack:
                        parent = stack[-1]
                        parent[4] |= popped[4]
                        parent[7] |= popped[7]
                        parent[9] |= popped[9]
                        if popped[5]:
                            parent[5] = True
                            parent[6] &= popped[6]
                        if parent[10] == -1 and popped[10] != -1:
                            parent[10] = popped[10]
                            parent[11] = popped[11]
                            parent[12] = popped[12]
                        parent[1] = nxt_pos
                    break
                if first_unclosed:
                    first_unclosed = False
                    if lt > popped[1] and not popped[4] and (popped[6] or not popped[7]):
                        _add_leaf(popped, s_fold[popped[1]:lt], popped[8], popped[1], lt)
                unwind_za |= popped[4]
                unwind_zl |= popped[7]
                unwind_any_attr |= popped[9]
                if popped[10] != -1:
                    unwind_fl_pos = popped[10]
                    unwind_fl_end = popped[11]
                    unwind_fl_tag = popped[12]
                if not popped[2]:
                    if _is_zone_base_stem(popped[8], vocabulary_lower):
                        unwind_zl = True
                    unwind_leaf = True
                    unwind_all = False
                elif popped[5]:
                    unwind_leaf = True
                    unwind_all &= popped[6]
                elif not popped[4]:
                    unwind_leaf = True
                    unwind_all = False
            pos = nxt_pos
        elif kind == "open":
            top = stack[-1]
            if lt > top[1]:
                _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
            has_za = _attr_has_zone(attr_str) if attr_str else False
            stack.append([tag, nxt_pos, is_meta, lt, has_za, False, True, False, tag_local, bool(attr_str), -1, -1, ""])
            if is_meta:
                open_counts[tag] = open_counts.get(tag, 0) + 1
            pos = nxt_pos
        elif kind == "self":
            top = stack[-1]
            if lt > top[1]:
                _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
            has_za = _attr_has_zone(attr_str) if attr_str else False
            if is_meta:
                span_end_by_char[lt] = nxt_pos
                span_info[lt] = (has_za, False, True, False, bool(attr_str), -1, -1, "")
            top[4] |= has_za
            top[9] |= bool(attr_str)
            top[1] = nxt_pos
            pos = nxt_pos
        elif kind == "close":
            top = stack[-1]
            if lt > top[1]:
                _add_leaf(top, s_fold[top[1]:lt], top[8], top[1], lt)
            top[1] = nxt_pos
            pos = nxt_pos
        else:
            pos = lt + 1
    return s_fold, span_end_by_char, span_info, trans_end_by_char


def _resolve_xml_meta_span(
    s_fold,
    span_end_by_char,
    span_info,
    tokens,
    starts,
    ends,
    idx,
    *,
    src_text=None,
    trans_end_by_char=None,
    _cache=None,
):
    """Map token `idx` to `(end_tok, is_zone, clean_end, has_zone_leaf, is_empty_xml, fl_pos, fl_end, fl_tag)` in O(log n), or `None`."""
    if not span_end_by_char or idx >= len(tokens):
        return None
    tk, _ = tokens[idx]
    if tk not in ("other", "opaque_key", "unknown"):
        return None
    lt0 = starts[idx]
    tok_end0 = ends[idx]
    n_toks = len(tokens)
    n_fold = len(s_fold)
    first_end = span_end_by_char.get(lt0)
    quote_before_lt0 = False
    if first_end is None:
        if tok_end0 == lt0 + 1 and not (trans_end_by_char and lt0 in trans_end_by_char):
            return None
        while lt0 < tok_end0 and lt0 not in span_end_by_char:
            if trans_end_by_char and lt0 in trans_end_by_char:
                lt0 = trans_end_by_char[lt0]
                while lt0 < n_fold and s_fold[lt0] in _ZSPACE_SET:
                    lt0 += 1
                if lt0 >= n_fold:
                    return None
                if lt0 >= tok_end0:
                    t_adv = bisect.bisect_right(starts, lt0) - 1
                    if t_adv < idx or t_adv >= n_toks or tokens[t_adv][0] == "unclosed":
                        return None
                    tok_end0 = ends[t_adv]
                continue
            ch0 = s_fold[lt0]
            if ch0 in _EMPTY_WRAPPER_ALL_SET:
                if ch0 in ('"', "'"):
                    quote_before_lt0 = True
                lt0 += 1
                continue
            break
        if lt0 >= tok_end0 or s_fold[lt0] != "<":
            return None
        first_end = span_end_by_char.get(lt0)
        if first_end is None:
            return None
    comb_za, comb_leaf, comb_all, comb_zl, comb_any_attr, fl_pos, fl_end, fl_tag = span_info[lt0]
    any_ok = comb_za or comb_zl or (comb_leaf and comb_all)
    cur_end = first_end
    while True:
        end_t = bisect.bisect_right(starts, cur_end - 1) - 1
        if end_t < idx or end_t >= n_toks:
            return None
        if tokens[end_t][0] == "unclosed":
            return None
        tok_hi = ends[end_t]
        sib_end_t = end_t
        sib_tok_hi = tok_hi
        if cur_end >= tok_hi:
            sib_pos = cur_end
        else:
            rem_pos = cur_end
            while rem_pos < tok_hi and s_fold[rem_pos] in _ZSPACE_SET:
                rem_pos += 1
            if rem_pos >= tok_hi:
                sib_pos = rem_pos
            else:
                sib_pos = rem_pos
                while sib_pos < sib_tok_hi and sib_pos not in span_end_by_char:
                    if trans_end_by_char and sib_pos in trans_end_by_char:
                        t_end = trans_end_by_char[sib_pos]
                        sib_pos = t_end
                        if sib_pos > sib_tok_hi:
                            if sib_pos >= n_fold:
                                sib_end_t = n_toks - 1
                                sib_tok_hi = ends[sib_end_t]
                                break
                            t_end_tok = bisect.bisect_right(starts, sib_pos) - 1
                            if 0 <= t_end_tok < n_toks and starts[t_end_tok] <= sib_pos < ends[t_end_tok]:
                                sib_end_t = t_end_tok
                                sib_tok_hi = ends[sib_end_t]
                            else:
                                sib_end_t = bisect.bisect_right(starts, sib_pos - 1) - 1
                                sib_tok_hi = sib_pos
                                break
                        continue
                    if s_fold[sib_pos] in _EMPTY_WRAPPER_ALL_SET and not (
                        quote_before_lt0 and s_fold[sib_pos] in ('"', "'")
                    ):
                        sib_pos += 1
                        continue
                    break
        if sib_pos >= sib_tok_hi and not quote_before_lt0:
            peek_pos = sib_pos
            while peek_pos < n_fold:
                if s_fold[peek_pos] in _ZSPACE_SET:
                    peek_pos += 1
                    continue
                if trans_end_by_char and peek_pos in trans_end_by_char:
                    peek_pos = trans_end_by_char[peek_pos]
                    continue
                break
            if peek_pos < n_fold and s_fold[peek_pos] == "<" and peek_pos in span_end_by_char:
                peek_t = bisect.bisect_right(starts, peek_pos) - 1
                if 0 <= peek_t < n_toks and tokens[peek_t][0] in ("other", "opaque_key", "unknown"):
                    sib_za, sib_leaf, sib_all, sib_zl, sib_any_attr, s_fl_pos, s_fl_end, s_fl_tag = span_info[peek_pos]
                    if sib_za or sib_zl or (sib_leaf and sib_all):
                        any_ok = True
                    comb_za |= sib_za
                    comb_zl |= sib_zl
                    comb_any_attr |= sib_any_attr
                    if sib_leaf:
                        comb_leaf = True
                        comb_all &= sib_all
                    if fl_pos == -1 and s_fl_pos != -1:
                        fl_pos, fl_end, fl_tag = s_fl_pos, s_fl_end, s_fl_tag
                    cur_end = span_end_by_char[peek_pos]
                    continue
        if sib_pos < sib_tok_hi and s_fold[sib_pos] == "<" and sib_pos in span_end_by_char:
            sib_za, sib_leaf, sib_all, sib_zl, sib_any_attr, s_fl_pos, s_fl_end, s_fl_tag = span_info[sib_pos]
            if sib_za or sib_zl or (sib_leaf and sib_all):
                any_ok = True
            comb_za |= sib_za
            comb_zl |= sib_zl
            comb_any_attr |= sib_any_attr
            if sib_leaf:
                comb_leaf = True
                comb_all &= sib_all
            if fl_pos == -1 and s_fl_pos != -1:
                fl_pos, fl_end, fl_tag = s_fl_pos, s_fl_end, s_fl_tag
            cur_end = span_end_by_char[sib_pos]
            continue
        is_zone = any_ok or comb_za or comb_zl or (comb_leaf and comb_all)
        if sib_pos >= sib_tok_hi:
            end_t = sib_end_t
            clean_end = True
        else:
            clean_end = all(ch in _WRAPPER_TRAILING_NOISE_SET or ch in ")]}" for ch in s_fold[sib_pos:sib_tok_hi])
            if clean_end:
                end_t = sib_end_t
        break
    if lt0 > starts[idx] and clean_end and not is_zone:
        angle_pairs = None
        fw_pairs = None
        p = starts[idx]
        while p < lt0:
            if trans_end_by_char and p in trans_end_by_char:
                p = trans_end_by_char[p]
                continue
            ch = s_fold[p]
            if ch in ('"', "'"):
                clean_end = False
                break
            if ch == "<":
                if angle_pairs is None:
                    angle_pairs = _get_cached_unquoted_angle_closes(s_fold, _cache)
                cp = angle_pairs.get(p)
                if cp is not None and cp >= cur_end:
                    clean_end = False
                    break
            elif ch in ("(", "[", "{") and src_text is not None and not src_text.isascii() and src_text[p] != ch:
                if fw_pairs is None:
                    _, fw_pairs = _get_cached_fw_spans(src_text, starts, idx, _cache)
                cp = fw_pairs.get(p)
                if cp is not None and cp >= cur_end:
                    clean_end = False
                    break
            p += 1
    is_empty_xml = not comb_za and not comb_leaf and not comb_any_attr
    return end_t + 1, is_zone, clean_end, comb_zl, is_empty_xml, fl_pos, fl_end, fl_tag


def _get_cached_s_fold(src_text, _cache=None):
    if _cache is not None:
        s_fold = _cache.get("s_fold")
        if s_fold is None:
            s_fold = _fold_fullwidth_ascii(src_text) if src_text else ""
            _cache["s_fold"] = s_fold
        return s_fold
    return _fold_fullwidth_ascii(src_text) if src_text else ""


def _get_cached_xml_spans(src_text, starts, start_idx, vocabulary_lower, _memo=None, _cache=None):
    if _cache is not None:
        data = _cache.get("xml")
        if data is None:
            s_fold = _get_cached_s_fold(src_text, _cache)
            if "<" not in s_fold or ">" not in s_fold:
                data = (s_fold, {}, {}, {})
                _cache["has_zone_xml"] = False
            else:
                data = _compute_xml_meta_spans(
                    src_text, starts, 0, vocabulary_lower, _depth=1, _memo=_memo, s_fold=s_fold
                )
                _cache["has_zone_xml"] = any(
                    info[0] or info[3] or (info[1] and info[2]) for info in data[2].values()
                )
            _cache["xml"] = data
        return data
    return _compute_xml_meta_spans(src_text, starts, start_idx, vocabulary_lower, _depth=1, _memo=_memo)


def _get_cached_fw_spans(src_text, starts, start_idx, _cache=None):
    if _cache is not None:
        data = _cache.get("fw")
        if data is None:
            s_fold = _get_cached_s_fold(src_text, _cache)
            data = _compute_fw_container_spans(src_text, starts, 0, s_fold=s_fold)
            _cache["fw"] = data
        return data
    return _compute_fw_container_spans(src_text, starts, start_idx)


def _get_cached_angle_ends(tokens, start_idx, _cache=None):
    if _cache is not None:
        data = _cache.get("angle")
        if data is None:
            s_fold = _cache.get("s_fold")
            if s_fold is not None and ">" not in s_fold:
                data = {}
            else:
                data = _compute_token_angle_ends(tokens, 0)
            _cache["angle"] = data
        return data
    return _compute_token_angle_ends(tokens, start_idx)


def _xml_meta_span_end(
    tokens,
    idx,
    vocabulary_lower=frozenset(),
    *,
    src_text=None,
    starts=None,
    ends=None,
    _depth=0,
    _memo=None,
    _cache=None,
):
    """Return end token index past an unquoted multi-token XML meta-tag zone span, or `None`."""
    if _depth > 64 or idx >= len(tokens):
        if _depth > 64 and _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return None
    if src_text is not None and starts is not None and ends is not None:
        s_fold, span_end_by_char, span_info, trans_end_by_char = _get_cached_xml_spans(
            src_text, starts, idx, vocabulary_lower, _memo=_memo, _cache=_cache
        )
        resolved = _resolve_xml_meta_span(
            s_fold, span_end_by_char, span_info, tokens, starts, ends, idx,
            src_text=src_text, trans_end_by_char=trans_end_by_char, _cache=_cache,
        )
        if resolved is None:
            return None
        if resolved[1]:
            return resolved[0]
        if (
            resolved[2]
            and not resolved[3]
            and not resolved[4]
            and _xml_span_starts_with_zone(
                s_fold,
                resolved[5],
                resolved[6],
                resolved[7],
                tokens,
                starts,
                ends,
                idx,
                resolved[0],
                vocabulary_lower,
                src_text=src_text,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            )
        ):
            return resolved[0]
        return None
    return None


def _compute_fw_container_spans(src_text, starts, start_idx, *, s_fold=None):
    """Single-pass O(n) precomputation of matched fullwidth/Unicode container spans (`［...］`, `｛...｝`, etc.)."""
    if not src_text or src_text.isascii() or start_idx >= len(starts):
        return "", {}
    if s_fold is None:
        s_fold = _fold_fullwidth_ascii(src_text)
    if "(" not in s_fold and "[" not in s_fold and "{" not in s_fold:
        return s_fold, {}
    pos = starts[start_idx]
    has_fw_p = "(" in s_fold and _FW_OPEN_P_RE.search(src_text, pos) is not None
    has_fw_b = "[" in s_fold and _FW_OPEN_B_RE.search(src_text, pos) is not None
    has_fw_c = "{" in s_fold and _FW_OPEN_C_RE.search(src_text, pos) is not None
    if not has_fw_p and not has_fw_b and not has_fw_c:
        return s_fold, {}
    n = len(s_fold)
    fw_pairs = {}
    if '"' not in s_fold and "'" not in s_fold:
        if has_fw_b and not has_fw_p and not has_fw_c:
            st_b = []
            b_app, b_pop = st_b.append, st_b.pop
            for m in _BRACKET_ONLY_RE.finditer(s_fold, pos):
                p = m.start()
                if s_fold[p] == "[":
                    b_app(p)
                elif st_b:
                    op = b_pop()
                    if src_text[op] != "[":
                        fw_pairs[op] = p
            return s_fold, fw_pairs
        if has_fw_p and not has_fw_b and not has_fw_c:
            st_p = []
            p_app, p_pop = st_p.append, st_p.pop
            for m in _PAREN_ONLY_RE.finditer(s_fold, pos):
                p = m.start()
                if s_fold[p] == "(":
                    p_app(p)
                elif st_p:
                    op = p_pop()
                    if src_text[op] != "(":
                        fw_pairs[op] = p
            return s_fold, fw_pairs
        if has_fw_c and not has_fw_p and not has_fw_b:
            st_c = []
            c_app, c_pop = st_c.append, st_c.pop
            for m in _BRACE_ONLY_RE.finditer(s_fold, pos):
                p = m.start()
                if s_fold[p] == "{":
                    c_app(p)
                elif st_c:
                    op = c_pop()
                    if src_text[op] != "{":
                        fw_pairs[op] = p
            return s_fold, fw_pairs
        st_p = []
        st_b = []
        st_c = []
        p_app, p_pop = st_p.append, st_p.pop
        b_app, b_pop = st_b.append, st_b.pop
        c_app, c_pop = st_c.append, st_c.pop
        for m in _WRAPPER_BRACKETS_RE.finditer(s_fold, pos):
            p = m.start()
            ch = s_fold[p]
            if ch == "(":
                p_app(p)
            elif ch == ")":
                if st_p:
                    op = p_pop()
                    if src_text[op] != s_fold[op]:
                        fw_pairs[op] = p
            elif ch == "[":
                b_app(p)
            elif ch == "]":
                if st_b:
                    op = b_pop()
                    if src_text[op] != s_fold[op]:
                        fw_pairs[op] = p
            elif ch == "{":
                c_app(p)
            elif st_c:
                op = c_pop()
                if src_text[op] != s_fold[op]:
                    fw_pairs[op] = p
        return s_fold, fw_pairs
    st_p = []
    st_b = []
    st_c = []
    p_app, p_pop = st_p.append, st_p.pop
    b_app, b_pop = st_b.append, st_b.pop
    c_app, c_pop = st_c.append, st_c.pop
    scan = _FW_CONTAINER_SCAN_RE.search
    while pos < n:
        m = scan(s_fold, pos)
        if m is None:
            break
        pos = m.start()
        ch = s_fold[pos]
        if ch == '"' or ch == "'":
            pos, _ = _skip_quoted_checked(s_fold, pos)
            continue
        if ch == "(":
            p_app(pos)
        elif ch == ")":
            if st_p:
                op = p_pop()
                if src_text[op] != s_fold[op]:
                    fw_pairs[op] = pos
        elif ch == "[":
            b_app(pos)
        elif ch == "]":
            if st_b:
                op = b_pop()
                if src_text[op] != s_fold[op]:
                    fw_pairs[op] = pos
        elif ch == "{":
            c_app(pos)
        elif st_c:
            op = c_pop()
            if src_text[op] != s_fold[op]:
                fw_pairs[op] = pos
        pos += 1
    return s_fold, fw_pairs


def _resolve_fw_container_span(s_fold, fw_pairs, tokens, starts, ends, idx):
    """Map token `idx` to `(end_tok, op_pos, close_end, tok_hi)` for a matched non-ASCII bracket container, or `None`."""
    if not fw_pairs or idx >= len(tokens):
        return None
    op_pos = starts[idx]
    close_pos = fw_pairs.get(op_pos)
    if close_pos is None:
        tok_end0 = ends[idx]
        while op_pos < tok_end0 and op_pos not in fw_pairs and s_fold[op_pos] in _WRAPPER_NOISE_SET:
            op_pos += 1
        if op_pos >= tok_end0:
            return None
        close_pos = fw_pairs.get(op_pos)
        if close_pos is None:
            return None
    end_t = bisect.bisect_right(starts, close_pos) - 1
    if end_t < idx or end_t >= len(tokens) or tokens[end_t][0] == "unclosed":
        return None
    return end_t + 1, op_pos, close_pos + 1, ends[end_t]


def _check_fw_container_span(
    s_fold,
    op_pos,
    close_end,
    tok_hi,
    vocabulary_lower,
    *,
    _depth=0,
    _fail_out=None,
    _memo=None,
):
    """Validate a cleanly closed non-ASCII container span, preserving prefix-monotonicity across trailing glued chars."""
    if _is_zone_text(s_fold[op_pos:close_end], vocabulary_lower, _depth=_depth, _fail_out=_fail_out, _memo=_memo):
        return True
    if close_end < tok_hi and not all(ch in _WRAPPER_TRAILING_NOISE_SET for ch in s_fold[close_end:tok_hi]):
        if _is_zone_text(s_fold[op_pos:tok_hi], vocabulary_lower, _depth=_depth, _memo=_memo):
            if _fail_out is not None:
                _fail_out.clear()
            return True
    return False


def _fw_container_span_end(
    tokens,
    idx,
    vocabulary_lower=frozenset(),
    *,
    src_text=None,
    starts=None,
    ends=None,
    _depth=0,
    _memo=None,
    _cache=None,
):
    if _depth > 64 or src_text is None or starts is None or ends is None or src_text.isascii():
        return None
    s_fold, fw_pairs = _get_cached_fw_spans(src_text, starts, idx, _cache)
    resolved = _resolve_fw_container_span(s_fold, fw_pairs, tokens, starts, ends, idx)
    if resolved is None:
        return None
    end_tok, op_pos, close_end, tok_hi = resolved
    fw_span_ok = _cache.setdefault("fw_span_ok", {}) if _cache is not None else None
    if fw_span_ok is not None and (idx, end_tok) in fw_span_ok:
        return end_tok if fw_span_ok[(idx, end_tok)] else None
    fw_barriers = _cache.setdefault("fw_fail_barriers", []) if _cache is not None else None
    if fw_barriers is not None and not _cache.get("has_zone_xml", True):
        fb_pos = bisect.bisect_right(fw_barriers, idx)
        if fb_pos < len(fw_barriers) and fw_barriers[fb_pos] < end_tok:
            fw_span_ok[(idx, end_tok)] = False
            return None
    hard_data = _get_cached_hard_barriers(
        tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
    )
    fast_fw = _fw_span_fast_xml_result(
        s_fold, op_pos, close_end, tok_hi, tokens, idx, end_tok, vocabulary_lower,
        src_text=src_text, starts=starts, ends=ends, hard_barriers=hard_data, _memo=_memo, _cache=_cache,
    )
    if fast_fw is not None:
        if fw_span_ok is not None:
            fw_span_ok[(idx, end_tok)] = fast_fw
        return end_tok if fast_fw else None
    if _has_hard_barrier_in_span(hard_data, idx, end_tok):
        if fw_span_ok is not None:
            fw_span_ok[(idx, end_tok)] = False
        return None
    if fw_barriers is not None:
        fb_pos = bisect.bisect_right(fw_barriers, idx)
        if fb_pos < len(fw_barriers) and fw_barriers[fb_pos] < end_tok:
            fw_span_ok[(idx, end_tok)] = False
            return None
    fw_fail = [] if fw_barriers is not None else None
    ok_fw = _check_fw_container_span(
        s_fold, op_pos, close_end, tok_hi, vocabulary_lower, _depth=_depth + 1, _fail_out=fw_fail, _memo=_memo
    )
    if fw_span_ok is not None:
        fw_span_ok[(idx, end_tok)] = ok_fw
    if ok_fw:
        return end_tok
    if fw_barriers is not None:
        if fw_fail:
            fail_t = bisect.bisect_right(starts, op_pos + fw_fail[0]) - 1
            if fail_t > idx:
                bisect.insort(fw_barriers, fail_t)
        elif end_tok - 1 > idx:
            bisect.insort(fw_barriers, end_tok - 1)
    return None


_POSIX_ANGLE_FOLLOW_STOP = _ZSPACE_SET | frozenset(">.;!?)]}")


def _flatten_matched_angles(text):
    """Replace matched non-quoted `<` and `>` outside POSIX `<...>offset` tokens with spaces in a single O(n) pass."""
    if "<" not in text or ">" not in text:
        return text
    n = len(text)
    stack = []
    matched = []
    pos = 0
    while pos < n:
        m = _ANGLE_OR_QUOTE_RE.search(text, pos)
        if not m:
            break
        pos = m.start()
        ch = text[pos]
        if ch in ("'", '"'):
            pos = _skip_quoted(text, pos)
            continue
        if ch == "<":
            gt = text.find(">", pos + 1, pos + 16)
            if (
                gt != -1
                and gt + 1 < n
                and text[gt + 1] not in _POSIX_ANGLE_FOLLOW_STOP
                and _POSIX_ANGLE_TZ_BODY_RE.match(text, pos)
            ):
                pos = gt + 1
                continue
            stack.append(pos)
        elif stack:
            matched.append(stack.pop())
            matched.append(pos)
        pos += 1
    if not matched:
        return text
    chars = list(text)
    for idx in matched:
        chars[idx] = " "
    return "".join(chars)


_UNSIGNED_OFFSET_CLOCK = re.compile(
    rf"^{_ZSPACE_NON_ASCII}*(?:\d+:\d+(?::\d+)*|\d{{4}}){_ZSPACE_NON_ASCII}*$",
    re.ASCII,
)


def _is_unsigned_clock_text(text, *, _memo=None):
    if _memo is not None:
        mkey = ("uc", text)
        if mkey in _memo:
            return _memo[mkey]
    folded = _fold_fullwidth_cached(text, _memo)
    if folded.isascii() and "\\" not in folded and _ASCII_DIGIT_RE.search(folded) is None:
        if _memo is not None:
            _memo[("uc", text)] = False
        return False
    s = _peel_quotes_and_wrappers(folded, _memo=_memo)
    stripped = _zstrip(s.rstrip(")]}>.;!?"))
    if stripped != s:
        s = _peel_quotes_and_wrappers(stripped, _memo=_memo)
    inner = _zstrip(s.rstrip(")]}>.;!?"))
    if inner and inner[-1] in ("'", '"') and not _is_full_quoted(inner):
        inner = _zstrip(inner.rstrip("\"'").rstrip(")]}>.;!?"))
    if inner and inner[0] in ("'", '"') and not _is_full_quoted(inner):
        inner = _zstrip(inner.lstrip("\"'"))
    res = bool(inner) and bool(_UNSIGNED_OFFSET_CLOCK.match(inner))
    if _memo is not None:
        _memo[("uc", text)] = res
    return res


def _is_unsigned_clock_offset(tok, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    tk, tr = tok
    if tk in ("other", "quoted", "unknown"):
        return _is_unsigned_clock_text(tr, _memo=_memo)
    if tk == "unclosed":
        return _is_unsigned_clock_text(tr[1:], _memo=_memo)
    if tk in ("array", "object"):
        return _is_zone_json_container(tr, vocabulary_lower, allow_unsigned_clock=True, _depth=_depth, _memo=_memo)
    return False


def _dump_json_value(val):
    """Serialize decoded `_JSON` pairs/arrays back to JSON text iteratively (preserving duplicate keys)."""
    out = []
    stack = [(False, val)]
    while stack:
        is_raw, item = stack.pop()
        if is_raw:
            out.append(item)
            continue
        if isinstance(item, list):
            if item and isinstance(item[0], tuple):
                out.append("{")
                stack.append((True, "}"))
                for idx in range(len(item) - 1, -1, -1):
                    k, v = item[idx]
                    stack.append((False, v))
                    stack.append((True, f"{json.dumps(k)}: "))
                    if idx > 0:
                        stack.append((True, ", "))
            else:
                out.append("[")
                stack.append((True, "]"))
                for idx in range(len(item) - 1, -1, -1):
                    stack.append((False, item[idx]))
                    if idx > 0:
                        stack.append((True, ", "))
        else:
            out.append(json.dumps(item))
    return "".join(out)


def _compute_angle_closes(text):
    stack = []
    pairs = {}
    for m in _ANGLE_ONLY_RE.finditer(text):
        idx = m.start()
        if text[idx] == "<":
            stack.append(idx)
        elif stack:
            pairs[stack.pop()] = idx
    return pairs


def _is_angle_zone_checked(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Return `(is_zone, fail_char_offset)` for an angle-bracketed zone token/span."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False, 0
    raw_f = raw if raw.isascii() else _fold_fullwidth_cached(raw, _memo)
    lead = len(raw_f) - len(raw_f.lstrip(_ZSPACE_CHARS))
    s = raw_f.strip(_ZSPACE_CHARS)
    if not s.startswith("<") or ">" not in s:
        return False, lead
    xml_fail = []
    xml_res = _check_xml_meta_tags(s, vocabulary_lower, _depth=_depth + 1, _fail_out=xml_fail, _memo=_memo)
    if xml_res is not None:
        return (True, -1) if xml_res else (False, lead + (xml_fail[0] if xml_fail else 0))
    pairs = _compute_angle_closes(s)
    trans_end, trans_start = _compute_transparent_xml_spans(
        s, vocabulary_lower, include_empty_meta=False, skip_quoted=True, _memo=_memo
    )
    zspace_set = _ZSPACE_SET
    noise_set = _WRAPPER_NOISE_SET
    tnoise_set = _WRAPPER_TRAILING_NOISE_SET
    lo, hi = 0, len(s) - 1
    peeled = False
    while lo < hi:
        while lo <= hi:
            ch_l = s[lo]
            if ch_l in zspace_set:
                lo += 1
                continue
            if peeled:
                if trans_end and lo in trans_end and trans_end[lo] <= hi + 1:
                    lo = trans_end[lo]
                    continue
                if ch_l in noise_set and ch_l != "<":
                    lo += 1
                    continue
            break
        while lo <= hi:
            ch_r = s[hi]
            if ch_r in zspace_set:
                hi -= 1
                continue
            if peeled:
                if trans_start and hi in trans_start and trans_start[hi] >= lo:
                    hi = trans_start[hi] - 1
                    continue
                if ch_r in tnoise_set and ch_r != ">":
                    hi -= 1
                    continue
            break
        if (
            lo < hi
            and s[lo] == "<"
            and pairs.get(lo) == hi
            and not (trans_end and lo in trans_end and trans_end[lo] <= hi + 1)
        ):
            peeled = True
            lo += 1
            hi -= 1
            continue
        break
    if peeled:
        slice_str = s[lo:hi + 1]
        in_lead = len(slice_str) - len(slice_str.lstrip(_ZSPACE_CHARS))
        inside = slice_str.strip(_ZSPACE_CHARS)
        if not inside:
            return False, lead + lo
        fail_out = []
        if _is_zone_text(inside, vocabulary_lower, _depth=_depth + 1, _fail_out=fail_out, _memo=_memo):
            return True, -1
        rel_fail = fail_out[0] if fail_out else 0
        return False, lead + lo + in_lead + rel_fail
    gt = pairs.get(0)
    if gt is None or gt <= 1:
        return False, lead
    inside_slice = s[1:gt]
    in_lead = len(inside_slice) - len(inside_slice.lstrip(_ZSPACE_CHARS))
    inside = inside_slice.strip(_ZSPACE_CHARS)
    if not inside:
        return False, lead + 1
    inside_meta = _clean_meta_key(inside).lower()
    if inside_meta in _ZONE_META_KEYS and inside_meta not in vocabulary_lower:
        rest = s[gt + 1:].strip(_ZSPACE_CHARS + ".;!?)]}><")
        if not rest or _is_empty_wrapper(rest):
            return False, lead + gt + 1
        if _is_unsigned_clock_text(rest, _memo=_memo):
            return True, -1
        fail_out = []
        if _is_zone_text(rest, vocabulary_lower, _depth=_depth + 1, _fail_out=fail_out, _memo=_memo):
            return True, -1
        return False, lead + gt + 1 + (fail_out[0] if fail_out else 0)
    fail_out = []
    if not _is_zone_text(inside, vocabulary_lower, _depth=_depth + 1, _fail_out=fail_out, _memo=_memo):
        return False, lead + 1 + in_lead + (fail_out[0] if fail_out else 0)
    rest = s[gt + 1:].strip(_ZSPACE_CHARS + ".;!?)]}>")
    if not rest or _is_empty_wrapper(rest):
        return True, -1
    if _ANGLE_REST_DIGITS.fullmatch(rest):
        return True, -1
    fail_out2 = []
    if _is_zone_text(rest, vocabulary_lower, _depth=_depth + 1, _fail_out=fail_out2, _memo=_memo):
        return True, -1
    return False, lead + gt + 1 + (fail_out2[0] if fail_out2 else 0)


def _is_angle_zone(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    return _is_angle_zone_checked(raw, vocabulary_lower, _depth=_depth, _memo=_memo)[0]


def _compute_token_angle_ends(tokens, start):
    """Map each multi-token unclosed-`<` (including all 7 Unicode angle pairs) opener token index >= `start` to its matching closing `end` index in O(n)."""
    ends = {}
    stack = []
    stack_append = stack.append
    stack_pop = stack.pop
    u_open = _UNICODE_ANGLE_OPEN_SET
    u_close = _UNICODE_ANGLE_CLOSE_SET
    for t in range(start, len(tokens)):
        tk, tr = tokens[t]
        if tk == "unclosed":
            stack.clear()
            continue
        if tk != "other" and tk != "opaque_key" and tk != "unknown":
            continue
        if len(tr) == 1:
            if tr == "<" or tr in u_open:
                stack_append((t, True))
            elif tr == ">" or tr in u_close:
                if stack:
                    opener_t, is_first = stack_pop()
                    if is_first and opener_t >= 0:
                        ends[opener_t] = t + 1
            continue
        tr_f = tr if tr.isascii() else _fold_fullwidth_ascii(tr)
        if tr_f == "<":
            stack_append((t, True))
            continue
        if tr_f == ">":
            if stack:
                opener_t, is_first = stack_pop()
                if is_first and opener_t >= 0:
                    ends[opener_t] = t + 1
            continue
        if "<" not in tr_f and ">" not in tr_f:
            continue
        first = tr_f if tr_f[0] == "<" else _zlstrip(tr_f)
        if tk != "unknown" and first and first[0] == "<":
            if ">" not in first:
                c_lt = first.count("<")
                stack_append((t, True))
                for _ in range(c_lt - 1):
                    stack_append((t, False))
                continue
            local_depth = 0
            closed_inside = False
            for ch in first:
                if ch == "<":
                    local_depth += 1
                elif ch == ">":
                    local_depth -= 1
                    if local_depth == 0:
                        closed_inside = True
                        break
            if not closed_inside and local_depth > 0:
                for i_ch in range(local_depth):
                    stack_append((t, i_ch == 0))
                continue
        for ch in tr_f:
            if ch == "<":
                stack_append((-1, False))
            elif ch == ">" and stack:
                opener_t, is_first = stack_pop()
                if is_first and opener_t >= 0:
                    ends[opener_t] = t + 1
    return ends


def _angle_zone_span_validate(tokens, idx, end, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Validate multi-token angle span `tokens[idx:end]`, returning `(ok, fail_tok_idx)`."""
    parts = []
    tok_ends = []
    joined_len = 0
    for t in range(idx, end):
        ek, er = tokens[t]
        if ek == "unclosed":
            return False, t
        if ek in ("object", "array"):
            p = _dump_json_value(er)
        elif ek == "key":
            p = (json.dumps(er) if any(c in er for c in _ASCII_SPACE + ",/:=") else er) + ":"
        else:
            p = er.lstrip(_ZSPACE_CHARS) if t == idx else er
        if parts and p != "/" and not parts[-1].endswith("/"):
            parts.append(" ")
            joined_len += 1
        parts.append(p)
        joined_len += len(p)
        tok_ends.append(joined_len)
    joined = "".join(parts)
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    ok, fail_char = _is_angle_zone_checked(joined, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
    if ok:
        return True, -1
    if _memo is not None and _memo.get("_da", 0) != da0:
        return False, -1
    pos = bisect.bisect_right(tok_ends, max(0, fail_char))
    fail_t = idx + min(pos, end - idx - 1)
    while fail_t < end - 1:
        fk, fr = tokens[fail_t]
        if fk == "assign" or (fk == "separator" and fr == "/"):
            fail_t += 1
            continue
        if fk == "other":
            fr_f = fr if fr.isascii() else _fold_fullwidth_cached(fr, _memo)
            if fr_f and ">" not in fr_f and all(ch in _EMPTY_WRAPPER_ASCII_SET for ch in fr_f):
                fail_t += 1
                continue
        break
    return False, fail_t


def _angle_zone_span_end(
    tokens,
    idx,
    vocabulary_lower=frozenset(),
    *,
    src_text=None,
    starts=None,
    ends=None,
    _depth=0,
    _memo=None,
    _cache=None,
):
    """Return end index past a multi-token `<...>` zone span like `<UTC: -05:00>` or `< [\"-05:00\"] >`, or None."""
    if _depth > 64 or idx >= len(tokens):
        if _depth > 64 and _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return None
    tk, tr = tokens[idx]
    if tk not in ("other", "opaque_key"):
        return None
    tr_f = tr if tr.isascii() else _fold_fullwidth_cached(tr, _memo)
    first = tr_f if tr_f and tr_f[0] == "<" else _zlstrip(tr_f)
    if not first.startswith("<"):
        return None
    if _cache is not None:
        end = _get_cached_angle_ends(tokens, idx, _cache).get(idx)
        if end is None:
            return None
        angle_span_ok = _cache.setdefault("angle_span_ok", {})
        if (idx, end) in angle_span_ok:
            return end if angle_span_ok[(idx, end)] else None
        angle_barriers = _cache.setdefault("angle_fail_barriers", [])
        if not _cache.get("has_zone_xml", True):
            b_pos = bisect.bisect_right(angle_barriers, idx)
            if b_pos < len(angle_barriers) and angle_barriers[b_pos] < end:
                angle_span_ok[(idx, end)] = False
                return None
        hard_data = _get_cached_hard_barriers(
            tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
        )
        fast_ang = _angle_span_fast_xml_result(
            tokens, idx, end, vocabulary_lower,
            src_text=src_text, starts=starts, ends=ends, hard_barriers=hard_data, _memo=_memo, _cache=_cache,
        )
        if fast_ang is not None:
            angle_span_ok[(idx, end)] = fast_ang[0]
            if not fast_ang[0] and fast_ang[1] > idx:
                bisect.insort(angle_barriers, fast_ang[1])
            return end if fast_ang[0] else None
        if _has_hard_barrier_in_span(hard_data, idx, end):
            angle_span_ok[(idx, end)] = False
            return None
        b_pos = bisect.bisect_right(angle_barriers, idx)
        if b_pos < len(angle_barriers) and angle_barriers[b_pos] < end:
            angle_span_ok[(idx, end)] = False
            return None
        ok, fail_t = _angle_zone_span_validate(tokens, idx, end, vocabulary_lower, _depth=_depth, _memo=_memo)
        angle_span_ok[(idx, end)] = ok
        if not ok and fail_t > idx:
            bisect.insort(angle_barriers, fail_t)
        return end if ok else None
    depth = 0
    for ch in first:
        if ch == "<":
            depth += 1
        elif ch == ">":
            depth -= 1
            if depth == 0:
                return None
    if depth <= 0:
        return None
    end = idx + 1
    while end < len(tokens) and depth > 0:
        ek, er = tokens[end]
        if ek == "unclosed":
            return None
        if ek not in ("object", "array", "key", "quoted"):
            er_f = er if er.isascii() else _fold_fullwidth_ascii(er)
            for ch in er_f:
                if ch == "<":
                    depth += 1
                elif ch == ">":
                    depth -= 1
                    if depth == 0:
                        break
        end += 1
    if depth != 0:
        return None
    ok, _ = _angle_zone_span_validate(tokens, idx, end, vocabulary_lower, _depth=_depth, _memo=_memo)
    return end if ok else None


def _is_zone_other(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    if _memo is not None:
        mkey = ("zo", raw)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    res = False
    if raw and raw[0] in "+-" and raw.lower() not in vocabulary_lower:
        res = True
    else:
        core = (_zstrip(raw).strip("<>")).lower()
        if core and core in (_LABELS | vocabulary_lower):
            res = False
        elif _ZONE_LIKE_OTHER.match(raw):
            res = True
        elif _is_angle_zone(raw, vocabulary_lower, _depth=_depth, _memo=_memo):
            res = True
        else:
            s = _zlstrip(raw)
            if s.startswith("<"):
                unclosed_inner = _zlstrip(s.lstrip("<"))
                if unclosed_inner and _ZONE_LIKE_OTHER.match(unclosed_inner):
                    res = True
            if not res:
                folded = _fold_fullwidth_ascii(raw)
                if folded != raw:
                    if _depth < 64:
                        res = _is_zone_text(folded, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                    elif _memo is not None:
                        _memo["_da"] = _memo.get("_da", 0) + 1
    if _memo is not None and _depth <= 64 and (res or _memo.get("_da", 0) == da0):
        _memo[("zo", raw)] = res
    return res


def _skip_unclosed_prefix(text, pos, pairs, limit=None, ew_runs=None, _memo=None):
    """Collapse unclosed openers/quotes, escaped quotes/backslashes/openers, empty wrappers, and noise in O(n)."""
    n = len(text) if limit is None else min(len(text), limit)
    if ew_runs is None:
        ew_runs = [None]
    while pos < n:
        ch = text[pos]
        if ch in _WRAPPER_NOISE_SET:
            pos += 1
            continue
        if ch == "\\" and pos + 1 < n:
            nxt = text[pos + 1]
            if nxt in ('"', "'", "\\"):
                pos += 2
                continue
            if nxt in ("(", "[", "{"):
                inner_close = pairs.get(pos + 1)
                if inner_close is None or inner_close >= n:
                    pos += 2
                    continue
                if inner_close == n - 1:
                    pos += 1
                    break
                if inner_close == pos + 2:
                    pos = inner_close + 1
                    continue
                if ew_runs[0] is None:
                    ew_runs[0] = _build_non_empty_wrapper_runs(text, _memo)
                if _is_empty_wrapper_span(ew_runs[0][0], ew_runs[0][1], pos + 2, inner_close):
                    pos = inner_close + 1
                    continue
        if ch in ("(", "[", "{"):
            inner_close = pairs.get(pos)
            if inner_close is None or inner_close >= n:
                pos += 1
                continue
            if inner_close == n - 1:
                break
            if inner_close == pos + 1:
                pos = inner_close + 1
                continue
            if ew_runs[0] is None:
                ew_runs[0] = _build_non_empty_wrapper_runs(text, _memo)
            if _is_empty_wrapper_span(ew_runs[0][0], ew_runs[0][1], pos + 1, inner_close):
                pos = inner_close + 1
                continue
        if ch in ('"', "'"):
            qend, closed = _skip_quoted_checked(text, pos)
            if not closed or qend > n:
                pos += 1
                continue
            if qend == n:
                break
            if qend == pos + 2:
                pos = qend
                continue
            if ew_runs[0] is None:
                ew_runs[0] = _build_non_empty_wrapper_runs(text, _memo)
            if _is_empty_wrapper_span(ew_runs[0][0], ew_runs[0][1], pos + 1, qend - 1):
                pos = qend
                continue
        break
    return pos


def _scan_wrap_interior(text, lo, hi, pairs):
    """Return `(has_nested_opener, has_top_level_delim)` for `text[lo:hi + 1]` in O(top-level tokens)."""
    has_nested = False
    p = lo
    while p <= hi:
        ch = text[p]
        if ch in ("'", '"'):
            qend, closed = _skip_quoted_checked(text, p)
            if closed and qend <= hi + 1:
                p = qend
                continue
            p += 1
            continue
        if ch in ("(", "[", "{"):
            has_nested = True
            close = pairs.get(p)
            if close is not None and close <= hi:
                p = close + 1
                continue
            p += 1
            continue
        if _is_delim(ch):
            if not (
                ch == ":"
                and p > lo
                and p < hi
                and "0" <= text[p - 1] <= "9"
                and "0" <= text[p + 1] <= "9"
            ):
                return has_nested, True
        p += 1
    return has_nested, False


def _split_glued_segments(text, _memo=None):
    """Split a glued opaque token at quote/wrapper boundaries, iteratively flattening nested non-JSON wrappers in O(n)."""
    pairs, empty_q_end, empty_q_start = _get_wrapper_spans(text, _memo)
    open_for_close = {c: o for o, c in pairs.items()}
    ew_runs = [None]
    ew_ascii = _EMPTY_WRAPPER_ASCII_SET
    segs = []
    json_fail_pos = -1
    unclosed_q = set()
    worklist = [(0, len(text))]
    while worklist:
        pos, n = worklist.pop()
        while pos < n:
            ch = text[pos]
            if ch in ("(", "[", "{"):
                close = pairs.get(pos)
                if close is not None and close < n:
                    if ch in ("{", "["):
                        if not (pos < json_fail_pos <= close):
                            is_json, fpos = _is_full_json_value_checked(text, pos, close)
                            if is_json:
                                segs.append(("wrap", text[pos:close + 1]))
                                pos = close + 1
                                continue
                            if fpos >= 0:
                                json_fail_pos = fpos
                    lo_in, hi_in = pos + 1, close - 1
                    kept_json = False
                    while lo_in <= hi_in:
                        ch_l = text[lo_in]
                        if ch_l in ("(", "[", "{"):
                            c_l = pairs.get(lo_in)
                            if c_l == hi_in:
                                if ch_l in ("{", "["):
                                    if not (lo_in < json_fail_pos <= hi_in):
                                        is_json, fpos = _is_full_json_value_checked(text, lo_in, hi_in)
                                        if is_json:
                                            kept_json = True
                                            break
                                        if fpos >= 0:
                                            json_fail_pos = fpos
                                lo_in += 1
                                hi_in -= 1
                                continue
                            if c_l is not None and c_l < hi_in:
                                if c_l == lo_in + 1:
                                    lo_in = c_l + 1
                                    continue
                                ch_a = text[lo_in + 1]
                                ch_b = text[c_l - 1]
                                if not (
                                    (ord(ch_a) < 128 and ch_a not in ew_ascii)
                                    or (ord(ch_b) < 128 and ch_b not in ew_ascii)
                                ):
                                    if ew_runs[0] is None:
                                        ew_runs[0] = _build_non_empty_wrapper_runs(text, _memo)
                                    if _is_empty_wrapper_span(ew_runs[0][0], ew_runs[0][1], lo_in + 1, c_l):
                                        lo_in = c_l + 1
                                        continue
                                # Non-empty matched inner wrapper before `hi_in`: check trailing noise on `hi_in` only.
                            else:
                                lo_in = _skip_unclosed_prefix(text, lo_in, pairs, hi_in + 1, ew_runs, _memo)
                        elif ch_l in _SKIP_UNCLOSED_STARTERS:
                            lo_in = _skip_unclosed_prefix(text, lo_in, pairs, hi_in + 1, ew_runs, _memo)
                        while lo_in <= hi_in:
                            if text[hi_in] in _WRAPPER_TRAILING_NOISE_SET or (
                                text[hi_in] in ")]}" and hi_in not in open_for_close
                            ):
                                hi_in -= 1
                                continue
                            qstart = empty_q_start.get(hi_in)
                            if qstart is not None and qstart > lo_in:
                                hi_in = qstart - 1
                                continue
                            op = open_for_close.get(hi_in)
                            if op is not None and op > lo_in:
                                if ew_runs[0] is None:
                                    ew_runs[0] = _build_non_empty_wrapper_runs(text, _memo)
                                if _is_empty_wrapper_span(ew_runs[0][0], ew_runs[0][1], op + 1, hi_in):
                                    hi_in = op - 1
                                    continue
                            break
                        if lo_in < hi_in and pairs.get(lo_in) == hi_in:
                            if text[lo_in] in ("{", "["):
                                if not (lo_in < json_fail_pos <= hi_in):
                                    is_json, fpos = _is_full_json_value_checked(text, lo_in, hi_in)
                                    if is_json:
                                        kept_json = True
                                        break
                                    if fpos >= 0:
                                        json_fail_pos = fpos
                            lo_in += 1
                            hi_in -= 1
                            continue
                        break
                    if lo_in <= hi_in:
                        if kept_json:
                            segs.append(("wrap", text[lo_in:hi_in + 1]))
                        else:
                            has_nested, has_delim = _scan_wrap_interior(text, lo_in, hi_in, pairs)
                            if has_nested and not has_delim:
                                if close + 1 < n:
                                    worklist.append((close + 1, n))
                                worklist.append((lo_in, hi_in + 1))
                                break
                            segs.append(("wrap", _zstrip(text[lo_in:hi_in + 1])))
                    else:
                        segs.append(("wrap", ""))
                    pos = close + 1
                else:
                    pos = _skip_unclosed_prefix(text, pos + 1, pairs, n, ew_runs)
                    if pos >= n:
                        break
                    if text[pos] not in ("(", "[", "{", '"', "'"):
                        end = pos + 1
                        while end < n and text[end] not in ("(", "[", "{", '"', "'"):
                            end += 1
                        if end == n:
                            segs.append(("unclosed", _zstrip(text[pos:n])))
                            break
                        segs.append(("plain", _zstrip(text[pos:end])))
                        pos = end
            elif ch in ('"', "'"):
                if ch in unclosed_q:
                    end, closed = len(text), False
                else:
                    end, closed = _skip_quoted_checked(text, pos)
                    if not closed:
                        unclosed_q.add(ch)
                if closed and end <= n:
                    segs.append(("quote", text[pos:end]))
                    pos = end
                else:
                    pos = _skip_unclosed_prefix(text, pos + 1, pairs, n, ew_runs)
                    if pos >= n:
                        break
                    if text[pos] not in ("(", "[", "{", '"', "'"):
                        end2 = pos + 1
                        while end2 < n and text[end2] not in ("(", "[", "{", '"', "'"):
                            end2 += 1
                        if end2 == n:
                            segs.append(("unclosed", _zstrip(text[pos:n])))
                            break
                        segs.append(("plain", _zstrip(text[pos:end2])))
                        pos = end2
            else:
                end = pos + 1
                while end < n and text[end] not in ("(", "[", "{", '"', "'"):
                    end += 1
                segs.append(("plain", _zstrip(text[pos:end])))
                pos = end
    return segs


def _is_zone_glued(r, vocabulary_lower, _depth, *, allow_unsigned_clock=False, allow_digit_tail=False, _memo=None):
    if _memo is not None:
        mkey = ("zg", r, allow_unsigned_clock, allow_digit_tail)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    segs = _split_glued_segments(r, _memo)
    if not segs:
        if _memo is not None and _depth <= 64:
            _memo[("zg", r, allow_unsigned_clock, allow_digit_tail)] = False
        return False
    if len(segs) == 1 and segs[0][0] == "plain":
        res = bool(
            _BAD_ZONE_RE.fullmatch(r)
            or _is_zone_other(r, vocabulary_lower, _depth=_depth, _memo=_memo)
            or (allow_unsigned_clock and _is_unsigned_clock_text(r, _memo=_memo))
            or (allow_digit_tail and _is_digit_tail_text(r, vocabulary_lower, _depth=_depth, _memo=_memo))
        )
        if _memo is not None and _depth <= 64 and (res or _memo.get("_da", 0) == da0):
            _memo[("zg", r, allow_unsigned_clock, allow_digit_tail)] = res
        return res
    saw_quote_zone = False
    saw_nonzone_plain_after_quote = False
    seen_false = set()
    seen_meta = set()
    allow_u = allow_unsigned_clock
    allow_d = allow_digit_tail
    res = None
    for kind, content in segs:
        if kind == "quote":
            inner = _zstrip(_fold_fullwidth_ascii(_unquote_json(content)))
            if _is_empty_wrapper(inner):
                continue
            if (allow_u and _is_unsigned_clock_text(inner, _memo=_memo)) or (
                allow_d and _is_digit_tail_text(inner, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            ):
                saw_quote_zone = True
                allow_u = False
                allow_d = False
                continue
            if inner in seen_false:
                allow_u = False
                allow_d = False
                continue
            if inner in seen_meta:
                allow_u = True
                allow_d = False
                continue
            inner_meta = _clean_meta_key(inner, _memo=_memo).lower()
            if inner_meta in _ZONE_META_KEYS and inner_meta not in vocabulary_lower:
                seen_meta.add(inner)
                allow_u = True
                allow_d = False
                continue
            if _is_zone_text(inner, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                saw_quote_zone = True
                allow_u = False
                allow_d = False
            else:
                seen_false.add(inner)
                allow_u = False
                allow_d = False
        elif kind in ("unclosed", "wrap"):
            if _is_empty_wrapper(content):
                continue
            if (allow_u and _is_unsigned_clock_text(content, _memo=_memo)) or (
                allow_d and _is_digit_tail_text(content, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            ):
                res = True
                break
            if content in seen_false:
                allow_u = False
                allow_d = False
                continue
            if _is_zone_text(content, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                res = True
                break
            seen_false.add(content)
            allow_u = False
            allow_d = False
        else:
            if not content or all(ch in _WRAPPER_NOISE_SET for ch in content):
                continue
            if (allow_u and _is_unsigned_clock_text(content, _memo=_memo)) or (
                allow_d and _is_digit_tail_text(content, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            ):
                res = True
                break
            if content in seen_false:
                allow_u = False
                allow_d = False
                if saw_quote_zone:
                    saw_nonzone_plain_after_quote = True
                continue
            if content in seen_meta:
                allow_u = True
                allow_d = False
                continue
            stripped_meta = _clean_meta_key(content, _memo=_memo).lower()
            if stripped_meta in _ZONE_META_KEYS and stripped_meta not in vocabulary_lower:
                seen_meta.add(content)
                allow_u = True
                allow_d = False
                continue
            if _is_zone_text(content, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                res = True
                break
            seen_false.add(content)
            allow_u = False
            allow_d = False
            if saw_quote_zone:
                saw_nonzone_plain_after_quote = True
    if res is None:
        res = saw_quote_zone and not saw_nonzone_plain_after_quote
    if _memo is not None and _depth <= 64 and (res or _memo.get("_da", 0) == da0):
        _memo[("zg", r, allow_unsigned_clock, allow_digit_tail)] = res
    return res


def _is_simple_zone_or_bad(text, vocabulary_lower=frozenset()):
    low = text.lower()
    if low in (_LABELS | vocabulary_lower):
        return False
    return text.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(text) or bool(_BAD_ZONE_RE.fullmatch(text))


def _classify_compound_text(raw, peeled, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Classify `raw` / `peeled` once: `'meta_simple'`, `'meta_compound'`, `'zone'`, `'simple_zone'`, `'non_zone_compound'`, or `None`."""
    if _memo is not None:
        mkey = ("cc", raw, peeled)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    lowered = peeled.lower()
    res = None
    if lowered in _ZONE_META_KEYS and lowered not in vocabulary_lower:
        res = "meta_simple"
    else:
        ckind = _parse_compound_zone_name(peeled, vocabulary_lower, _depth=_depth, _memo=_memo)
        if ckind == "meta":
            res = "meta_compound"
        elif ckind == "zone":
            res = "zone"
        elif _COMPOUND_NAME_RE.fullmatch(raw) or (
            _COMPOUND_NAME_RE.fullmatch(peeled)
            and peeled == _zstrip(_strip_trailing_assign_ops(_peel_quotes_and_wrappers(_fold_fullwidth_ascii(raw))))
        ):
            res = "simple_zone" if _is_simple_zone_or_bad(peeled, vocabulary_lower) else "non_zone_compound"
    if _memo is not None and _depth <= 64 and (res is not None or _memo.get("_da", 0) == da0):
        _memo[("cc", raw, peeled)] = res
    return res


def _is_zone_opaque_key(raw, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    stripped = raw.strip(_ZSPACE_CHARS)
    lhs = _strip_trailing_assign_ops(stripped).strip(_ZSPACE_CHARS)
    if not lhs or lhs == stripped:
        return False
    return _is_zone_text(lhs, vocabulary_lower, _depth=_depth + 1, _memo=_memo)


def _classify_token_key(tokens, idx, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Single-evaluation classifier for `tokens[idx]`: returns `(status, next_idx, allow_digit_tail)` or `None`.

    `status` is one of `'meta'`, `'zone'`, `'non_zone_compound'`.
    """
    tk, tr = tokens[idx]
    if tk == "key":
        key_raw = _decode_key_raw(tr)
        peeled = _clean_meta_key(key_raw, _memo=_memo)
        ckind = _classify_compound_text(key_raw, peeled, vocabulary_lower, _depth=_depth, _memo=_memo)
        if ckind == "meta_simple":
            return "meta", idx + 1, False
        if ckind == "meta_compound":
            return "meta", idx + 1, _zone_key_takes_digit_tail(peeled)
        if ckind in ("zone", "simple_zone"):
            return "zone", idx + 1, _zone_key_takes_digit_tail(key_raw)
        if ckind == "non_zone_compound":
            return "non_zone_compound", None, False
        return None
    if tk == "opaque_key":
        lhs = _strip_trailing_assign_ops(tr.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
        peeled = _clean_meta_key(lhs, _memo=_memo)
        ckind = _classify_compound_text(lhs, peeled, vocabulary_lower, _depth=_depth, _memo=_memo)
        if ckind == "meta_simple":
            return "meta", idx + 1, False
        if ckind == "meta_compound":
            return "meta", idx + 1, _zone_key_takes_digit_tail(peeled)
        if ckind in ("zone", "simple_zone"):
            return "zone", idx + 1, _zone_key_takes_digit_tail(lhs)
        if ckind == "non_zone_compound":
            return "non_zone_compound", None, False
        return None
    if tk == "array":
        arr_str = _extract_wrapped_array_string(tr)
        if arr_str is None:
            return None
        peeled = _clean_meta_key(arr_str, _memo=_memo)
        lowered = peeled.lower()
        has_assign = idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign"
        if lowered in _ZONE_META_KEYS and lowered not in vocabulary_lower:
            return "meta", (idx + 2 if has_assign else idx + 1), False
        if has_assign:
            ckind = _classify_compound_text(arr_str, peeled, vocabulary_lower, _depth=_depth, _memo=_memo)
            if ckind == "meta_compound":
                return "meta", idx + 2, _zone_key_takes_digit_tail(peeled)
            if ckind in ("zone", "simple_zone"):
                return "zone", idx + 2, _zone_key_takes_digit_tail(peeled)
            if ckind == "non_zone_compound":
                return "non_zone_compound", None, False
        return None
    if tk in ("word", "quoted", "other", "unknown"):
        if tk == "other" and tr and tr[0] in "+-0123456789":
            return None
        cand_raw = tr
        if tk in ("unknown", "other"):
            arr_s = _extract_wrapped_array_from_text(tr, _memo=_memo)
            if arr_s is not None:
                cand_raw = arr_s
        peeled = _clean_meta_key(cand_raw, _memo=_memo)
        lowered = peeled.lower()
        has_assign = idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign"
        if lowered in _ZONE_META_KEYS and lowered not in vocabulary_lower:
            return "meta", (idx + 2 if has_assign else idx + 1), False
        if tk == "word" or has_assign:
            ckind = _classify_compound_text(cand_raw, peeled, vocabulary_lower, _depth=_depth, _memo=_memo)
            if ckind == "meta_compound":
                return ("meta", idx + 2, _zone_key_takes_digit_tail(peeled)) if has_assign else ("non_zone_compound", None, False)
            if ckind in ("zone", "simple_zone"):
                return "zone", (idx + 2 if has_assign else idx + 1), _zone_key_takes_digit_tail(peeled)
            if ckind == "non_zone_compound":
                return "non_zone_compound", None, False
    return None


def _meta_key_next_idx(tokens, idx, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """If `tokens[idx]` is a `_ZONE_META_KEYS` or compound meta-key, return `(next_idx, allow_digit_tail)` else None."""
    classified = _classify_token_key(tokens, idx, vocabulary_lower, _depth=_depth, _memo=_memo)
    if classified is not None and classified[0] == "meta":
        return classified[1], classified[2]
    return None


def _is_zone_text(text, vocabulary_lower=frozenset(), *, _depth=0, _fail_out=None, _memo=None):
    """Return True iff `text` (after peeling outer quotes/wrappers) tokenizes into non-empty zone-like tokens only."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False
    if _memo is None:
        _memo = {}
    if _fail_out is None:
        mkey = ("zt", text)
        if mkey in _memo:
            return _memo[mkey]
    elif ("zt", text) in _memo and _memo[("zt", text)] is True:
        return True
    da0 = _memo.get("_da", 0)

    def _ret(val, fail_pos=None):
        if _fail_out is not None and not val and fail_pos is not None:
            _fail_out.append(fail_pos)
        if val or (_fail_out is None and _memo.get("_da", 0) == da0):
            _memo[("zt", text)] = val
        return val

    folded = _fold_fullwidth_cached(text, _memo)
    if len(folded) >= 64 and folded.isascii() and _HAS_ZONE_SIGNAL_ASCII_RE.search(folded) is None:
        if _fail_out is not None:
            m_nf = _NON_EMPTY_WRAPPER_ASCII_RUN_RE.search(folded)
            if m_nf is not None:
                return _ret(False, m_nf.start())
            gt_i = folded.find(">")
            return _ret(False, gt_i if gt_i >= 0 else len(folded) - 1)
        return _ret(False)
    s_fast = _zstrip(folded)
    if s_fast and "\\" not in s_fast and "<" not in s_fast:
        while _is_full_quoted(s_fast):
            s_fast = _zstrip(s_fast[1:-1])
        if len(s_fast) >= 2 and s_fast[0] == "{" and s_fast[-1] == "}":
            k_j = 1
            n_sf = len(s_fast)
            while k_j < n_sf - 1 and s_fast[k_j] in _ASCII_SPACE:
                k_j += 1
            if k_j < n_sf and (s_fast[k_j] == '"' or s_fast[k_j] == "}"):
                try:
                    jval, jend = _JSON.raw_decode(s_fast, 0)
                except (ValueError, RecursionError):
                    jval, jend = None, -1
                if jend == n_sf:
                    ok = _is_zone_json_container(jval, vocabulary_lower, _depth=_depth, _memo=_memo)
                    return _ret(True) if ok else _ret(False, 0)
    inner_off = 0
    if _fail_out is not None:
        off1 = []
        inner = _peel_quotes_and_wrappers(
            folded, preserve_json_array=True, _memo=_memo, _lo_out=off1, vocabulary_lower=vocabulary_lower
        )
        inner_off += off1[0]
    else:
        inner = _peel_quotes_and_wrappers(
            folded, preserve_json_array=True, _memo=_memo, vocabulary_lower=vocabulary_lower
        )
    if not inner:
        return _ret(False)
    if _fail_out is not None:
        off2 = []
        inner_meta, peeled_meta, peeled_zone_key = _peel_meta_wrappers(
            inner, vocabulary_lower, _memo=_memo, _lo_out=off2
        )
        inner_off += off2[0]
    else:
        inner_meta, peeled_meta, peeled_zone_key = _peel_meta_wrappers(inner, vocabulary_lower, _memo=_memo)
    if inner_meta is not inner:
        if _fail_out is not None:
            off3 = []
            inner = _peel_quotes_and_wrappers(
                inner_meta, preserve_json_array=True, _memo=_memo, _lo_out=off3, vocabulary_lower=vocabulary_lower
            )
            inner_off += off3[0]
        else:
            inner = _peel_quotes_and_wrappers(
                inner_meta, preserve_json_array=True, _memo=_memo, vocabulary_lower=vocabulary_lower
            )
    if inner and "<" in inner and ">" in inner:
        if _fail_out is not None:
            off_tx = []
            stripped_tx = _strip_outer_transparent_xml(inner, vocabulary_lower, _memo=_memo, _lo_out=off_tx)
            if stripped_tx is not inner:
                inner_off += off_tx[0]
                off_tx2 = []
                inner = _peel_quotes_and_wrappers(
                    stripped_tx, preserve_json_array=True, _memo=_memo, _lo_out=off_tx2, vocabulary_lower=vocabulary_lower
                )
                inner_off += off_tx2[0]
        else:
            stripped_tx = _strip_outer_transparent_xml(inner, vocabulary_lower, _memo=_memo)
            if stripped_tx is not inner:
                inner = _peel_quotes_and_wrappers(
                    stripped_tx, preserve_json_array=True, _memo=_memo, vocabulary_lower=vocabulary_lower
                )
    if not inner:
        return _ret(peeled_zone_key and not peeled_meta)
    xml_fail = [] if _fail_out is not None else None
    xml_res = _check_xml_meta_tags(inner, vocabulary_lower, _depth=_depth + 1, _fail_out=xml_fail, _memo=_memo)
    if xml_res is True:
        return _ret(True)
    if xml_res is False:
        skip_xml_false = False
        if inner[0] in ("(", "[", "{"):
            pclose0 = _compute_matching_closes(inner, _memo).get(0)
            if pclose0 is not None and pclose0 < len(inner) - 1:
                skip_xml_false = True
        if not skip_xml_false:
            return _ret(False, (inner_off + xml_fail[0]) if xml_fail else None)
    if _CLOCK_LABEL.match(inner):
        return _ret(False)
    if _POSIX_TZ_RULED.fullmatch(inner):
        return _ret(True)
    if "<" in inner and ">" in inner:
        if inner[0] in ("{", "["):
            try:
                jval, jend = _JSON.raw_decode(inner, 0)
            except (ValueError, RecursionError):
                jval, jend = None, -1
            if (
                0 < jend < len(inner)
                and not _is_delim(inner[jend])
                and _is_zone_json_container(jval, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            ):
                return _ret(True)
        if inner[0] in ("(", "[", "{"):
            close_map = _compute_matching_closes(inner, _memo)
            close_get = close_map.get
            pclose_c = close_get(0)
            if pclose_c is not None and 1 < pclose_c < len(inner) - 1 and inner[pclose_c + 1] in (",", "/"):
                if _is_zone_text(inner[:pclose_c + 1], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                    return _ret(True)
            g_lo, g_hi = 0, len(inner) - 1
            peeled_glued = False
            glued_all_inert = True
            zspace_set = _ZSPACE_SET
            delim_set = _DELIM_SET
            inert_glued = _INERT_GLUED_CHARS
            ascii_space = _ASCII_SPACE
            json_arr_starters = _JSON_ARR_STARTERS
            g_json_fail_pos = -1
            while g_lo < g_hi and inner[g_lo] in ("(", "[", "{"):
                pclose = close_get(g_lo)
                if pclose is None or pclose <= g_lo + 1:
                    break
                if pclose == g_hi:
                    ch_g = inner[g_lo]
                    if ch_g in ("{", "[") and not (g_lo < g_json_fail_pos <= g_hi):
                        k_g = g_lo + 1
                        while k_g < g_hi and inner[k_g] in ascii_space:
                            k_g += 1
                        if k_g <= g_hi and (
                            (ch_g == "{" and (inner[k_g] == '"' or inner[k_g] == "}"))
                            or (ch_g == "[" and inner[k_g] in json_arr_starters)
                        ):
                            is_j, j_fpos = _is_full_json_value_checked(inner, g_lo, g_hi)
                            if is_j:
                                break
                            if j_fpos >= 0:
                                g_json_fail_pos = j_fpos
                    g_lo += 1
                    g_hi -= 1
                    while g_lo <= g_hi and inner[g_lo] in zspace_set:
                        g_lo += 1
                    while g_lo <= g_hi and inner[g_hi] in zspace_set:
                        g_hi -= 1
                    continue
                if pclose < g_hi:
                    c_next = inner[pclose + 1]
                    if c_next not in delim_set:
                        if pclose + 1 == g_hi:
                            ch_g = inner[g_lo]
                            if ch_g in ("{", "[") and not (g_lo < g_json_fail_pos <= pclose):
                                k_g = g_lo + 1
                                while k_g < pclose and inner[k_g] in ascii_space:
                                    k_g += 1
                                if k_g <= pclose and (
                                    (ch_g == "{" and (inner[k_g] == '"' or inner[k_g] == "}"))
                                    or (ch_g == "[" and inner[k_g] in json_arr_starters)
                                ):
                                    is_j, j_fpos = _is_full_json_value_checked(inner, g_lo, pclose)
                                    if is_j:
                                        peeled_glued = True
                                        if glued_all_inert and c_next not in inert_glued:
                                            glued_all_inert = False
                                        g_hi = pclose
                                        break
                                    if j_fpos >= 0:
                                        g_json_fail_pos = j_fpos
                            peeled_glued = True
                            if glued_all_inert and c_next not in inert_glued:
                                glued_all_inert = False
                            g_lo += 1
                            g_hi = pclose - 1
                            if g_lo <= g_hi and (inner[g_lo] in zspace_set or inner[g_hi] in zspace_set):
                                while g_lo <= g_hi and inner[g_lo] in zspace_set:
                                    g_lo += 1
                                while g_lo <= g_hi and inner[g_hi] in zspace_set:
                                    g_hi -= 1
                            continue
                        has_zsp = False
                        suf_inert = glued_all_inert
                        for sp_i in range(pclose + 1, g_hi + 1):
                            ch_sp = inner[sp_i]
                            if ch_sp in zspace_set:
                                has_zsp = True
                                break
                            if suf_inert and ch_sp not in inert_glued:
                                suf_inert = False
                        if not has_zsp:
                            ch_g = inner[g_lo]
                            if ch_g in ("{", "[") and not (g_lo < g_json_fail_pos <= pclose):
                                k_g = g_lo + 1
                                while k_g < pclose and inner[k_g] in ascii_space:
                                    k_g += 1
                                if k_g <= pclose and (
                                    (ch_g == "{" and (inner[k_g] == '"' or inner[k_g] == "}"))
                                    or (ch_g == "[" and inner[k_g] in json_arr_starters)
                                ):
                                    is_j, j_fpos = _is_full_json_value_checked(inner, g_lo, pclose)
                                    if is_j:
                                        peeled_glued = True
                                        if not suf_inert:
                                            glued_all_inert = False
                                        g_hi = pclose
                                        break
                                    if j_fpos >= 0:
                                        g_json_fail_pos = j_fpos
                            peeled_glued = True
                            if not suf_inert:
                                glued_all_inert = False
                            g_lo += 1
                            g_hi = pclose - 1
                            while g_lo <= g_hi and inner[g_lo] in zspace_set:
                                g_lo += 1
                            while g_lo <= g_hi and inner[g_hi] in zspace_set:
                                g_hi -= 1
                            continue
                break
            if peeled_glued and g_lo <= g_hi:
                if _is_zone_text(inner[g_lo:g_hi + 1], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                    return _ret(True)
                if glued_all_inert:
                    return _ret(False)
        if not any(ch in _ZSPACE_SET for ch in inner) and (
            _OFFSET_PREFIX_RE.match(inner) or _POSIX_ANGLE_TZ_BODY_RE.match(inner)
        ):
            return _ret(True)
        # Check leading meta/zone prefix before an unquoted XML meta-tag sequence (e.g. `tz: <tz>-05:00</tz>`).
        lt_pos = -1
        scan_p = 0
        n_in = len(inner)
        while scan_p < n_in:
            msq = _ANGLE_OR_QUOTE_RE.search(inner, scan_p)
            if msq is None:
                break
            q_i = msq.start()
            ch_q = inner[q_i]
            if ch_q in ('"', "'"):
                scan_p = _skip_quoted(inner, q_i)
                continue
            if ch_q == "<":
                lt_pos = q_i
                break
            scan_p = q_i + 1
        if lt_pos > 0:
            xml_prefix = _zstrip(inner[:lt_pos])
            if xml_prefix:
                xml_rest_str = inner[lt_pos:]
                rest_xml_fail = [] if _fail_out is not None else None
                xml_rest = _check_xml_meta_tags(
                    xml_rest_str, vocabulary_lower, _depth=_depth + 1, _fail_out=rest_xml_fail, _memo=_memo
                )
                if xml_rest is not None:
                    if xml_rest:
                        if _is_zone_text(xml_prefix + " -05:00", vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                            return _ret(True)
                    else:
                        scanned_rest = _scan_xml_meta_tags(xml_rest_str, vocabulary_lower, _memo=_memo)
                        is_empty_rest_xml = (
                            scanned_rest is not None
                            and not scanned_rest[0]
                            and not scanned_rest[1]
                            and not scanned_rest[2]
                        )
                        if is_empty_rest_xml:
                            if _is_zone_text(xml_prefix, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                                return _ret(True)
                        elif (
                            (scanned_rest is None or not scanned_rest[2])
                            and _is_zone_text(xml_prefix + " -05:00", vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                        ):
                            return _ret(False, inner_off + lt_pos + (rest_xml_fail[0] if rest_xml_fail else 0))
    if "<" in inner and ">" in inner:
        inner_clean = _blank_transparent_xml(inner, vocabulary_lower, include_empty_meta=True, _memo=_memo)
    else:
        inner_clean = inner
    flat_inner = _flatten_matched_angles(inner_clean)
    sub, sub_starts = _tokens_with_starts(flat_inner)
    if not sub:
        return _ret(peeled_zone_key and not peeled_meta)
    saw_zone = peeled_zone_key
    need_meta_value = peeled_meta
    allow_unsigned_next = peeled_meta or peeled_zone_key
    allow_digit_tail_next = False
    last_meta_start = 0
    idx = 0
    while idx < len(sub):
        iana_end = _iana_zone_end(sub, idx, vocabulary_lower, _depth=_depth, _memo=_memo)
        if iana_end is not None:
            saw_zone = True
            need_meta_value = False
            last_k, last_r = sub[iana_end - 1]
            if last_k == "key":
                allow_unsigned_next = True
                allow_digit_tail_next = _zone_key_takes_digit_tail(_decode_key_raw(last_r))
            elif last_k == "opaque_key":
                lhs_last = _strip_trailing_assign_ops(last_r.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
                allow_unsigned_next = True
                allow_digit_tail_next = _zone_key_takes_digit_tail(lhs_last)
            elif iana_end < len(sub) and sub[iana_end][0] == "assign":
                allow_unsigned_next = True
                allow_digit_tail_next = False
            else:
                allow_unsigned_next = False
                allow_digit_tail_next = False
            idx = iana_end
            continue
        if _is_bad_zone_pair(sub, idx):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 2
            continue
        k, r = sub[idx]
        key_raw = _decode_key_raw(r) if k == "key" else r
        if k == "word" and r in ("NaN", "Infinity") and r.lower() not in vocabulary_lower:
            if allow_unsigned_next:
                saw_zone = True
                need_meta_value = False
                allow_unsigned_next = False
                allow_digit_tail_next = False
            idx += 1
            continue
        if (
            k in ("assign", "separator")
            or _is_empty_wrapper_token(sub[idx])
            or (k == "key" and _is_empty_wrapper(key_raw))
            or (
                k == "opaque_key"
                and _is_empty_wrapper(_strip_trailing_assign_ops(r.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS))
            )
        ):
            if k == "assign" and saw_zone:
                allow_unsigned_next = True
            idx += 1
            continue
        if k in ("array", "object"):
            if _is_zone_json_container(
                r,
                vocabulary_lower,
                allow_unsigned_clock=allow_unsigned_next,
                allow_digit_tail=allow_digit_tail_next,
                _depth=_depth,
                _memo=_memo,
            ):
                saw_zone = True
                need_meta_value = False
                allow_unsigned_next = False
                allow_digit_tail_next = False
                idx += 1
                continue
            if k == "array":
                meta_info = _meta_key_next_idx(sub, idx, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                if meta_info is not None:
                    meta_next, meta_digit_tail = meta_info
                    need_meta_value = True
                    allow_unsigned_next = True
                    allow_digit_tail_next = meta_digit_tail
                    last_meta_start = sub_starts[idx]
                    idx = meta_next
                    continue
            return _ret(False, inner_off + sub_starts[idx])
        if allow_unsigned_next and _is_unsigned_clock_offset(sub[idx], vocabulary_lower, _depth=_depth, _memo=_memo):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        if allow_digit_tail_next and _is_iana_offset_tail(sub[idx], vocabulary_lower, _depth=_depth, _memo=_memo):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        classified = _classify_token_key(sub, idx, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
        if classified is not None:
            cstatus, cnext, cdigit = classified
            if cstatus == "meta":
                need_meta_value = True
                allow_unsigned_next = True
                allow_digit_tail_next = cdigit
                last_meta_start = sub_starts[idx]
                idx = cnext
                continue
            if cstatus == "zone":
                saw_zone = True
                need_meta_value = False
                if k in ("key", "opaque_key"):
                    allow_unsigned_next = True
                    allow_digit_tail_next = cdigit
                    idx += 1
                else:
                    allow_unsigned_next = cnext > idx + 1
                    allow_digit_tail_next = cdigit if cnext > idx + 1 else False
                    idx = cnext
                continue
            if cstatus == "non_zone_compound":
                return _ret(False, inner_off + sub_starts[idx])
        if k == "annotation":
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        if k == "unknown":
            if not _is_zone_glued(
                r,
                vocabulary_lower,
                _depth,
                allow_unsigned_clock=allow_unsigned_next,
                allow_digit_tail=allow_digit_tail_next,
                _memo=_memo,
            ):
                return _ret(False, inner_off + sub_starts[idx])
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        if k == "other" and _is_zone_other(r, vocabulary_lower, _depth=_depth, _memo=_memo):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        if k == "key" and key_raw.lower() not in (_LABELS | vocabulary_lower) and _is_zone_text(
            key_raw, vocabulary_lower, _depth=_depth + 1, _memo=_memo
        ):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = True
            allow_digit_tail_next = _zone_key_takes_digit_tail(key_raw)
            idx += 1
            continue
        if k == "opaque_key" and _is_zone_opaque_key(r, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
            lhs = _strip_trailing_assign_ops(r.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = True
            allow_digit_tail_next = _zone_key_takes_digit_tail(lhs)
            idx += 1
            continue
        if k == "quoted" and _is_zone_text(r, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        if k == "unclosed" and _is_zone_text(r[1:], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
            saw_zone = True
            need_meta_value = False
            allow_unsigned_next = False
            allow_digit_tail_next = False
            idx += 1
            continue
        return _ret(False, inner_off + sub_starts[idx])
    if saw_zone and not need_meta_value:
        return _ret(True)
    return _ret(False, inner_off + (last_meta_start if need_meta_value else (sub_starts[-1] if sub_starts else 0)))


def _is_quoted_zone_token(raw, vocabulary_lower=frozenset(), *, _memo=None):
    return _is_zone_text(raw, vocabulary_lower, _memo=_memo)


def _is_zone_json_container(
    root,
    vocabulary_lower=frozenset(),
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
    _memo=None,
):
    """Iteratively validate a decoded JSON object/array tree for pure zone claims in O(n) with zero JSON recursion."""
    if _depth > 64 or not isinstance(root, list) or not root:
        if _depth > 64 and _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False
    if isinstance(root[0], tuple):
        for entry in root:
            if not isinstance(entry, tuple) or len(entry) != 2 or not isinstance(entry[0], str):
                return False
            ek = entry[0]
            if ek in _LABELS or (ek.isascii() and ek.strip(_ZSPACE_ASCII_CHARS).lower() in _LABELS):
                return False
    if _memo is None:
        _memo = {}
    labels_or_vocab = _LABELS | vocabulary_lower
    empty_ids, wrapped_str = _precompute_json_tree_info(root)
    if id(root) in empty_ids:
        return False
    saw_zone = False
    stack = [(root, allow_unsigned_clock, allow_digit_tail)]
    while stack:
        cur, allow_u, allow_d = stack.pop()
        if cur is None:
            continue
        if isinstance(cur, (int, float)) and not isinstance(cur, bool):
            if allow_u or cur < 0:
                saw_zone = True
                continue
            return False
        if isinstance(cur, str):
            s = _zstrip(cur)
            if _is_empty_wrapper(s):
                continue
            if (
                _is_zone_text(s, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                or (allow_u and _is_unsigned_clock_text(s, _memo=_memo))
                or (allow_d and _is_digit_tail_text(s, vocabulary_lower, _depth=_depth + 1, _memo=_memo))
            ):
                saw_zone = True
                continue
            return False
        if isinstance(cur, list):
            if not cur or id(cur) in empty_ids:
                continue
            if isinstance(cur[0], tuple):
                for entry in cur:
                    if not isinstance(entry, tuple) or len(entry) != 2:
                        return False
                    k, v = entry
                    if not isinstance(k, str):
                        return False
                    k_clean = _zstrip(_fold_fullwidth_cached(k, _memo))
                    k_peeled = _clean_meta_key(k_clean, _memo=_memo)
                    k_lower = k_peeled.lower()
                    if k_clean.lower() in labels_or_vocab or k_lower in labels_or_vocab:
                        return False
                    if _is_empty_wrapper(k):
                        stack.append((v, allow_u, allow_d))
                    else:
                        ckind = _classify_compound_text(k_clean, k_peeled, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                        if ckind == "meta_simple":
                            stack.append((v, True, False))
                        elif ckind == "meta_compound":
                            stack.append((v, True, _zone_key_takes_digit_tail(k_peeled)))
                        elif ckind in ("zone", "simple_zone"):
                            saw_zone = True
                            stack.append((v, True, _zone_key_takes_digit_tail(k_clean)))
                        elif ckind == "non_zone_compound":
                            return False
                        elif _is_zone_text(k, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                            saw_zone = True
                            stack.append((v, True, _zone_key_takes_digit_tail(k_clean)))
                        else:
                            return False
            else:
                elt_allow_u = allow_u
                elt_allow_d = allow_d
                to_push = []
                for elt in cur:
                    if (
                        elt is None
                        or (isinstance(elt, str) and _is_empty_wrapper(elt))
                        or (isinstance(elt, list) and id(elt) in empty_ids)
                    ):
                        continue
                    meta_str = (
                        elt
                        if isinstance(elt, str)
                        else (wrapped_str.get(id(elt)) if isinstance(elt, list) else None)
                    )
                    if meta_str is not None:
                        m_clean = _zstrip(_fold_fullwidth_cached(meta_str, _memo))
                        m_peeled = _clean_meta_key(m_clean, _memo=_memo)
                        ckind = _classify_compound_text(m_clean, m_peeled, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                        if ckind == "meta_simple":
                            elt_allow_u = True
                            elt_allow_d = False
                            continue
                        if ckind == "meta_compound":
                            elt_allow_u = True
                            elt_allow_d = _zone_key_takes_digit_tail(m_peeled)
                            continue
                        if ckind in ("zone", "simple_zone"):
                            saw_zone = True
                            elt_allow_u = True
                            elt_allow_d = _zone_key_takes_digit_tail(m_clean)
                            continue
                        if ckind == "non_zone_compound":
                            return False
                        if (elt_allow_u and _is_unsigned_clock_text(m_clean, _memo=_memo)) or (
                            elt_allow_d and _is_digit_tail_text(m_clean, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                        ):
                            saw_zone = True
                            elt_allow_u = allow_u
                            elt_allow_d = allow_d
                            continue
                        if _is_zone_text(m_clean, vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                            saw_zone = True
                            elt_allow_u = True
                            elt_allow_d = _zone_key_takes_digit_tail(m_clean)
                            continue
                        return False
                    to_push.append((elt, elt_allow_u, elt_allow_d))
                    elt_allow_u = allow_u
                    elt_allow_d = allow_d
                for item in reversed(to_push):
                    stack.append(item)
            continue
        return False
    return saw_zone


def _is_zone_object(pairs, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Return True iff decoded JSON object `pairs` contains only zone-claim entries (never labels/non-zone claims)."""
    return _is_zone_json_container(pairs, vocabulary_lower, _depth=_depth, _memo=_memo)


def _is_zone_array(arr, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    return _is_zone_json_container(arr, vocabulary_lower, _depth=_depth, _memo=_memo)


def _is_digit_tail_text(text, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    if _memo is not None:
        mkey = ("dt", text)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    folded = _fold_fullwidth_cached(text, _memo)
    if folded.isascii() and "\\" not in folded and _ASCII_DIGIT_RE.search(folded) is None:
        if _memo is not None and _depth <= 64:
            _memo[("dt", text)] = False
        return False
    inner = _peel_quotes_and_wrappers(folded, _memo=_memo)
    m = _IANA_OFFSET_DIGITS.match(inner)
    if not m:
        if _memo is not None and _depth <= 64:
            _memo[("dt", text)] = False
        return False
    rest = inner[m.end():].strip(_ZSPACE_CHARS + "\"'()[]{}.;!?<>")
    res = True if not rest else _is_zone_text(rest, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
    if _memo is not None and _depth <= 64 and (res or _memo.get("_da", 0) == da0):
        _memo[("dt", text)] = res
    return res


def _is_iana_offset_tail(tok, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    tk, tr = tok
    if tk in ("other", "unknown", "quoted"):
        return _is_digit_tail_text(tr, vocabulary_lower, _depth=_depth, _memo=_memo)
    if tk == "unclosed":
        return _is_digit_tail_text(tr[1:], vocabulary_lower, _depth=_depth, _memo=_memo)
    if tk in ("array", "object"):
        return _is_zone_json_container(
            tr, vocabulary_lower, allow_unsigned_clock=True, allow_digit_tail=True, _depth=_depth, _memo=_memo
        )
    return False


def _iana_zone_end(tokens, idx, vocabulary_lower=frozenset(), *, _depth=0, _memo=None):
    """Return the index past an IANA timezone sequence like `America/New_York` or `\"America\"/New_York`, or None."""
    if idx + 2 >= len(tokens) or tokens[idx + 1] != ("separator", "/"):
        return None
    first_kind, first_raw = tokens[idx]
    if first_kind not in ("word", "other", "quoted"):
        return None
    if first_kind == "other" and first_raw.isascii() and ">" not in first_raw:
        area_name = first_raw.lstrip(_ZSPACE_ASCII_CHARS + ".)]};!?<>([{").rstrip(_ZSPACE_ASCII_CHARS)
        if not area_name:
            return None
        if area_name[0] in ("'", '"', "[", "(", "{"):
            area_name = _peel_quotes_and_wrappers(area_name)
        if area_name.lower() not in _IANA_AREAS:
            return None
        area_s = first_raw.lstrip(_ZSPACE_ASCII_CHARS)
        angle_wrapped = area_s.startswith("<") and not area_s.startswith("<>")
    else:
        area_raw = _unquote_json(first_raw) if first_kind == "quoted" else _zstrip(first_raw)
        if not area_raw.isascii():
            area_raw = _zstrip(_fold_fullwidth_ascii(area_raw))
        if ">" in area_raw:
            xml_m = _XML_META_TAG_OPEN.match(area_raw)
            if xml_m and xml_m.group(1).lower() not in vocabulary_lower:
                area_raw = _zstrip(area_raw[xml_m.end():])
        angle_wrapped = first_kind == "other" and area_raw.startswith("<") and not area_raw.startswith("<>")
        area_name = _zstrip(area_raw.lstrip(_ZSPACE_CHARS + ".)]};!?<>([{")) if first_kind == "other" else area_raw
        if first_kind == "other" and area_name and area_name[0] in ("'", '"', "[", "(", "{"):
            area_name = _peel_quotes_and_wrappers(area_name)
        if area_name.lower() not in _IANA_AREAS:
            return None
    city_kind, city_raw = tokens[idx + 2]
    if city_kind not in ("word", "other", "unknown", "annotation", "key", "opaque_key", "quoted"):
        return None
    if city_kind == "quoted":
        city_unq = _fold_fullwidth_ascii(_unquote_json(city_raw)).strip(_ZSPACE_CHARS)
        if not city_unq or city_unq.lower() in (_LABELS | vocabulary_lower):
            return None
    elif city_kind == "word":
        if _fold_fullwidth_ascii(city_raw).strip(_ZSPACE_CHARS).lower() in (_LABELS | vocabulary_lower):
            return None
    elif city_kind == "key":
        if _fold_fullwidth_ascii(_decode_key_raw(city_raw)).strip(_ZSPACE_CHARS).lower() in (_LABELS | vocabulary_lower):
            return None
    elif city_kind == "other":
        city_folded = _fold_fullwidth_ascii(city_raw).strip(_ZSPACE_CHARS + "<>\"'[]()").lower()
        if not city_folded or city_folded in (_LABELS | vocabulary_lower):
            return None
    end = idx + 3
    if (
        city_kind not in ("key", "opaque_key")
        and not (angle_wrapped and ">" in _fold_fullwidth_ascii(str(city_raw)))
        and end + 1 < len(tokens)
        and tokens[end] == ("separator", "/")
        and (
            (tokens[end + 1][0] == "word" and tokens[end + 1][1].lower() not in (_LABELS | vocabulary_lower))
            or (
                tokens[end + 1][0] == "quoted"
                and bool(_unquote_json(tokens[end + 1][1]).strip(_ZSPACE_CHARS))
                and _unquote_json(tokens[end + 1][1]).strip(_ZSPACE_CHARS).lower() not in (_LABELS | vocabulary_lower)
            )
            or tokens[end + 1][0] in ("other", "unknown", "annotation")
            or (
                tokens[end + 1][0] == "key"
                and bool(_IANA_OFFSET_STEM.search(_fold_fullwidth_ascii(_decode_key_raw(tokens[end + 1][1]))))
            )
            or (
                tokens[end + 1][0] == "opaque_key"
                and bool(_IANA_OFFSET_STEM.search(_strip_trailing_assign_ops(_fold_fullwidth_ascii(tokens[end + 1][1]).strip()).strip()))
            )
        )
    ):
        end += 2
    last_kind, last_raw = tokens[end - 1]
    if (
        last_kind == "key"
        and _IANA_OFFSET_STEM.search(_fold_fullwidth_ascii(_decode_key_raw(last_raw)))
        and end < len(tokens)
        and _is_iana_offset_tail(tokens[end], vocabulary_lower, _depth=_depth, _memo=_memo)
    ):
        end += 1
    elif (
        last_kind == "opaque_key"
        and _IANA_OFFSET_STEM.search(_strip_trailing_assign_ops(_fold_fullwidth_ascii(last_raw).strip()).strip())
        and end < len(tokens)
        and _is_iana_offset_tail(tokens[end], vocabulary_lower, _depth=_depth, _memo=_memo)
    ):
        end += 1
    elif (
        last_kind in ("other", "word", "unknown", "quoted")
        and _IANA_OFFSET_STEM.search(_fold_fullwidth_ascii(_unquote_json(last_raw) if last_kind == "quoted" else last_raw))
        and end + 1 < len(tokens)
        and tokens[end][0] == "assign"
        and tokens[end][1].strip() == ":"
        and _is_iana_offset_tail(tokens[end + 1], vocabulary_lower, _depth=_depth, _memo=_memo)
    ):
        end += 2
    return end


def _is_bad_zone_continuation(tok):
    if tok[0] == "other":
        s = _zlstrip(tok[1])
        if s[:1] in _SIGN_UNAMBIG_CHARS:
            return True
        if s[:1] in _DASH_BEFORE_DIGIT_CHARS and len(s) > 1:
            d = _fold_fullwidth_ascii(s[1])
            return d.isascii() and d.isdigit()
        return False
    return tok[0] == "unknown" and tok[1].startswith("(")


def _is_bad_zone_pair(tokens, idx):
    if idx + 1 >= len(tokens) or tokens[idx][0] != "word":
        return False
    word_up = tokens[idx][1].upper()
    if word_up not in ("UTC", "GMT", "UT", "Z"):
        return False
    if _is_real_assignment(tokens, idx + 1):
        return False
    nxt = tokens[idx + 1]
    if word_up == "UT":
        return nxt[0] == "other" and _is_bad_zone_continuation(nxt)
    return _is_bad_zone_continuation(nxt)


def _would_set_in_unsupported(tokens, idx, vocabulary_lower):
    """Return True iff executing `tokens[idx]` in the main loop (at top level) sets `in_unsupported = True`."""
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "key":
        return tok_raw.lower() not in _LABELS
    if tok_kind == "opaque_key" or tok_kind == "assign":
        return True
    if idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign":
        return True
    if tok_kind == "word":
        if _is_bad_zone_pair(tokens, idx):
            return False
        lowered = tok_raw.lower()
        return lowered not in _LABELS and lowered not in vocabulary_lower
    if tok_kind == "quoted":
        name = _unquote(tok_raw)
        lowered = name.lower()
        if lowered not in _LABELS and lowered not in vocabulary_lower and _COMPOUND_NAME_RE.fullmatch(name):
            return True
    return False


def _is_span_barrier(tokens, idx, vocabulary_lower, *, _memo=None):
    """Return True if executing `tokens[idx]` at top level sets `in_unsupported` or could emit a claim."""
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "key" or tok_kind == "object" or tok_kind == "opaque_key" or tok_kind == "assign":
        return True
    if idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign":
        return True
    if tok_kind == "word":
        if not _is_bad_zone_pair(tokens, idx) or tok_raw.lower() in vocabulary_lower:
            return True
        return False
    if tok_kind == "quoted":
        name = _unquote(tok_raw)
        lowered = name.lower()
        if lowered in _LABELS or lowered in vocabulary_lower:
            return True
        if _COMPOUND_NAME_RE.fullmatch(name):
            return True
        if "{" in tok_raw or _LABEL_WORD.search(tok_raw):
            return True
        if not _is_empty_wrapper_token(tokens[idx]) and not _is_quoted_zone_token(
            tok_raw, vocabulary_lower, _memo=_memo
        ):
            return True
    return False


def _get_cached_barriers(tokens, vocabulary_lower, _cache=None, *, _memo=None):
    if _cache is not None:
        barriers = _cache.get("barriers")
        if barriers is not None:
            return barriers
    n = len(tokens)
    barriers = []
    barriers_append = barriers.append
    quoted_memo = {}
    for t in range(n):
        tok_kind, tok_raw = tokens[t]
        if tok_kind == "key" or tok_kind == "object" or tok_kind == "opaque_key" or tok_kind == "assign":
            barriers_append(t)
        elif t + 1 < n and tokens[t + 1][0] == "assign":
            barriers_append(t)
        elif tok_kind == "word":
            if not _is_bad_zone_pair(tokens, t) or tok_raw.lower() in vocabulary_lower:
                barriers_append(t)
        elif tok_kind == "quoted":
            res = quoted_memo.get(tok_raw)
            if res is None:
                name = _unquote(tok_raw)
                lowered = name.lower()
                if (
                    lowered in _LABELS
                    or lowered in vocabulary_lower
                    or _COMPOUND_NAME_RE.fullmatch(name) is not None
                    or "{" in tok_raw
                    or _LABEL_WORD.search(tok_raw) is not None
                    or (
                        not _is_empty_wrapper_token(tokens[t])
                        and not _is_quoted_zone_token(tok_raw, vocabulary_lower, _memo=_memo)
                    )
                ):
                    res = True
                else:
                    res = False
                quoted_memo[tok_raw] = res
            if res:
                barriers_append(t)
    if _cache is not None:
        _cache["barriers"] = barriers
    return barriers


def _span_has_barrier(tokens, j, end, vocabulary_lower, _cache=None, *, _memo=None):
    if _cache is not None and "barriers" in _cache:
        barriers = _cache["barriers"]
        bp = bisect.bisect_left(barriers, j)
        return bp < len(barriers) and barriers[bp] < end
    if end - j <= 16:
        for t in range(j, end):
            if _is_span_barrier(tokens, t, vocabulary_lower, _memo=_memo):
                return True
        return False
    barriers = _get_cached_barriers(tokens, vocabulary_lower, _cache, _memo=_memo)
    bp = bisect.bisect_left(barriers, j)
    return bp < len(barriers) and barriers[bp] < end


def _compute_hard_nonzone_barriers(
    tokens, vocabulary_lower, *, src_text=None, starts=None, ends=None, _memo=None, _cache=None
):
    """Return `(tok_scope, hard_by_scope, all_hard)` mapping each token to its innermost enclosing
    zone-attr XML span start (or -1), per-scope hard barrier indices, and all hard barrier indices."""
    n_toks = len(tokens)
    xml_intervals = []
    if src_text is not None and starts is not None and ends is not None:
        _, span_end_by_char, span_info, _ = _get_cached_xml_spans(
            src_text, starts, 0, vocabulary_lower, _memo=_memo, _cache=_cache
        )
        if span_end_by_char:
            xml_intervals = sorted(
                (lt_i, end_i) for lt_i, end_i in span_end_by_char.items() if span_info[lt_i][0]
            )
    all_hard = []
    all_hard_append = all_hard.append
    if xml_intervals and starts is not None:
        tok_scope = [-1] * n_toks
        hard_by_scope = {}
        iv_idx = 0
        n_iv = len(xml_intervals)
        active = []
        for t in range(n_toks):
            t_start = starts[t]
            while active and active[-1][1] <= t_start:
                active.pop()
            while iv_idx < n_iv and xml_intervals[iv_idx][0] <= t_start:
                lt_i, end_i = xml_intervals[iv_idx]
                iv_idx += 1
                if end_i > t_start:
                    active.append((lt_i, end_i))
            if active:
                tok_scope[t] = active[-1][0]
    else:
        tok_scope = None
        hard_by_scope = None
    quoted_hard = {}
    labels = _LABELS
    for t, tok in enumerate(tokens):
        tk, tr = tok
        if tk == "other" or tk == "separator" or tk == "assign" or tk == "annotation" or tk == "unknown" or tk == "opaque_key":
            continue
        is_hard = False
        if tk == "instant" or tk == "unclosed":
            is_hard = True
        elif tk == "word":
            if tr.lower() in labels:
                is_hard = True
        elif tk == "key":
            if _decode_key_raw(tr).lower() in labels:
                is_hard = True
        elif tk == "object" or tk == "array":
            if not _is_empty_json_container(tr):
                if not (
                    (tk == "array" and _meta_key_next_idx(tokens, t, vocabulary_lower, _memo=_memo) is not None)
                    or _is_zone_json_container(
                        tr, vocabulary_lower, allow_unsigned_clock=True, allow_digit_tail=True, _memo=_memo
                    )
                ):
                    is_hard = True
        elif tk == "quoted":
            cached_q = quoted_hard.get(tr)
            if cached_q is None:
                unq = (
                    _zstrip(tr[1:-1])
                    if len(tr) >= 2 and tr[0] == tr[-1] and (tr[0] == "'" or tr[0] == '"')
                    else _zstrip(_unquote(tr))
                )
                if unq.lower() in labels or (unq and "0" <= unq[0] <= "9" and _INSTANT.match(unq) is not None):
                    cached_q = True
                elif (
                    len(unq) >= 6
                    and unq[0] == "{"
                    and unq[-1] == "}"
                    and unq[1] == '"'
                    and unq.isascii()
                    and "\\" not in unq
                    and "<" not in unq
                ):
                    q2 = unq.find('"', 2)
                    jend = -1
                    if q2 > 2 and unq[2:q2].lower() in labels:
                        try:
                            _, jend = _JSON.raw_decode(unq, 0)
                        except (ValueError, RecursionError):
                            jend = -1
                    if jend == len(unq):
                        cached_q = True
                    else:
                        cached_q = not _is_empty_wrapper_token(tok, _memo=_memo) and not _is_zone_text(
                            tr, vocabulary_lower, _memo=_memo
                        )
                elif (
                    ("{" in tr or _CLOCK_WORD.search(tr) is not None)
                    and not _is_empty_wrapper_token(tok, _memo=_memo)
                    and not _is_zone_text(tr, vocabulary_lower, _memo=_memo)
                ):
                    cached_q = True
                else:
                    cached_q = False
                quoted_hard[tr] = cached_q
            is_hard = cached_q
        if is_hard:
            all_hard_append(t)
            if tok_scope is not None:
                sc = tok_scope[t]
                bucket = hard_by_scope.get(sc)
                if bucket is None:
                    hard_by_scope[sc] = [t]
                else:
                    bucket.append(t)
    return tok_scope, hard_by_scope, all_hard


def _get_cached_hard_barriers(
    tokens, vocabulary_lower, *, src_text=None, starts=None, ends=None, _memo=None, _cache=None
):
    if src_text is None or starts is None or ends is None:
        return None
    if _cache is not None:
        data = _cache.get("hard_barriers")
        if data is None:
            data = _compute_hard_nonzone_barriers(
                tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
            )
            _cache["hard_barriers"] = data
        return data
    return _compute_hard_nonzone_barriers(
        tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
    )


def _has_hard_barrier_in_span(hard_data, j, end):
    """Return True in O(log n) iff a hard non-zone barrier at the same zone-attr XML scope falls strictly inside `(j, end)`."""
    if hard_data is None:
        return False
    tok_scope, hard_by_scope, all_hard = hard_data
    bucket = all_hard if tok_scope is None else hard_by_scope.get(tok_scope[j])
    if not bucket:
        return False
    pos = bisect.bisect_right(bucket, j)
    return pos < len(bucket) and bucket[pos] < end


def _has_any_hard_barrier_in_span(hard_data, j, end):
    """Return True in O(log n) iff any hard non-zone barrier (at any scope) falls strictly inside `(j, end)`."""
    if hard_data is None:
        return False
    all_hard = hard_data[2]
    if not all_hard:
        return False
    pos = bisect.bisect_right(all_hard, j)
    return pos < len(all_hard) and all_hard[pos] < end


def _compute_unquoted_angle_closes(text):
    """Map matched non-quoted `<` -> `>` character indices in a single O(n) pass."""
    if "<" not in text or ">" not in text:
        return {}
    if '"' not in text and "'" not in text:
        return _compute_angle_closes(text)
    stack = []
    stack_append = stack.append
    stack_pop = stack.pop
    pairs = {}
    for m in _UNQUOTED_ANGLE_TOKEN_RE.finditer(text):
        start = m.start()
        if m.end() - start > 1:
            continue
        ch = text[start]
        if ch == "<":
            stack_append(start)
        elif ch == ">":
            if stack:
                pairs[stack_pop()] = start
        else:
            stack.clear()
            break
    return pairs


def _get_cached_unquoted_angle_closes(s_fold, _cache):
    data = _cache.get("unquoted_angle_closes")
    if data is None:
        data = _compute_unquoted_angle_closes(s_fold)
        _cache["unquoted_angle_closes"] = data
    return data


def _get_cached_wrap_closes(s_fold, _cache):
    data = _cache.get("wrap_closes")
    if data is None:
        data = _compute_wrapper_spans(s_fold, compute_empty_quotes=False)[0]
        _cache["wrap_closes"] = data
    return data


def _fast_xml_container_check(
    s_fold,
    lo,
    hi,
    xml_end_by_char,
    xml_span_info,
    wrap_pairs,
    angle_pairs,
    vocabulary_lower,
    memo,
    trans_end_by_char=None,
    fail_out=None,
):
    """Check in O(1)/amortized O(n) whether `s_fold[lo:hi + 1]` peels to a pure precomputed XML meta-tag sequence.

    Returns `True` (valid zone XML), `False` (invalid pure XML), or `None` (not a pure XML sequence).
    """
    if not xml_end_by_char or lo > hi:
        return None
    zspace_set = _ZSPACE_SET
    noise_set = _WRAPPER_NOISE_SET
    tnoise_set = _WRAPPER_TRAILING_NOISE_SET
    ew_all_set = _EMPTY_WRAPPER_ALL_SET
    while lo <= hi and s_fold[lo] in zspace_set:
        lo += 1
    while lo <= hi and s_fold[hi] in zspace_set:
        hi -= 1
    if lo > hi:
        return None
    key0 = (lo, hi)
    if key0 in memo:
        return memo[key0]

    def _eval_xml_seq(seq_lo, seq_hi):
        p = seq_lo
        saw_any = False
        comb_za = False
        comb_zl = False
        comb_leaf = False
        comb_all = True
        has_trailing = False
        not_xml = False
        inner_wraps = None
        while p <= seq_hi:
            before_ws = p
            while p <= seq_hi and s_fold[p] in zspace_set:
                p += 1
            if p > seq_hi:
                break
            if saw_any and s_fold[p] in tnoise_set:
                t_scan = p + 1
                while t_scan <= seq_hi and s_fold[t_scan] in tnoise_set:
                    t_scan += 1
                if t_scan > seq_hi:
                    break
            glued_after_tag = saw_any and p == before_ws
            if s_fold[p] == "<":
                if p in xml_end_by_char:
                    q = xml_end_by_char[p]
                    if q <= seq_hi + 1:
                        info = xml_span_info[p]
                        comb_za |= info[0]
                        comb_zl |= info[3]
                        if info[1]:
                            comb_leaf = True
                            comb_all &= info[2]
                        saw_any = True
                        p = q
                        continue
                if trans_end_by_char and p in trans_end_by_char:
                    tq = trans_end_by_char[p]
                    if tq <= seq_hi + 1:
                        p = tq
                        continue
            if s_fold[p] in ew_all_set:
                scan_p = p
                while scan_p <= seq_hi and scan_p not in xml_end_by_char:
                    if trans_end_by_char and scan_p in trans_end_by_char and trans_end_by_char[scan_p] <= seq_hi + 1:
                        scan_p = trans_end_by_char[scan_p]
                        continue
                    ch_s = s_fold[scan_p]
                    if ch_s in ew_all_set:
                        if ch_s in ("(", "[", "{"):
                            wc = wrap_pairs.get(scan_p)
                            if wc is not None and scan_p + 1 < wc <= seq_hi:
                                if inner_wraps is None:
                                    inner_wraps = [(scan_p + 1, wc - 1)]
                                else:
                                    inner_wraps.append((scan_p + 1, wc - 1))
                        elif ch_s == "<":
                            ac = angle_pairs.get(scan_p)
                            if ac is not None and scan_p + 1 < ac <= seq_hi:
                                if inner_wraps is None:
                                    inner_wraps = [(scan_p + 1, ac - 1)]
                                else:
                                    inner_wraps.append((scan_p + 1, ac - 1))
                        scan_p += 1
                        continue
                    break
                if scan_p > seq_hi:
                    if saw_any:
                        break
                    not_xml = True
                    break
                if s_fold[scan_p] == "<" and scan_p in xml_end_by_char:
                    q = xml_end_by_char[scan_p]
                    if q <= seq_hi + 1:
                        info = xml_span_info[scan_p]
                        comb_za |= info[0]
                        comb_zl |= info[3]
                        if info[1]:
                            comb_leaf = True
                            comb_all &= info[2]
                        saw_any = True
                        p = q
                        continue
                p = scan_p
            if glued_after_tag:
                has_trailing = True
                break
            not_xml = True
            break
        if not saw_any:
            return None
        if comb_za or comb_zl or (not not_xml and comb_leaf and comb_all):
            return True
        if not_xml or has_trailing:
            if inner_wraps is not None and p <= seq_hi:
                ch_p = s_fold[p]
                can_memo_none = True
                if "a" <= ch_p <= "z" or "A" <= ch_p <= "Z" or ch_p == "_":
                    mp = _NAME_HEAD.match(s_fold, p, seq_hi + 1)
                    if mp:
                        wp = mp.group(0)
                        wpl = wp.lower()
                        if wpl in _ZONE_META_KEYS or wp.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(wp):
                            can_memo_none = False
                if can_memo_none:
                    for w_lo, w_hi in inner_wraps:
                        if w_lo <= p <= w_hi:
                            while w_lo <= w_hi and s_fold[w_lo] in zspace_set:
                                w_lo += 1
                            while w_lo <= w_hi and s_fold[w_hi] in zspace_set:
                                w_hi -= 1
                            if w_lo <= w_hi and (w_lo, w_hi) not in memo:
                                memo[(w_lo, w_hi)] = None
            return None
        return False

    visited = None
    glued_saved = None
    glued_all_inert = True
    delim_set = _DELIM_SET
    inert_glued = _INERT_GLUED_CHARS
    wrap_get = wrap_pairs.get
    angle_get = angle_pairs.get
    while lo < hi:
        if s_fold[lo] in zspace_set:
            while lo <= hi and s_fold[lo] in zspace_set:
                lo += 1
        if lo <= hi and s_fold[hi] in zspace_set:
            while lo <= hi and s_fold[hi] in zspace_set:
                hi -= 1
        if lo >= hi:
            break
        if glued_saved is None:
            cur = (lo, hi)
            if cur != key0:
                if cur in memo:
                    res = memo[cur]
                    memo[key0] = res
                    if visited is not None:
                        for v in visited:
                            memo[v] = res
                    if res is False and fail_out is not None:
                        fail_out.append(lo)
                    return res
                if visited is None:
                    visited = [cur]
                else:
                    visited.append(cur)
        progressed_noise = False
        while lo < hi:
            ch_l = s_fold[lo]
            if trans_end_by_char and lo in trans_end_by_char and trans_end_by_char[lo] <= hi + 1:
                lo = trans_end_by_char[lo]
                progressed_noise = True
                continue
            if ch_l in noise_set and ch_l != "<":
                lo += 1
                progressed_noise = True
                continue
            break
        while lo < hi:
            ch_r = s_fold[hi]
            if ch_r in tnoise_set and ch_r != ">":
                hi -= 1
                progressed_noise = True
                continue
            break
        if progressed_noise:
            continue
        ch_lo = s_fold[lo]
        if ch_lo == "<" and angle_get(lo) == hi and lo not in xml_end_by_char:
            lo += 1
            hi -= 1
            continue
        if ch_lo in ("(", "[", "{"):
            pclose = wrap_get(lo)
            if pclose == hi:
                lo += 1
                hi -= 1
                continue
            if pclose is not None and lo + 1 < pclose < hi:
                c_next = s_fold[pclose + 1]
                if c_next not in delim_set:
                    if pclose + 1 == hi:
                        if glued_saved is None:
                            glued_saved = (lo, hi)
                        if glued_all_inert and c_next not in inert_glued:
                            glued_all_inert = False
                        lo += 1
                        hi = pclose - 1
                        continue
                    sp_scan = pclose + 1
                    suf_inert = glued_all_inert
                    while sp_scan <= hi:
                        ch_sp = s_fold[sp_scan]
                        if ch_sp in zspace_set:
                            break
                        if suf_inert and ch_sp not in inert_glued:
                            suf_inert = False
                        sp_scan += 1
                    if sp_scan > hi:
                        if glued_saved is None:
                            glued_saved = (lo, hi)
                        if not suf_inert:
                            glued_all_inert = False
                        lo += 1
                        hi = pclose - 1
                        continue
        if "a" <= ch_lo <= "z" or "A" <= ch_lo <= "Z" or ch_lo == "_":
            m_w = _NAME_HEAD.match(s_fold, lo, hi + 1)
            if m_w:
                w_raw = m_w.group(0)
                w_low = w_raw.lower()
                is_meta_w = w_low in _ZONE_META_KEYS and w_low not in vocabulary_lower
                is_zone_w = (
                    not is_meta_w
                    and w_low not in _LABELS
                    and w_low not in vocabulary_lower
                    and (w_raw.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(w_raw))
                )
                if is_meta_w or is_zone_w:
                    k = m_w.end()
                    saw_assign = False
                    while k <= hi and (
                        s_fold[k] in ":=" or s_fold[k] in zspace_set or s_fold[k] in "/.;!?)]}<>"
                    ):
                        if s_fold[k] in ":=":
                            saw_assign = True
                        k += 1
                    if (
                        k < hi
                        and s_fold[k] in ("(", "[", "{")
                        and (is_meta_w or saw_assign)
                        and wrap_pairs.get(k) == hi
                    ):
                        lo = k + 1
                        hi -= 1
                        if glued_saved is None:
                            if visited is None:
                                visited = [(lo, hi)]
                            else:
                                visited.append((lo, hi))
                        continue
        break
    if glued_saved is not None:
        inner_res = _eval_xml_seq(lo, hi) if lo <= hi else None
        if lo <= hi:
            memo[(lo, hi)] = inner_res
        if inner_res is True:
            memo[key0] = True
            if visited is not None:
                for v in visited:
                    memo[v] = True
            return True
        if inner_res is False and glued_all_inert:
            memo[key0] = False
            if visited is not None:
                for v in visited:
                    memo[v] = False
            if fail_out is not None:
                fail_out.append(lo)
            return False
        lo, hi = glued_saved
    res = _eval_xml_seq(lo, hi) if lo <= hi else None
    memo[key0] = res
    if visited is not None:
        for v in visited:
            memo[v] = res
    if res is False and fail_out is not None:
        fail_out.append(lo)
    return res


def _get_fast_xml_ctx(src_text, starts, vocabulary_lower, _memo, _cache):
    ctx = _cache.get("fast_xml_ctx")
    if ctx is not None:
        return ctx
    s_fold, xml_end_by_char, xml_span_info, trans_end_by_char = _get_cached_xml_spans(
        src_text, starts, 0, vocabulary_lower, _memo=_memo, _cache=_cache
    )
    if not xml_end_by_char:
        ctx = False
        _cache["fast_xml_ctx"] = ctx
        return ctx
    angle_pairs = _get_cached_unquoted_angle_closes(s_fold, _cache)
    wrap_pairs = _get_cached_wrap_closes(s_fold, _cache)
    xml_wrap_memo = _cache.get("xml_wrap_memo")
    if xml_wrap_memo is None:
        xml_wrap_memo = {}
        _cache["xml_wrap_memo"] = xml_wrap_memo
    ctx = (s_fold, xml_end_by_char, xml_span_info, trans_end_by_char, angle_pairs, wrap_pairs, xml_wrap_memo)
    _cache["fast_xml_ctx"] = ctx
    return ctx


def _angle_span_fast_xml_result(
    tokens,
    j,
    ang_end,
    vocabulary_lower,
    *,
    src_text,
    starts,
    ends,
    hard_barriers,
    _memo=None,
    _cache=None,
    _skip_any_hard=False,
):
    """O(1)/amortized O(n) pre-check for multi-token angle spans wrapping precomputed XML spans."""
    if src_text is None or starts is None or ends is None or _cache is None:
        return None
    ctx = _cache.get("fast_xml_ctx")
    if ctx is None:
        if ends[ang_end - 1] - starts[j] <= 64 and not _cache.get("has_zone_xml"):
            s_fold, xml_end_by_char, xml_span_info, trans_end_by_char = _get_cached_xml_spans(
                src_text, starts, 0, vocabulary_lower, _memo=_memo, _cache=_cache
            )
            if not xml_end_by_char:
                return None
            op_pos = starts[j]
            tok_end0 = ends[j]
            if op_pos < tok_end0 and s_fold[op_pos] != "<":
                zspace_set = _ZSPACE_SET
                while op_pos < tok_end0 and s_fold[op_pos] in zspace_set:
                    op_pos += 1
            if op_pos >= tok_end0 or s_fold[op_pos] != "<":
                return None
            sub = s_fold[op_pos:ends[ang_end - 1]]
            sub_ang = _compute_unquoted_angle_closes(sub)
            rel_close = sub_ang.get(0)
            if rel_close is None:
                return None
            close_pos = op_pos + rel_close
            if not (starts[ang_end - 1] <= close_pos < ends[ang_end - 1]):
                return None
            angle_pairs = {op_pos + k: op_pos + v for k, v in sub_ang.items()}
            sub_wrap = _compute_wrapper_spans(sub, compute_empty_quotes=False)[0]
            wrap_pairs = {op_pos + k: op_pos + v for k, v in sub_wrap.items()}
            xml_wrap_memo = {}
        else:
            ctx = _get_fast_xml_ctx(src_text, starts, vocabulary_lower, _memo, _cache)
            if ctx is False:
                return None
            s_fold, xml_end_by_char, xml_span_info, trans_end_by_char, angle_pairs, wrap_pairs, xml_wrap_memo = ctx
            op_pos = starts[j]
            tok_end0 = ends[j]
            if op_pos < tok_end0 and s_fold[op_pos] != "<":
                zspace_set = _ZSPACE_SET
                while op_pos < tok_end0 and s_fold[op_pos] in zspace_set:
                    op_pos += 1
            if op_pos >= tok_end0 or s_fold[op_pos] != "<":
                return None
            close_pos = angle_pairs.get(op_pos)
            if close_pos is None or not (starts[ang_end - 1] <= close_pos < ends[ang_end - 1]):
                return None
    else:
        if ctx is False:
            return None
        s_fold, xml_end_by_char, xml_span_info, trans_end_by_char, angle_pairs, wrap_pairs, xml_wrap_memo = ctx
        op_pos = starts[j]
        tok_end0 = ends[j]
        if op_pos < tok_end0 and s_fold[op_pos] != "<":
            zspace_set = _ZSPACE_SET
            while op_pos < tok_end0 and s_fold[op_pos] in zspace_set:
                op_pos += 1
        if op_pos >= tok_end0 or s_fold[op_pos] != "<":
            return None
        close_pos = angle_pairs.get(op_pos)
        if close_pos is None or not (starts[ang_end - 1] <= close_pos < ends[ang_end - 1]):
            return None
    fast_fail = []
    fast = _fast_xml_container_check(
        s_fold,
        op_pos + 1,
        close_pos - 1,
        xml_end_by_char,
        xml_span_info,
        wrap_pairs,
        angle_pairs,
        vocabulary_lower,
        xml_wrap_memo,
        trans_end_by_char=trans_end_by_char,
        fail_out=fast_fail,
    )
    if fast is True:
        tok_hi = ends[ang_end - 1]
        if close_pos + 1 >= tok_hi:
            return True, -1
        rest = s_fold[close_pos + 1:tok_hi].strip(_ZSPACE_CHARS + ".;!?)]}>")
        if (
            not rest
            or _is_empty_wrapper(rest)
            or _ANGLE_REST_DIGITS.fullmatch(rest)
            or _is_zone_text(rest, vocabulary_lower, _memo=_memo)
        ):
            return True, -1
        return False, ang_end - 1
    if fast is False:
        if fast_fail:
            fail_t = bisect.bisect_right(starts, fast_fail[0]) - 1
            if j < fail_t < ang_end:
                return False, fail_t
        return False, j
    if not _skip_any_hard and _has_any_hard_barrier_in_span(hard_barriers, j, ang_end):
        return False, j
    return None


def _fw_span_fast_xml_result(
    s_fold_fw,
    op_pos,
    close_end,
    tok_hi,
    tokens,
    j,
    fw_end,
    vocabulary_lower,
    *,
    src_text,
    starts,
    ends,
    hard_barriers,
    _memo=None,
    _cache=None,
    _skip_any_hard=False,
):
    """O(1)/amortized O(n) pre-check for FW container spans wrapping precomputed XML spans."""
    if _cache is None:
        return None
    ctx = _cache.get("fast_xml_ctx")
    if ctx is None:
        if close_end - op_pos <= 64 and not _cache.get("has_zone_xml"):
            s_fold, xml_end_by_char, xml_span_info, trans_end_by_char = _get_cached_xml_spans(
                src_text, starts, 0, vocabulary_lower, _memo=_memo, _cache=_cache
            )
            if not xml_end_by_char:
                return None
            base = op_pos + 1
            sub = s_fold[base:close_end - 1]
            sub_ang = _compute_unquoted_angle_closes(sub)
            angle_pairs = {base + k: base + v for k, v in sub_ang.items()}
            sub_wrap = _compute_wrapper_spans(sub, compute_empty_quotes=False)[0]
            wrap_pairs = {base + k: base + v for k, v in sub_wrap.items()}
            xml_wrap_memo = {}
        else:
            ctx = _get_fast_xml_ctx(src_text, starts, vocabulary_lower, _memo, _cache)
            if ctx is False:
                return None
            s_fold, xml_end_by_char, xml_span_info, trans_end_by_char, angle_pairs, wrap_pairs, xml_wrap_memo = ctx
    else:
        if ctx is False:
            return None
        s_fold, xml_end_by_char, xml_span_info, trans_end_by_char, angle_pairs, wrap_pairs, xml_wrap_memo = ctx
    fast = _fast_xml_container_check(
        s_fold,
        op_pos + 1,
        close_end - 2,
        xml_end_by_char,
        xml_span_info,
        wrap_pairs,
        angle_pairs,
        vocabulary_lower,
        xml_wrap_memo,
        trans_end_by_char=trans_end_by_char,
    )
    if fast is True:
        return True
    if fast is False:
        if close_end >= tok_hi:
            return False
        tnoise_set = _WRAPPER_TRAILING_NOISE_SET
        p_t = close_end
        while p_t < tok_hi and s_fold_fw[p_t] in tnoise_set:
            p_t += 1
        if p_t >= tok_hi:
            return False
        if not _skip_any_hard and _has_any_hard_barrier_in_span(hard_barriers, j, fw_end):
            return False
        return None
    if not _skip_any_hard and _has_any_hard_barrier_in_span(hard_barriers, j, fw_end):
        return False
    return None


def _get_cached_non_empty_tok_idx(tokens, _cache=None):
    if _cache is not None:
        data = _cache.get("non_empty_tok_idx")
        if data is not None:
            return data
    single_ew = _EMPTY_WRAPPER_SINGLE_SET
    data = []
    append = data.append
    for t, tok in enumerate(tokens):
        tk = tok[0]
        if tk == "other" or tk == "unknown":
            tr = tok[1]
            if len(tr) == 1:
                if tr not in single_ew:
                    append(t)
            elif not _is_empty_wrapper_token(tok):
                append(t)
        elif tk == "quoted" or tk == "array" or tk == "object":
            if not _is_empty_wrapper_token(tok):
                append(t)
        else:
            append(t)
    if _cache is not None:
        _cache["non_empty_tok_idx"] = data
    return data


def _get_cached_non_delim_tok_idx(tokens, _cache=None):
    """Sorted indices of tokens that are NOT empty wrappers, assigns, separators, or empty keys."""
    if _cache is not None:
        data = _cache.get("non_delim_tok_idx")
        if data is not None:
            return data
    non_empty = _get_cached_non_empty_tok_idx(tokens, _cache)
    data = []
    append = data.append
    for t in non_empty:
        tk, tr = tokens[t]
        if tk == "assign" or tk == "separator":
            continue
        if tk == "key" and _is_empty_wrapper(_decode_key_raw(tr)):
            continue
        if tk == "opaque_key":
            lhs = _strip_trailing_assign_ops(tr.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
            if not lhs or _is_empty_wrapper(lhs):
                continue
        append(t)
    if _cache is not None:
        _cache["non_delim_tok_idx"] = data
    return data


def _empty_xml_span_end_at(
    tokens, idx, vocabulary_lower, *, src_text=None, starts=None, ends=None, _memo=None, _cache=None
):
    """If `tokens[idx]` starts an empty XML meta span (`<tz></tz>`, `<tz/>`) or transparent XML construct (`<x/>`, `<!--...-->`, `<?...?>`), return its end token index."""
    if src_text is None or starts is None or ends is None or idx >= len(tokens):
        return None
    tk, tr = tokens[idx]
    if tk not in ("other", "opaque_key", "unknown") or (
        "<" not in tr and (tr.isascii() or _UNICODE_ANGLE_OPEN_RE.search(tr) is None)
    ):
        return None
    s_fold, xml_end_by_char, xml_span_info, trans_end_by_char = _get_cached_xml_spans(
        src_text, starts, idx, vocabulary_lower, _memo=_memo, _cache=_cache
    )
    if xml_end_by_char:
        st0 = starts[idx]
        info0 = xml_span_info.get(st0)
        if info0 is not None and (info0[0] or info0[1] or info0[4]):
            return None
        resolved = _resolve_xml_meta_span(
            s_fold, xml_end_by_char, xml_span_info, tokens, starts, ends, idx,
            src_text=src_text, trans_end_by_char=trans_end_by_char, _cache=_cache,
        )
        if resolved is not None and not resolved[1] and resolved[2] and resolved[4]:
            return resolved[0]
    if trans_end_by_char:
        pos = starts[idx]
        tok_hi = ends[idx]
        saw_trans = False
        while pos < tok_hi:
            if pos in trans_end_by_char:
                pos = trans_end_by_char[pos]
                saw_trans = True
                if pos > tok_hi:
                    end_t = bisect.bisect_right(starts, pos - 1) - 1
                    if end_t < idx or end_t >= len(tokens) or tokens[end_t][0] == "unclosed":
                        return None
                    tok_hi = ends[end_t]
                    continue
                continue
            if s_fold[pos] in _EMPTY_WRAPPER_ALL_SET:
                pos += 1
                continue
            break
        if saw_trans:
            end_t = bisect.bisect_right(starts, pos - 1) - 1
            if end_t >= idx and end_t < len(tokens) and tokens[end_t][0] != "unclosed":
                t_hi = ends[end_t]
                if pos >= t_hi or all(
                    ch in _WRAPPER_TRAILING_NOISE_SET or ch in ")]}" for ch in s_fold[pos:t_hi]
                ):
                    return end_t + 1
    return None


def _classify_single_meta_tok(tokens, t0, span_end, vocabulary_lower, *, _memo=None):
    """Classify one non-delim token inside a bracket/angle span as `'meta_simple'`, `('meta_compound', allow_d)`, or `None`."""
    tk0, tr0 = tokens[t0]
    if tk0 == "key":
        key_raw = _decode_key_raw(tr0)
        peeled = _clean_meta_key(key_raw, _memo=_memo)
        ckind = _classify_compound_text(key_raw, peeled, vocabulary_lower, _memo=_memo)
        if ckind == "meta_simple":
            return "meta_simple"
        if ckind == "meta_compound":
            return "meta_compound", _zone_key_takes_digit_tail(peeled), True
        return None
    if tk0 == "opaque_key":
        lhs = _strip_trailing_assign_ops(tr0.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
        peeled = _clean_meta_key(lhs, _memo=_memo)
        ckind = _classify_compound_text(lhs, peeled, vocabulary_lower, _memo=_memo)
        if ckind == "meta_simple":
            return "meta_simple"
        if ckind == "meta_compound":
            return "meta_compound", _zone_key_takes_digit_tail(peeled), True
        return None
    meta_cand = None
    if tk0 in ("word", "quoted", "other", "unknown"):
        meta_cand = _extract_wrapped_array_from_text(tr0, _memo=_memo) if tk0 in ("unknown", "other") else None
        if meta_cand is None:
            meta_cand = tr0
    elif tk0 == "array":
        meta_cand = _extract_wrapped_array_string(tr0)
    if meta_cand is None:
        return None
    peeled = _clean_meta_key(meta_cand, _memo=_memo)
    ckind = _classify_compound_text(meta_cand, peeled, vocabulary_lower, _memo=_memo)
    if ckind == "meta_simple":
        return "meta_simple"
    if ckind == "meta_compound":
        has_local_assign = t0 + 1 < span_end and tokens[t0 + 1][0] == "assign"
        return "meta_compound", _zone_key_takes_digit_tail(peeled), has_local_assign
    return None


def _classify_empty_or_meta_span(
    tokens, idx, span_end, vocabulary_lower, *, src_text=None, starts=None, ends=None, _memo=None, _cache=None
):
    """Classify `tokens[idx:span_end]` as `'empty'`, `('meta', allow_digit_tail)`, or `None` uniformly for FW & angle spans."""
    if idx >= span_end:
        return "empty"
    cache_map = None
    if _cache is not None:
        cache_map = _cache.get("span_em")
        if cache_map is None:
            cache_map = {}
            _cache["span_em"] = cache_map
        ckey = (idx, span_end)
        if ckey in cache_map:
            return cache_map[ckey]
    non_delim = _get_cached_non_delim_tok_idx(tokens, _cache)
    p0 = bisect.bisect_left(non_delim, idx)
    p1 = bisect.bisect_left(non_delim, span_end)
    if p0 == p1:
        if cache_map is not None:
            cache_map[(idx, span_end)] = "empty"
        return "empty"
    if p1 - p0 > 8 and _cache is not None:
        # Lazily precompute non-empty-non-meta indices once for O(log n) queries on deeply nested meta spans.
        em_idx = _cache.get("em_tok_info")
        if em_idx is None:
            t_first = non_delim[p0]
            ex0 = _empty_xml_span_end_at(
                tokens, t_first, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
            )
            if (ex0 is None or ex0 > span_end) and _classify_single_meta_tok(
                tokens, t_first, span_end, vocabulary_lower, _memo=_memo
            ) is None:
                cache_map[(idx, span_end)] = None
                return None
            bad_toks = []
            meta_toks = []
            t_cur = 0
            n_nd = len(non_delim)
            while t_cur < n_nd:
                t_i = non_delim[t_cur]
                ex = _empty_xml_span_end_at(
                    tokens, t_i, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                if ex is not None:
                    t_cur = bisect.bisect_left(non_delim, ex)
                    continue
                mc = _classify_single_meta_tok(tokens, t_i, len(tokens), vocabulary_lower, _memo=_memo)
                if mc is not None:
                    meta_toks.append((t_i, mc))
                else:
                    bad_toks.append(t_i)
                t_cur += 1
            em_idx = (bad_toks, meta_toks, [m[0] for m in meta_toks])
            _cache["em_tok_info"] = em_idx
        bad_toks, meta_toks, meta_pos_list = em_idx
        bp = bisect.bisect_left(bad_toks, idx)
        if bp < len(bad_toks) and bad_toks[bp] < span_end:
            cache_map[(idx, span_end)] = None
            return None
        mp0 = bisect.bisect_left(meta_pos_list, idx)
        mp1 = bisect.bisect_left(meta_pos_list, span_end)
        if mp0 == mp1:
            cache_map[(idx, span_end)] = "empty"
            return "empty"
        last_t, last_mc = meta_toks[mp1 - 1]
        if last_mc == "meta_simple":
            res = ("meta", False)
        else:
            _, allow_d, has_asgn = last_mc
            if not has_asgn:
                non_empty = _get_cached_non_empty_tok_idx(tokens, _cache)
                np = bisect.bisect_right(non_empty, last_t)
                has_asgn = np < len(non_empty) and tokens[non_empty[np]][0] == "assign"
            res = ("meta", allow_d) if has_asgn else None
        cache_map[(idx, span_end)] = res
        return res
    saw_simple_meta = False
    saw_compound_meta = False
    last_allow_d = False
    last_compound_has_assign = False
    last_meta_t = -1
    em_one = _cache.setdefault("em_tok_one", {}) if _cache is not None else None
    p = p0
    while p < p1:
        t_i = non_delim[p]
        if em_one is not None and t_i in em_one:
            ex, mc = em_one[t_i]
        else:
            ex = _empty_xml_span_end_at(
                tokens, t_i, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
            )
            mc = (
                None
                if ex is not None
                else _classify_single_meta_tok(tokens, t_i, len(tokens), vocabulary_lower, _memo=_memo)
            )
            if em_one is not None:
                em_one[t_i] = (ex, mc)
        if ex is not None and ex <= span_end:
            p = bisect.bisect_left(non_delim, ex)
            continue
        if mc is None:
            if ex is not None:
                mc = _classify_single_meta_tok(tokens, t_i, span_end, vocabulary_lower, _memo=_memo)
            if mc is None:
                if cache_map is not None:
                    cache_map[(idx, span_end)] = None
                return None
        last_meta_t = t_i
        if mc == "meta_simple":
            saw_simple_meta = True
            last_allow_d = False
        else:
            saw_compound_meta = True
            last_allow_d = mc[1]
            last_compound_has_assign = mc[2] and (
                tokens[t_i][0] in ("key", "opaque_key") or (t_i + 1 < span_end and tokens[t_i + 1][0] == "assign")
            )
        p += 1
    if not saw_simple_meta and not saw_compound_meta:
        res = "empty"
    elif saw_simple_meta:
        res = ("meta", last_allow_d)
    else:
        has_asgn = last_compound_has_assign
        if not has_asgn:
            non_empty = _get_cached_non_empty_tok_idx(tokens, _cache)
            np = bisect.bisect_right(non_empty, last_meta_t)
            has_asgn = np < len(non_empty) and tokens[non_empty[np]][0] == "assign"
        res = ("meta", last_allow_d) if has_asgn else None
    if cache_map is not None:
        cache_map[(idx, span_end)] = res
    return res


def _fw_span_is_empty_or_meta(
    tokens, idx, fw_end, vocabulary_lower, *, src_text=None, starts=None, ends=None, _memo=None, _cache=None
):
    """Return True iff `tokens[idx:fw_end]` is empty wrappers/delimiters/empty XML or meta key(s)."""
    return (
        _classify_empty_or_meta_span(
            tokens, idx, fw_end, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
        )
        is not None
    )


def _fw_span_is_nonzone_json(s_fold_fw, op_pos, close_end, _cache=None):
    """Return True iff the folded FW container `s_fold_fw[op_pos:close_end]` is a complete valid JSON object or array."""
    ch = s_fold_fw[op_pos]
    if ch != "[" and ch != "{":
        return False
    hi = close_end - 1
    if hi <= op_pos:
        return False
    k = op_pos + 1
    while k < hi and s_fold_fw[k] in _ASCII_SPACE:
        k += 1
    if ch == "{":
        if k > hi or (s_fold_fw[k] != '"' and s_fold_fw[k] != "}"):
            return False
    elif k > hi or s_fold_fw[k] not in _JSON_ARR_STARTERS:
        return False
    if _cache is not None:
        jbarriers = _cache.get("fw_json_fail_barriers")
        if jbarriers is not None:
            bp = bisect.bisect_right(jbarriers, op_pos)
            if bp < len(jbarriers) and jbarriers[bp] <= hi:
                return False
    ok, fpos = _is_full_json_value_checked(s_fold_fw, op_pos, hi)
    if not ok and fpos >= 0 and _cache is not None:
        jbarriers = _cache.setdefault("fw_json_fail_barriers", [])
        bisect.insort(jbarriers, fpos)
    return ok


def _xml_span_starts_with_zone(
    s_fold,
    fl_pos,
    fl_end,
    fl_tag,
    tokens,
    starts,
    ends,
    start_idx,
    xml_end,
    vocabulary_lower,
    *,
    src_text=None,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
    _memo=None,
    _cache=None,
):
    """Return True iff the first non-empty leaf inside an XML meta span starts with a hostile zone/offset claim."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False
    n_tokens = len(tokens)
    has_src = src_text is not None and starts is not None and ends is not None
    xml_data = None
    while True:
        if fl_pos < 0 or fl_pos >= fl_end:
            return False
        leaf_t = bisect.bisect_right(starts, fl_pos) - 1
        if leaf_t < start_idx or leaf_t >= xml_end:
            return False
        allow_u = fl_tag in _XML_UNSIGNED_CLOCK_ATTR_NAMES and fl_tag not in vocabulary_lower
        allow_d = allow_digit_tail and allow_u
        if fl_pos > starts[leaf_t]:
            leaf_str = s_fold[fl_pos:fl_end]
            if not leaf_str:
                return False
            if _xml_leaf_is_zone(fl_tag, leaf_str, vocabulary_lower, _depth + 1, _memo):
                return True
            if fl_end <= ends[leaf_t] and leaf_str.isascii() and leaf_str.isalpha() and leaf_str.lower() not in _ZONE_META_KEYS:
                return False
            sub_toks, sub_starts, sub_ends = _tokens_with_spans(leaf_str)
            if not sub_toks:
                return False
            st_k, st_r = sub_toks[0]
            if st_k == "instant" or (st_k in ("word", "key") and st_r.lower() in _LABELS):
                return False
            if st_k == "annotation":
                return True
            if allow_u and _is_unsigned_clock_offset(sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                return True
            if allow_d and _is_iana_offset_tail(sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                return True
            if st_k == "word" and st_r.upper() in ("UTC", "GMT", "Z") and st_r.lower() not in vocabulary_lower:
                if not (
                    _is_real_assignment(sub_toks, 0)
                    and not _is_zone_value_at(
                        sub_toks,
                        2,
                        vocabulary_lower,
                        allow_unsigned_clock=True,
                        src_text=leaf_str,
                        starts=sub_starts,
                        ends=sub_ends,
                        _depth=_depth + 1,
                        _memo=_memo,
                    )
                    and not _is_empty_rhs(
                        sub_toks, 2, vocabulary_lower, src_text=leaf_str, starts=sub_starts, ends=sub_ends, _memo=_memo
                    )
                ):
                    return True
                return False
            if st_k == "unknown" and _wrapped_unknown_starts_with_zone(
                st_r,
                vocabulary_lower,
                allow_unsigned_clock=allow_u,
                allow_digit_tail=allow_d,
                _depth=_depth + 1,
                _memo=_memo,
            ):
                return True
            sub_res = _zone_like_tail_end(
                sub_toks,
                0,
                vocabulary_lower,
                src_text=leaf_str,
                starts=sub_starts,
                ends=sub_ends,
                _after_sep=True,
                _depth=_depth + 1,
                _memo=_memo,
            )
            if sub_res is not None:
                return True
            sub_i = 0
            sub_meta = False
            sub_d = False
            while sub_i < len(sub_toks):
                sub_i = _skip_zone_value_prefix(sub_toks, sub_i)
                if sub_i >= len(sub_toks):
                    break
                c_sub = _classify_token_key(sub_toks, sub_i, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                if c_sub is not None and c_sub[0] == "meta":
                    sub_meta = True
                    sub_d = c_sub[2]
                    sub_i = c_sub[1]
                    continue
                sub_meta = False
                break
            if not sub_meta or sub_i < len(sub_toks):
                return False
            nxt_pos = fl_end
            n_fold = len(s_fold)
            while nxt_pos < n_fold and s_fold[nxt_pos] in _ZSPACE_SET:
                nxt_pos += 1
            if nxt_pos >= n_fold:
                return False
            cur_t = bisect.bisect_right(starts, nxt_pos) - 1
            if cur_t <= leaf_t or cur_t >= xml_end or starts[cur_t] != nxt_pos:
                if xml_data is None and has_src:
                    xml_data = _get_cached_xml_spans(
                        src_text, starts, start_idx, vocabulary_lower, _memo=_memo, _cache=_cache
                    )
                if xml_data is not None and nxt_pos in xml_data[1]:
                    info_n = xml_data[2][nxt_pos]
                    if info_n[0] or info_n[3] or (info_n[1] and info_n[2]):
                        return True
                    if info_n[5] != -1 and info_n[5] > fl_pos:
                        fl_pos, fl_end, fl_tag = info_n[5], info_n[6], info_n[7]
                        allow_unsigned_clock = True
                        allow_digit_tail = sub_d
                        continue
                return False
            allow_unsigned_clock = True
            allow_digit_tail = sub_d
        else:
            lt_k, lt_r = tokens[leaf_t]
            if lt_k == "instant" or (lt_k in ("word", "key") and lt_r.lower() in _LABELS):
                return False
            if lt_k == "annotation":
                return True
            if allow_u and _is_unsigned_clock_offset(tokens[leaf_t], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                return True
            if allow_d and _is_iana_offset_tail(tokens[leaf_t], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
                return True
            if lt_k == "word" and lt_r.upper() in ("UTC", "GMT", "Z") and lt_r.lower() not in vocabulary_lower:
                if not _is_real_assignment(tokens, leaf_t):
                    return True
                if _is_empty_rhs(
                    tokens, leaf_t + 2, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                ):
                    return True
                cur_t = leaf_t + 2
                allow_unsigned_clock = True
                allow_digit_tail = False
            else:
                classified = _classify_token_key(tokens, leaf_t, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
                if classified is not None and classified[0] == "meta":
                    cur_t = classified[1]
                    allow_unsigned_clock = True
                    allow_digit_tail = classified[2]
                elif (
                    classified is not None
                    and classified[0] == "zone"
                    and (lt_k in ("key", "opaque_key") or _is_real_assignment(tokens, leaf_t))
                ):
                    rhs_t = leaf_t + 1 if lt_k in ("key", "opaque_key") else leaf_t + 2
                    if _is_dangling_rhs(tokens, rhs_t) or _is_empty_rhs(
                        tokens, rhs_t, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                    ):
                        return True
                    cur_t = rhs_t
                    allow_unsigned_clock = True
                    allow_digit_tail = classified[2]
                else:
                    if leaf_t > start_idx:
                        sub = _zone_like_tail_end(
                            tokens,
                            leaf_t,
                            vocabulary_lower,
                            src_text=src_text,
                            starts=starts,
                            ends=ends,
                            _after_sep=True,
                            _depth=_depth + 1,
                            _memo=_memo,
                            _cache=_cache,
                        )
                        return sub is not None
                    return False
        descended_xml = False
        while True:
            cur_t = _skip_zone_value_prefix(tokens, cur_t, src_text=src_text, starts=starts, ends=ends, _cache=_cache)
            if cur_t >= n_tokens:
                return False
            if has_src and tokens[cur_t][0] in ("other", "opaque_key", "unknown") and (
                "<" in tokens[cur_t][1] or not tokens[cur_t][1].isascii()
            ):
                if xml_data is None:
                    xml_data = _get_cached_xml_spans(
                        src_text, starts, cur_t, vocabulary_lower, _memo=_memo, _cache=_cache
                    )
                s_fold_xml, xml_end_by_char, xml_span_info, trans_end_by_char = xml_data
                resolved_xml = _resolve_xml_meta_span(
                    s_fold_xml, xml_end_by_char, xml_span_info, tokens, starts, ends, cur_t,
                    src_text=src_text, trans_end_by_char=trans_end_by_char, _cache=_cache,
                )
                if resolved_xml is not None:
                    n_xml_end, ok_xml, clean_end, has_zone_leaf, is_empty_xml, n_fl_pos, n_fl_end, n_fl_tag = resolved_xml
                    if ok_xml:
                        return True
                    if is_empty_xml and clean_end:
                        cur_t = n_xml_end
                        continue
                    if clean_end and not has_zone_leaf:
                        if n_fl_pos <= fl_pos:
                            return False
                        fl_pos, fl_end, fl_tag = n_fl_pos, n_fl_end, n_fl_tag
                        start_idx, xml_end = cur_t, n_xml_end
                        descended_xml = True
                        break
                ex_end = _empty_xml_span_end_at(
                    tokens, cur_t, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                if ex_end is not None and ex_end > cur_t:
                    cur_t = ex_end
                    continue
            if _is_empty_wrapper_token(tokens[cur_t], _memo=_memo):
                cur_t += 1
                continue
            c_cur = _classify_token_key(tokens, cur_t, vocabulary_lower, _depth=_depth + 1, _memo=_memo)
            if c_cur is not None and c_cur[0] == "meta":
                cur_t = c_cur[1]
                allow_unsigned_clock = True
                allow_digit_tail = c_cur[2]
                continue
            return _is_zone_value_at(
                tokens,
                cur_t,
                vocabulary_lower,
                allow_unsigned_clock=allow_unsigned_clock,
                allow_digit_tail=allow_digit_tail,
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            )
        if not descended_xml:
            return False


def _matches_html_numeric_tag(s_fold, starts, ends, idx):
    """Return True iff `s_fold[starts[idx]:]` is a matched non-zone HTML `<tag>digits</tag>` (optionally wrapped in `(...)`/`[...]`) with clean end."""
    if not s_fold or idx >= len(starts):
        return False
    pos = starts[idx]
    tok_end0 = ends[idx]
    need_close = None
    if pos < tok_end0 and s_fold[pos] in ("(", "["):
        need_close = ")" if s_fold[pos] == "(" else "]"
        pos += 1
        while pos < tok_end0 and s_fold[pos] in _ZSPACE_SET:
            pos += 1
    if pos + 2 >= len(s_fold) or s_fold[pos] != "<":
        return False
    c1 = s_fold[pos + 1]
    if not ("a" <= c1 <= "z" or "A" <= c1 <= "Z"):
        return False
    m = _HTML_NUMERIC_TAG_RE.match(s_fold, pos)
    if not m:
        return False
    end_char = m.end()
    end_t = bisect.bisect_right(starts, end_char - 1) - 1
    if end_t < idx or end_t >= len(ends):
        return False
    tok_hi = ends[end_t]
    if need_close is not None:
        if end_t != idx:
            return False
        while end_char < tok_hi and s_fold[end_char] in _ZSPACE_SET:
            end_char += 1
        if end_char >= tok_hi or s_fold[end_char] != need_close:
            return False
        end_char += 1
    if end_char >= tok_hi:
        return True
    return all(ch in _WRAPPER_TRAILING_NOISE_SET or ch in ")]}" for ch in s_fold[end_char:tok_hi])


def _is_zone_lhs(tokens, idx, vocabulary_lower, *, _memo=None):
    """Return True if `tokens[idx]` itself is a zone-like LHS token before `assign`."""
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "annotation":
        return True
    if tok_kind == "unknown":
        return _is_zone_text(tok_raw, vocabulary_lower, _memo=_memo)
    if tok_kind == "other":
        return _is_zone_other(tok_raw, vocabulary_lower, _memo=_memo)
    if tok_kind == "word":
        return (
            tok_raw.lower() not in (_LABELS | vocabulary_lower)
            and (
                tok_raw.upper() in ("UTC", "GMT", "Z")
                or _is_tz_abbrev(tok_raw)
                or _is_compound_zone_name(tok_raw, vocabulary_lower, _memo=_memo)
            )
        )
    if tok_kind == "quoted":
        return _is_quoted_zone_token(tok_raw, vocabulary_lower, _memo=_memo)
    if tok_kind == "unclosed":
        return _is_zone_text(tok_raw[1:], vocabulary_lower, _memo=_memo)
    if tok_kind == "array":
        return _is_zone_array(tok_raw, vocabulary_lower, _memo=_memo)
    if tok_kind == "object":
        return _is_zone_object(tok_raw, vocabulary_lower, _memo=_memo)
    return False


def _is_empty_key(raw):
    return isinstance(raw, str) and not raw.strip(_ZSPACE_CHARS + "'\"")


def _skip_zone_value_prefix(tokens, idx, *, src_text=None, starts=None, ends=None, _cache=None):
    """Advance past empty wrappers, empty keys/opaque keys, assigns, and `/` before a zone value."""
    has_src = src_text is not None and starts is not None and ends is not None
    while idx < len(tokens):
        tk, tr = tokens[idx]
        if tk == "key" and _is_empty_wrapper(_decode_key_raw(tr)):
            idx += 1
            continue
        if tk == "opaque_key":
            lhs = _strip_trailing_assign_ops(tr.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
            if lhs and _is_empty_wrapper(lhs):
                idx += 1
                continue
        if tk == "assign" or (tk == "separator" and tr == "/"):
            idx += 1
            continue
        if _is_empty_wrapper_token(tokens[idx]):
            if has_src and tk in ("other", "opaque_key", "unknown"):
                if tk in ("other", "opaque_key") and ("<" in tr or not tr.isascii()):
                    ang_end = _get_cached_angle_ends(tokens, idx, _cache).get(idx)
                    if ang_end is not None:
                        if _cache is not None and not _cache.get("has_zone_xml", True):
                            ab = _cache.get("angle_fail_barriers")
                            em_one = _cache.get("em_tok_one")
                            if ab and em_one:
                                bp = bisect.bisect_right(ab, idx)
                                if bp < len(ab) and ab[bp] < ang_end and em_one.get(ab[bp]) == (None, None):
                                    idx += 1
                                    continue
                        break
                if not src_text.isascii() and not tr.isascii():
                    s_fold_fw, fw_pairs = _get_cached_fw_spans(src_text, starts, idx, _cache)
                    if _resolve_fw_container_span(s_fold_fw, fw_pairs, tokens, starts, ends, idx) is not None:
                        break
            idx += 1
            continue
        break
    return idx


def _trans_xml_glued_zone_check(
    s_fold,
    trans_end_by_char,
    tokens,
    starts,
    ends,
    idx,
    vocabulary_lower,
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
    _memo=None,
):
    """If `tokens[idx]` starts with transparent XML followed inside the same token by glued zone text
    (e.g. `<x/>-05:00`, `<div></div>UTC`, `<?xml ...?>America/New_York`, `<![CDATA[]]> EST`), return True."""
    if _depth > 64 or not trans_end_by_char or idx >= len(tokens):
        return False
    pos = starts[idx]
    if pos not in trans_end_by_char:
        return False
    n_fold = len(s_fold)
    n_toks = len(tokens)
    tok_hi = ends[idx]
    end_t = idx
    while pos < tok_hi:
        if pos in trans_end_by_char:
            pos = trans_end_by_char[pos]
            if pos > tok_hi:
                end_t = bisect.bisect_right(starts, pos - 1) - 1
                if end_t < idx or end_t >= n_toks or tokens[end_t][0] == "unclosed":
                    return False
                tok_hi = ends[end_t]
            continue
        if s_fold[pos] in _ZSPACE_SET:
            pos += 1
            continue
        break
    if pos >= tok_hi or pos >= n_fold:
        return False
    rem = _zstrip(s_fold[pos:tok_hi])
    if not rem or rem[0] == ",":
        return False
    if (
        rem.lower() in _IANA_AREAS
        and end_t + 2 < n_toks
        and tokens[end_t + 1] == ("separator", "/")
        and _iana_zone_end([("word", rem)] + tokens[end_t + 1:end_t + 6], 0, vocabulary_lower, _depth=_depth + 1, _memo=_memo) is not None
    ):
        return True
    sub_toks, sub_starts, sub_ends = _tokens_with_spans(rem)
    if not sub_toks:
        return False
    st_k, st_r = sub_toks[0]
    if st_k == "instant" or (st_k in ("word", "key") and st_r.lower() in _LABELS):
        return False
    if st_k == "annotation":
        return True
    if allow_unsigned_clock and _is_unsigned_clock_offset(sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
        return True
    if allow_digit_tail and _is_iana_offset_tail(sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo):
        return True
    if st_k == "word" and st_r.upper() in ("UTC", "GMT", "Z") and st_r.lower() not in vocabulary_lower:
        return not (
            _is_real_assignment(sub_toks, 0)
            and not _is_zone_value_at(
                sub_toks, 2, vocabulary_lower, allow_unsigned_clock=True, src_text=rem, starts=sub_starts, ends=sub_ends, _depth=_depth + 1, _memo=_memo
            )
            and not _is_empty_rhs(sub_toks, 2, vocabulary_lower, src_text=rem, starts=sub_starts, ends=sub_ends, _memo=_memo)
        )
    return (
        _zone_like_tail_end(
            sub_toks, 0, vocabulary_lower, src_text=rem, starts=sub_starts, ends=sub_ends, _after_sep=True, _depth=_depth + 1, _memo=_memo
        )
        is not None
    )


def _is_empty_rhs(
    tokens,
    rhs_idx,
    vocabulary_lower=frozenset(),
    *,
    src_text=None,
    starts=None,
    ends=None,
    _memo=None,
    _cache=None,
):
    """Return True when a zone key's direct RHS is an empty wrapper/container or empty/transparent XML span."""
    if rhs_idx >= len(tokens):
        return False
    if _is_empty_wrapper_token(tokens[rhs_idx], _memo=_memo):
        return not (rhs_idx + 1 < len(tokens) and tokens[rhs_idx + 1][0] == "assign")
    if src_text is not None and starts is not None and ends is not None:
        ex_end = _empty_xml_span_end_at(
            tokens, rhs_idx, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
        )
        if ex_end is not None and ex_end > rhs_idx:
            return not (ex_end < len(tokens) and tokens[ex_end][0] == "assign")
        tk_r, tr_r = tokens[rhs_idx]
        if tk_r == "unknown" and ("<" in tr_r or not tr_r.isascii()):
            s_fold_r, xml_end_r, xml_info_r, trans_r = _get_cached_xml_spans(
                src_text, starts, rhs_idx, vocabulary_lower, _memo=_memo, _cache=_cache
            )
            st_r = starts[rhs_idx]
            if (trans_r and st_r in trans_r) or (
                xml_end_r
                and st_r in xml_end_r
                and not xml_info_r[st_r][0]
                and not xml_info_r[st_r][1]
                and not xml_info_r[st_r][4]
            ):
                pos_r = trans_r[st_r] if (trans_r and st_r in trans_r) else xml_end_r[st_r]
                hi_r = ends[rhs_idx]
                while pos_r < hi_r:
                    if trans_r and pos_r in trans_r:
                        pos_r = trans_r[pos_r]
                        continue
                    if (
                        xml_end_r
                        and pos_r in xml_end_r
                        and not xml_info_r[pos_r][0]
                        and not xml_info_r[pos_r][1]
                        and not xml_info_r[pos_r][4]
                    ):
                        pos_r = xml_end_r[pos_r]
                        continue
                    if s_fold_r[pos_r] in _ZSPACE_SET:
                        pos_r += 1
                        continue
                    if s_fold_r[pos_r] in ("'", '"', "(", "[", "{") and pos_r + 1 < hi_r:
                        c_pair = {"'": "'", '"': '"', "(": ")", "[": "]", "{": "}"}[s_fold_r[pos_r]]
                        if s_fold_r[pos_r + 1] == c_pair:
                            pos_r += 2
                            continue
                    break
                if pos_r >= hi_r or s_fold_r[pos_r] == ",":
                    return True
    return False


def _wrapped_unknown_starts_with_zone(
    raw,
    vocabulary_lower,
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
    _memo=None,
):
    """Return True if a non-JSON bracketed/parenthesized `unknown` token like `( -05:00 foo )` or `[-05:00 foo]`
    starts with a zone-like interior prefix (preserving prefix monotonicity)."""
    if _depth > 64 or not raw:
        if _depth > 64 and _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False
    if _memo is not None:
        mkey = ("wuz", raw, allow_unsigned_clock, allow_digit_tail)
        if mkey in _memo:
            return _memo[mkey]
    da0 = _memo.get("_da", 0) if _memo is not None else 0
    folded = _zstrip(raw if raw.isascii() else _fold_fullwidth_cached(raw, _memo))
    if not folded or folded[0] not in ("(", "[", "{"):
        if _memo is not None and _depth <= 64:
            _memo[("wuz", raw, allow_unsigned_clock, allow_digit_tail)] = False
        return False
    if len(folded) >= 64 and folded.isascii() and _HAS_ZONE_SIGNAL_ASCII_RE.search(folded) is None:
        if _memo is not None and _depth <= 64:
            _memo[("wuz", raw, allow_unsigned_clock, allow_digit_tail)] = False
        return False
    peeled0 = _peel_quotes_and_wrappers(
        folded, preserve_json_array=True, _memo=_memo, vocabulary_lower=vocabulary_lower
    )
    if peeled0 and peeled0 != folded and peeled0[0] not in ("(", "[", "{"):
        interior = peeled0
    elif peeled0 and peeled0[0] in ("(", "[", "{"):
        src_p = peeled0
        pairs = _compute_matching_closes(src_p, _memo)
        pairs_get = pairs.get
        zspace_set = _ZSPACE_SET
        lo, hi = 0, len(src_p) - 1
        peeled_any = src_p != folded
        json_fail_pos = -1
        while lo <= hi and src_p[lo] in ("(", "[", "{"):
            pclose = pairs_get(lo)
            if pclose is None:
                peeled_any = True
                lo += 1
                while lo <= hi and src_p[lo] in zspace_set:
                    lo += 1
                continue
            if src_p[lo] in ("[", "{") and not (lo < json_fail_pos <= pclose):
                is_j, fpos = _is_full_json_value_checked(src_p, lo, pclose)
                if is_j:
                    break
                if fpos >= 0:
                    json_fail_pos = fpos
            peeled_any = True
            lo += 1
            hi = pclose - 1
            while lo <= hi and src_p[lo] in zspace_set:
                lo += 1
            while lo <= hi and src_p[hi] in zspace_set:
                hi -= 1
        interior = (
            _peel_quotes_and_wrappers(
                src_p[lo:hi + 1], preserve_json_array=True, _memo=_memo, vocabulary_lower=vocabulary_lower
            )
            if peeled_any and lo <= hi
            else ""
        )
    else:
        interior = ""
    res = False
    if interior and interior != folded and not (
        interior.isascii()
        and interior.isalpha()
        and interior.lower() not in _ZONE_META_KEYS
        and interior.upper() not in ("UTC", "GMT", "Z")
        and not _is_tz_abbrev(interior)
    ):
        sub_toks, sub_starts, sub_ends = _tokens_with_spans(interior)
        if sub_toks and not (len(sub_toks) == 1 and sub_toks[0][0] == "unknown" and sub_toks[0][1] == raw):
            st_k, st_r = sub_toks[0]
            if st_k == "instant" or (st_k in ("word", "key") and st_r.lower() in _LABELS):
                res = False
            elif st_k == "annotation":
                res = True
            elif allow_unsigned_clock and _is_unsigned_clock_offset(
                sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo
            ):
                res = True
            elif allow_digit_tail and _is_iana_offset_tail(
                sub_toks[0], vocabulary_lower, _depth=_depth + 1, _memo=_memo
            ):
                res = True
            elif st_k == "word" and st_r.upper() in ("UTC", "GMT", "Z") and st_r.lower() not in vocabulary_lower:
                res = not (
                    _is_real_assignment(sub_toks, 0)
                    and not _is_zone_value_at(
                        sub_toks,
                        2,
                        vocabulary_lower,
                        allow_unsigned_clock=True,
                        src_text=interior,
                        starts=sub_starts,
                        ends=sub_ends,
                        _depth=_depth + 1,
                        _memo=_memo,
                    )
                    and not _is_empty_rhs(
                        sub_toks, 2, vocabulary_lower, src_text=interior, starts=sub_starts, ends=sub_ends, _memo=_memo
                    )
                )
            else:
                res = (
                    _zone_like_tail_end(
                        sub_toks,
                        0,
                        vocabulary_lower,
                        src_text=interior,
                        starts=sub_starts,
                        ends=sub_ends,
                        _after_sep=True,
                        _depth=_depth + 1,
                        _memo=_memo,
                    )
                    is not None
                )
    if _memo is not None and _depth <= 64 and (res or _memo.get("_da", 0) == da0):
        _memo[("wuz", raw, allow_unsigned_clock, allow_digit_tail)] = res
    return res


def _is_zone_value_at(
    tokens,
    idx,
    vocabulary_lower,
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    src_text=None,
    starts=None,
    ends=None,
    _depth=0,
    _memo=None,
    _cache=None,
):
    """Return True if `tokens[idx]` starts a zone-like value (used for zone-key / zone-assign RHS)."""
    if _depth > 64:
        if _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return False
    classified = None
    has_src = src_text is not None and starts is not None and ends is not None
    while True:
        idx = _skip_zone_value_prefix(tokens, idx, src_text=src_text, starts=starts, ends=ends, _cache=_cache)
        if idx >= len(tokens):
            return False
        if has_src and tokens[idx][0] in ("other", "opaque_key", "unknown") and (
            "<" in tokens[idx][1] or not tokens[idx][1].isascii()
        ):
            s_fold_xml, xml_end_by_char, xml_span_info, trans_end_by_char = _get_cached_xml_spans(
                src_text, starts, idx, vocabulary_lower, _memo=_memo, _cache=_cache
            )
            if xml_end_by_char:
                resolved_xml = _resolve_xml_meta_span(
                    s_fold_xml, xml_end_by_char, xml_span_info, tokens, starts, ends, idx,
                    src_text=src_text, trans_end_by_char=trans_end_by_char, _cache=_cache,
                )
            else:
                resolved_xml = None
            if resolved_xml is not None:
                xml_end, ok_xml, clean_end, has_zone_leaf, is_empty_xml, fl_pos, fl_end, fl_tag = resolved_xml
                if ok_xml:
                    return True
                if is_empty_xml and clean_end:
                    idx = xml_end
                    classified = None
                    continue
                if clean_end and not has_zone_leaf:
                    if _xml_span_starts_with_zone(
                        s_fold_xml, fl_pos, fl_end, fl_tag, tokens, starts, ends, idx, xml_end, vocabulary_lower,
                        src_text=src_text,
                        allow_unsigned_clock=allow_unsigned_clock,
                        allow_digit_tail=allow_digit_tail,
                        _depth=_depth + 1,
                        _memo=_memo,
                        _cache=_cache,
                    ):
                        return True
                    return False
            if xml_end_by_char or trans_end_by_char:
                ex_end = _empty_xml_span_end_at(
                    tokens, idx, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                if ex_end is not None and ex_end > idx:
                    idx = ex_end
                    classified = None
                    continue
                if trans_end_by_char and _trans_xml_glued_zone_check(
                    s_fold_xml,
                    trans_end_by_char,
                    tokens,
                    starts,
                    ends,
                    idx,
                    vocabulary_lower,
                    allow_unsigned_clock=allow_unsigned_clock,
                    allow_digit_tail=allow_digit_tail,
                    _depth=_depth + 1,
                    _memo=_memo,
                ):
                    return True
            if (
                tokens[idx][0] in ("other", "unknown")
                and ends[idx] - starts[idx] >= 4
                and _matches_html_numeric_tag(s_fold_xml, starts, ends, idx)
            ):
                return False
        if has_src and not src_text.isascii() and tokens[idx][0] in ("other", "opaque_key", "unknown") and not tokens[idx][1].isascii():
            s_fold_fw, fw_pairs = _get_cached_fw_spans(src_text, starts, idx, _cache)
            resolved_fw = _resolve_fw_container_span(s_fold_fw, fw_pairs, tokens, starts, ends, idx)
            if resolved_fw is not None:
                fw_end, op_pos, close_end, tok_hi = resolved_fw
                fw_span_ok = _cache.setdefault("fw_span_ok", {}) if _cache is not None else None
                fw_ok = None
                fw_has_hard = False
                if fw_span_ok is not None and (idx, fw_end) in fw_span_ok:
                    fw_ok = fw_span_ok[(idx, fw_end)]
                    if not fw_ok:
                        hard_data = _get_cached_hard_barriers(
                            tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                        )
                        fw_has_hard = _has_hard_barrier_in_span(hard_data, idx, fw_end)
                else:
                    fw_barriers = _cache.setdefault("fw_fail_barriers", []) if _cache is not None else None
                    if fw_barriers is not None and not _cache.get("has_zone_xml", True):
                        fb_pos = bisect.bisect_right(fw_barriers, idx)
                        if fb_pos < len(fw_barriers) and fw_barriers[fb_pos] < fw_end:
                            fw_ok = False
                            if fw_span_ok is not None:
                                fw_span_ok[(idx, fw_end)] = False
                    if fw_ok is None:
                        hard_data = _get_cached_hard_barriers(
                            tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                        )
                        fast_fw = _fw_span_fast_xml_result(
                            s_fold_fw,
                            op_pos,
                            close_end,
                            tok_hi,
                            tokens,
                            idx,
                            fw_end,
                            vocabulary_lower,
                            src_text=src_text,
                            starts=starts,
                            ends=ends,
                            hard_barriers=hard_data,
                            _memo=_memo,
                            _cache=_cache,
                        )
                        if fast_fw is not None:
                            fw_ok = fast_fw
                            if fw_span_ok is not None:
                                fw_span_ok[(idx, fw_end)] = fast_fw
                            if not fw_ok:
                                fw_has_hard = _has_hard_barrier_in_span(hard_data, idx, fw_end)
                        elif _has_hard_barrier_in_span(hard_data, idx, fw_end):
                            fw_ok = False
                            fw_has_hard = True
                            if fw_span_ok is not None:
                                fw_span_ok[(idx, fw_end)] = False
                        else:
                            blocked_fw = False
                            if fw_barriers is not None:
                                fb_pos = bisect.bisect_right(fw_barriers, idx)
                                blocked_fw = fb_pos < len(fw_barriers) and fw_barriers[fb_pos] < fw_end
                            if blocked_fw:
                                fw_ok = False
                                if fw_span_ok is not None:
                                    fw_span_ok[(idx, fw_end)] = False
                            else:
                                fw_fail = [] if fw_barriers is not None else None
                                fw_ok = _check_fw_container_span(
                                    s_fold_fw,
                                    op_pos,
                                    close_end,
                                    tok_hi,
                                    vocabulary_lower,
                                    _depth=_depth + 1,
                                    _fail_out=fw_fail,
                                    _memo=_memo,
                                )
                                if fw_span_ok is not None:
                                    fw_span_ok[(idx, fw_end)] = fw_ok
                                if not fw_ok and fw_barriers is not None:
                                    if fw_fail:
                                        fail_t = bisect.bisect_right(starts, op_pos + fw_fail[0]) - 1
                                        if fail_t > idx:
                                            bisect.insort(fw_barriers, fail_t)
                                    elif fw_end - 1 > idx:
                                        bisect.insort(fw_barriers, fw_end - 1)
                if fw_ok:
                    return True
                if fw_end > idx + 1:
                    if not fw_has_hard:
                        em_fw = _classify_empty_or_meta_span(
                            tokens, idx, fw_end, vocabulary_lower,
                            src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                        )
                        if em_fw == "empty":
                            idx = fw_end
                            classified = None
                            continue
                        if isinstance(em_fw, tuple):
                            idx = fw_end
                            allow_unsigned_clock = True
                            allow_digit_tail = em_fw[1]
                            classified = None
                            continue
                    if _fw_span_is_nonzone_json(s_fold_fw, op_pos, close_end, _cache=_cache):
                        return False
        if tokens[idx][0] in ("other", "opaque_key") and ("<" in tokens[idx][1] or not tokens[idx][1].isascii()):
            if (
                _angle_zone_span_end(
                    tokens,
                    idx,
                    vocabulary_lower,
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth,
                    _memo=_memo,
                    _cache=_cache,
                )
                is not None
            ):
                return True
            ang_end = _get_cached_angle_ends(tokens, idx, _cache).get(idx) if has_src else None
            if ang_end is not None and ang_end > idx + 1:
                hard_data = _get_cached_hard_barriers(
                    tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                if not _has_hard_barrier_in_span(hard_data, idx, ang_end):
                    em_ang = _classify_empty_or_meta_span(
                        tokens, idx, ang_end, vocabulary_lower,
                        src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                    )
                    if em_ang == "empty":
                        idx = ang_end
                        classified = None
                        continue
                    if isinstance(em_ang, tuple):
                        idx = ang_end
                        allow_unsigned_clock = True
                        allow_digit_tail = em_ang[1]
                        classified = None
                        continue
        if _is_empty_wrapper_token(tokens[idx], _memo=_memo):
            idx += 1
            continue
        classified = _classify_token_key(tokens, idx, vocabulary_lower, _depth=_depth, _memo=_memo)
        if classified is not None and classified[0] == "meta":
            idx, allow_digit_tail = classified[1], classified[2]
            allow_unsigned_clock = True
            classified = None
            continue
        break
    if (
        _iana_zone_end(tokens, idx, vocabulary_lower, _depth=_depth, _memo=_memo) is not None
        or _is_bad_zone_pair(tokens, idx)
    ):
        return True
    tok = tokens[idx]
    tok_kind, tok_raw = tok
    if tok_kind in ("array", "object"):
        return _is_zone_json_container(
            tok_raw,
            vocabulary_lower,
            allow_unsigned_clock=allow_unsigned_clock,
            allow_digit_tail=allow_digit_tail,
            _depth=_depth,
            _memo=_memo,
        )
    if allow_unsigned_clock and (
        _is_unsigned_clock_offset(tok, vocabulary_lower, _depth=_depth, _memo=_memo)
        or (tok_kind == "word" and tok_raw in ("NaN", "Infinity") and tok_raw.lower() not in vocabulary_lower)
    ):
        return True
    if allow_digit_tail and _is_iana_offset_tail(tok, vocabulary_lower, _depth=_depth, _memo=_memo):
        return True
    if classified is not None:
        if classified[0] == "zone":
            return True
        if classified[0] == "non_zone_compound":
            return False
    if tok_kind == "annotation":
        return True
    if tok_kind == "unknown":
        return _is_zone_text(tok_raw, vocabulary_lower, _depth=_depth, _memo=_memo) or _wrapped_unknown_starts_with_zone(
            tok_raw,
            vocabulary_lower,
            allow_unsigned_clock=allow_unsigned_clock,
            allow_digit_tail=allow_digit_tail,
            _depth=_depth + 1,
            _memo=_memo,
        )
    if tok_kind == "other":
        return _is_zone_other(tok_raw, vocabulary_lower, _depth=_depth, _memo=_memo)
    if tok_kind == "quoted":
        return _is_quoted_zone_token(tok_raw, vocabulary_lower, _memo=_memo)
    if tok_kind == "unclosed":
        return _is_zone_text(tok_raw[1:], vocabulary_lower, _depth=_depth, _memo=_memo)
    if tok_kind == "key":
        key_raw = _decode_key_raw(tok_raw)
        return key_raw.lower() not in (_LABELS | vocabulary_lower) and _is_zone_text(
            key_raw, vocabulary_lower, _depth=_depth, _memo=_memo
        )
    if tok_kind == "opaque_key":
        return _is_zone_opaque_key(tok_raw, vocabulary_lower, _depth=_depth, _memo=_memo)
    return False


def _zone_like_tail_end(
    tokens,
    start,
    vocabulary_lower=frozenset(),
    *,
    clocks_only=False,
    src_text=None,
    starts=None,
    ends=None,
    _after_sep=False,
    _depth=0,
    _memo=None,
    _cache=None,
):
    """Check whether a malformed/contradictory zone tail follows a clock value at `start`.

    Enforces prefix monotonicity by construction:
    - Pure non-key zone tokens that would NOT set `in_unsupported = True` standalone
      are consumed (returning `j > start`, refusing the clock and keeping order invariance).
    - Zone-named keys, dangling zone assigns, zone-key + zone-value pairs, bare TZ words,
      IANA zones, and quoted zone identifiers that WOULD set `in_unsupported = True`
      refuse the clock by returning `start` (leaving `i = start` so the main loop executes
      them normally and sets `in_unsupported = True`).
    - Non-zone bare words, non-zone keys/assignments, and zone-LHS assignments with
      non-zone RHS return `None` (keeping the bound clock and letting the main loop run).
    """
    n_tokens = len(tokens)
    if _depth > 64 or start >= n_tokens:
        if _depth > 64 and _memo is not None:
            _memo["_da"] = _memo.get("_da", 0) + 1
        return None
    if _memo is None:
        _memo = {}
    if _cache is None:
        _cache = {}
    has_src = src_text is not None and starts is not None and ends is not None
    # Phase 1: consume pure non-unsupported zone tokens only.
    j = start
    saw_bad = False
    hard_barriers = None
    angle_end_map = None
    angle_barriers = None
    angle_span_ok = None
    ang_start_checked = False
    ang_start_end = None
    ang_start_empty_end = None
    xml_span_data = None
    xml_start_checked = False
    xml_start_end = None
    xml_start_nonzone = False
    xml_start_empty_end = None
    fw_span_data = None
    fw_barriers = None
    fw_span_ok = None
    fw_start_checked = False
    fw_start_end = None
    fw_start_nonzone = False
    fw_start_empty_end = None
    while j < n_tokens:
        tok_kind, tok_raw = tokens[j]
        if tok_kind == "other":
            if j + 1 < n_tokens and tokens[j + 1][0] == "assign":
                break
        elif _would_set_in_unsupported(tokens, j, vocabulary_lower):
            break
        if tok_kind == "word" and _is_bad_zone_pair(tokens, j):
            saw_bad = True
            j += 2
            continue
        if tok_kind in ("other", "opaque_key", "unknown") and (
            "<" in tok_raw or (has_src and not tok_raw.isascii() and _UNICODE_ANGLE_OPEN_RE.search(tok_raw) is not None)
        ):
            if has_src:
                if xml_span_data is None:
                    xml_span_data = _get_cached_xml_spans(
                        src_text, starts, start, vocabulary_lower, _memo=_memo, _cache=_cache
                    )
                s_fold_xml, xml_end_by_char, xml_span_info, trans_end_by_char = xml_span_data
                if xml_end_by_char and (starts[j] in xml_end_by_char or ends[j] - starts[j] > 1):
                    resolved_xml = _resolve_xml_meta_span(
                        s_fold_xml, xml_end_by_char, xml_span_info, tokens, starts, ends, j,
                        src_text=src_text, trans_end_by_char=trans_end_by_char, _cache=_cache,
                    )
                else:
                    resolved_xml = None
                if resolved_xml is not None:
                    xml_end, ok_xml, clean_end, has_zone_leaf, is_empty_xml, fl_pos, fl_end, fl_tag = resolved_xml
                    if ok_xml:
                        has_barrier = _span_has_barrier(tokens, j, xml_end, vocabulary_lower, _cache, _memo=_memo)
                        if j == start:
                            xml_start_checked = True
                            xml_start_end = xml_end
                        if not has_barrier:
                            saw_bad = True
                            j = xml_end
                            continue
                        break
                    if j == start:
                        xml_start_checked = True
                        xml_start_end = None
                        if is_empty_xml and clean_end:
                            xml_start_empty_end = xml_end
                            break
                        if clean_end and not has_zone_leaf:
                            if _xml_span_starts_with_zone(
                                s_fold_xml, fl_pos, fl_end, fl_tag, tokens, starts, ends, j, xml_end, vocabulary_lower,
                                src_text=src_text, _depth=_depth + 1, _memo=_memo, _cache=_cache,
                            ):
                                xml_start_end = xml_end
                            else:
                                xml_start_nonzone = True
                            break
                elif j == start:
                    xml_start_checked = True
                    xml_start_end = None
                    if xml_end_by_char or trans_end_by_char:
                        ex_end = _empty_xml_span_end_at(
                            tokens, j, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                        )
                        if ex_end is not None and ex_end > j:
                            xml_start_empty_end = ex_end
                            break
                        if trans_end_by_char and _trans_xml_glued_zone_check(
                            s_fold_xml,
                            trans_end_by_char,
                            tokens,
                            starts,
                            ends,
                            j,
                            vocabulary_lower,
                            _depth=_depth + 1,
                            _memo=_memo,
                        ):
                            xml_start_end = j + 1
                            break
                    if (
                        tok_kind in ("other", "unknown")
                        and ends[j] - starts[j] >= 4
                        and starts[j] < len(s_fold_xml)
                        and s_fold_xml[starts[j]] in "<(["
                        and _matches_html_numeric_tag(s_fold_xml, starts, ends, j)
                    ):
                        xml_start_nonzone = True
                        break
            if tok_kind in ("other", "opaque_key") and (
                ("<" in tok_raw and (not tok_raw.isascii() or tok_raw.count("<") > tok_raw.count(">")))
                or (not tok_raw.isascii() and _UNICODE_ANGLE_OPEN_RE.search(tok_raw) is not None)
            ):
                if angle_end_map is None:
                    angle_end_map = _get_cached_angle_ends(tokens, start, _cache)
                ang_end = angle_end_map.get(j)
                if ang_end is not None:
                    if angle_span_ok is None:
                        angle_barriers = _cache.get("angle_fail_barriers")
                        if angle_barriers is None:
                            angle_barriers = []
                            _cache["angle_fail_barriers"] = angle_barriers
                        angle_span_ok = _cache.get("angle_span_ok")
                        if angle_span_ok is None:
                            angle_span_ok = {}
                            _cache["angle_span_ok"] = angle_span_ok
                    if hard_barriers is None and has_src:
                        hard_barriers = _get_cached_hard_barriers(
                            tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                        )
                    if _has_hard_barrier_in_span(hard_barriers, j, ang_end):
                        ang_has_hard = True
                        if j == start:
                            ang_start_checked = True
                            if _cache.get("has_zone_xml", True):
                                fast_ang = _angle_span_fast_xml_result(
                                    tokens,
                                    j,
                                    ang_end,
                                    vocabulary_lower,
                                    src_text=src_text,
                                    starts=starts,
                                    ends=ends,
                                    hard_barriers=hard_barriers,
                                    _memo=_memo,
                                    _cache=_cache,
                                    _skip_any_hard=True,
                                )
                                ok_ang_hard = fast_ang is not None and fast_ang[0]
                            else:
                                ok_ang_hard = False
                            angle_span_ok[(j, ang_end)] = ok_ang_hard
                            ang_start_end = ang_end if ok_ang_hard else None
                    else:
                        ang_has_hard = False
                        b_pos = bisect.bisect_right(angle_barriers, j)
                        if not (b_pos < len(angle_barriers) and angle_barriers[b_pos] < ang_end):
                            has_barrier = _span_has_barrier(tokens, j, ang_end, vocabulary_lower, _cache, _memo=_memo)
                            if has_barrier:
                                if j == start:
                                    ang_start_checked = True
                                    if (j, ang_end) in angle_span_ok:
                                        ok_ang_start = angle_span_ok[(j, ang_end)]
                                        fail_t = -1
                                    else:
                                        fast_ang = _angle_span_fast_xml_result(
                                            tokens,
                                            j,
                                            ang_end,
                                            vocabulary_lower,
                                            src_text=src_text,
                                            starts=starts,
                                            ends=ends,
                                            hard_barriers=hard_barriers,
                                            _memo=_memo,
                                            _cache=_cache,
                                        )
                                        if fast_ang is not None:
                                            ok_ang_start, fail_t = fast_ang
                                        else:
                                            ok_ang_start, fail_t = _angle_zone_span_validate(
                                                tokens, j, ang_end, vocabulary_lower, _memo=_memo
                                            )
                                        angle_span_ok[(j, ang_end)] = ok_ang_start
                                    ang_start_end = ang_end if ok_ang_start else None
                                    if not ok_ang_start and fail_t > j:
                                        bisect.insort(angle_barriers, fail_t)
                            else:
                                if (j, ang_end) in angle_span_ok:
                                    ok = angle_span_ok[(j, ang_end)]
                                    fail_t = -1
                                else:
                                    fast_ang = _angle_span_fast_xml_result(
                                        tokens,
                                        j,
                                        ang_end,
                                        vocabulary_lower,
                                        src_text=src_text,
                                        starts=starts,
                                        ends=ends,
                                        hard_barriers=hard_barriers,
                                        _memo=_memo,
                                        _cache=_cache,
                                    )
                                    if fast_ang is not None:
                                        ok, fail_t = fast_ang
                                    else:
                                        ok, fail_t = _angle_zone_span_validate(
                                            tokens, j, ang_end, vocabulary_lower, _memo=_memo
                                        )
                                    angle_span_ok[(j, ang_end)] = ok
                                if j == start:
                                    ang_start_checked = True
                                    ang_start_end = ang_end if ok else None
                                if ok:
                                    saw_bad = True
                                    j = ang_end
                                    continue
                                if fail_t > j:
                                    bisect.insort(angle_barriers, fail_t)
                    if j == start and ang_start_end is None and ang_end > start + 1 and not ang_has_hard:
                        em_ang = _classify_empty_or_meta_span(
                            tokens, j, ang_end, vocabulary_lower,
                            src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                        )
                        if em_ang == "empty":
                            ang_start_empty_end = ang_end
                        elif isinstance(em_ang, tuple):
                            if _is_zone_value_at(
                                tokens, ang_end, vocabulary_lower, allow_unsigned_clock=True, allow_digit_tail=em_ang[1],
                                src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache,
                            ):
                                ang_start_end = ang_end
                elif j == start:
                    ang_start_checked = True
                    ang_start_end = None
        if has_src and not src_text.isascii() and tok_kind in ("other", "opaque_key", "unknown") and not tok_raw.isascii():
            if fw_span_data is None:
                fw_span_data = _get_cached_fw_spans(src_text, starts, start, _cache)
            s_fold_fw, fw_pairs = fw_span_data
            resolved_fw = _resolve_fw_container_span(s_fold_fw, fw_pairs, tokens, starts, ends, j)
            if resolved_fw is not None:
                fw_end, op_pos, close_end, tok_hi = resolved_fw
                if fw_span_ok is None:
                    fw_barriers = _cache.get("fw_fail_barriers")
                    if fw_barriers is None:
                        fw_barriers = []
                        _cache["fw_fail_barriers"] = fw_barriers
                    fw_span_ok = _cache.get("fw_span_ok")
                    if fw_span_ok is None:
                        fw_span_ok = {}
                        _cache["fw_span_ok"] = fw_span_ok
                if hard_barriers is None:
                    hard_barriers = _get_cached_hard_barriers(
                        tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                    )
                fw_eval_ok = False
                fw_has_barrier = False
                fw_has_hard = False
                if _has_hard_barrier_in_span(hard_barriers, j, fw_end):
                    fw_has_barrier = True
                    fw_has_hard = True
                    if j == start:
                        fw_start_checked = True
                        if _cache.get("has_zone_xml", True):
                            fast_fw = _fw_span_fast_xml_result(
                                s_fold_fw,
                                op_pos,
                                close_end,
                                tok_hi,
                                tokens,
                                j,
                                fw_end,
                                vocabulary_lower,
                                src_text=src_text,
                                starts=starts,
                                ends=ends,
                                hard_barriers=hard_barriers,
                                _memo=_memo,
                                _cache=_cache,
                                _skip_any_hard=True,
                            )
                        else:
                            fast_fw = None
                        fw_eval_ok = fast_fw is True
                        fw_span_ok[(j, fw_end)] = fw_eval_ok
                        fw_start_end = fw_end if fw_eval_ok else None
                else:
                    fb_pos = bisect.bisect_right(fw_barriers, j)
                    if fb_pos < len(fw_barriers) and fw_barriers[fb_pos] < fw_end:
                        if j == start:
                            fw_start_checked = True
                            fw_start_end = None
                        fw_eval_ok = False
                    else:
                        fw_has_barrier = _span_has_barrier(tokens, j, fw_end, vocabulary_lower, _cache, _memo=_memo)
                        if fw_has_barrier:
                            if j == start:
                                fw_start_checked = True
                                if (j, fw_end) in fw_span_ok:
                                    fw_eval_ok = fw_span_ok[(j, fw_end)]
                                else:
                                    fast_fw = _fw_span_fast_xml_result(
                                        s_fold_fw,
                                        op_pos,
                                        close_end,
                                        tok_hi,
                                        tokens,
                                        j,
                                        fw_end,
                                        vocabulary_lower,
                                        src_text=src_text,
                                        starts=starts,
                                        ends=ends,
                                        hard_barriers=hard_barriers,
                                        _memo=_memo,
                                        _cache=_cache,
                                    )
                                    if fast_fw is not None:
                                        fw_eval_ok = fast_fw
                                        fw_span_ok[(j, fw_end)] = fast_fw
                                    else:
                                        fw_fail = []
                                        fw_eval_ok = _check_fw_container_span(
                                            s_fold_fw,
                                            op_pos,
                                            close_end,
                                            tok_hi,
                                            vocabulary_lower,
                                            _depth=1,
                                            _fail_out=fw_fail,
                                            _memo=_memo,
                                        )
                                        fw_span_ok[(j, fw_end)] = fw_eval_ok
                                        if not fw_eval_ok:
                                            if fw_fail:
                                                fail_t = bisect.bisect_right(starts, op_pos + fw_fail[0]) - 1
                                                if fail_t > j:
                                                    bisect.insort(fw_barriers, fail_t)
                                            elif fw_end - 1 > j:
                                                bisect.insort(fw_barriers, fw_end - 1)
                                fw_start_end = fw_end if fw_eval_ok else None
                        else:
                            if (j, fw_end) in fw_span_ok:
                                fw_eval_ok = fw_span_ok[(j, fw_end)]
                            else:
                                fast_fw = _fw_span_fast_xml_result(
                                    s_fold_fw,
                                    op_pos,
                                    close_end,
                                    tok_hi,
                                    tokens,
                                    j,
                                    fw_end,
                                    vocabulary_lower,
                                    src_text=src_text,
                                    starts=starts,
                                    ends=ends,
                                    hard_barriers=hard_barriers,
                                    _memo=_memo,
                                    _cache=_cache,
                                )
                                if fast_fw is not None:
                                    fw_eval_ok = fast_fw
                                    fw_span_ok[(j, fw_end)] = fast_fw
                                else:
                                    fw_fail = []
                                    fw_eval_ok = _check_fw_container_span(
                                        s_fold_fw,
                                        op_pos,
                                        close_end,
                                        tok_hi,
                                        vocabulary_lower,
                                        _depth=1,
                                        _fail_out=fw_fail,
                                        _memo=_memo,
                                    )
                                    fw_span_ok[(j, fw_end)] = fw_eval_ok
                                    if not fw_eval_ok:
                                        if fw_fail:
                                            fail_t = bisect.bisect_right(starts, op_pos + fw_fail[0]) - 1
                                            if fail_t > j:
                                                bisect.insort(fw_barriers, fail_t)
                                        elif fw_end - 1 > j:
                                            bisect.insort(fw_barriers, fw_end - 1)
                            if j == start:
                                fw_start_checked = True
                                fw_start_end = fw_end if fw_eval_ok else None
                if fw_eval_ok:
                    if not fw_has_barrier:
                        saw_bad = True
                        j = fw_end
                        continue
                    break
                if fw_end == j + 1:
                    break
                if j == start and fw_end > start + 1:
                    if not fw_has_hard:
                        em_fw = _classify_empty_or_meta_span(
                            tokens, j, fw_end, vocabulary_lower,
                            src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                        )
                        if em_fw == "empty":
                            fw_start_empty_end = fw_end
                            break
                        if isinstance(em_fw, tuple):
                            if _is_zone_value_at(
                                tokens, fw_end, vocabulary_lower, allow_unsigned_clock=True, allow_digit_tail=em_fw[1],
                                src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache,
                            ):
                                fw_start_end = fw_end
                            else:
                                fw_start_nonzone = True
                            break
                    if _fw_span_is_nonzone_json(s_fold_fw, op_pos, close_end, _cache=_cache):
                        fw_start_nonzone = True
                        break
            elif j == start:
                fw_start_checked = True
                fw_start_end = None
        if (
            (
                tok_kind == "unknown"
                and (
                    (not _after_sep and not (tok_raw and tok_raw[0] in "{["))
                    or _is_zone_text(tok_raw, vocabulary_lower, _memo=_memo)
                )
            )
            or (
                tok_kind == "other"
                and tok_raw not in _ALL_ANGLE_SINGLE_SET
                and _is_zone_other(tok_raw, vocabulary_lower, _memo=_memo)
            )
            or (tok_kind == "quoted" and _is_quoted_zone_token(tok_raw, vocabulary_lower, _memo=_memo))
            or (tok_kind == "unclosed" and _is_zone_text(tok_raw[1:], vocabulary_lower, _memo=_memo))
            or (tok_kind == "array" and _is_zone_array(tok_raw, vocabulary_lower, _memo=_memo))
            or (tok_kind == "object" and _is_zone_object(tok_raw, vocabulary_lower, _memo=_memo))
        ):
            saw_bad = True
            j += 1
            continue
        if saw_bad and tok_kind == "annotation":
            j += 1
            continue
        break
    if saw_bad:
        return j
    if xml_start_checked and xml_start_end is not None:
        return start
    if fw_start_checked and fw_start_end is not None:
        return start
    if ang_start_checked and ang_start_end is not None:
        return start
    if xml_start_nonzone or fw_start_nonzone:
        return None

    # Phase 2: leading empty quote(s) `""`, empty wrapper(s) `()`/`[]`/`{}`/`"()"`/`{"": ""}`, empty XML/FW/angle spans,
    # or slash `/` (or comma `,` in `clocks_only`) followed by a zone tail.
    tok_kind, tok_raw = tokens[start]
    sep_chars = ("/", ",") if clocks_only else ("/",)
    is_sep_head = tok_kind == "separator" and tok_raw in sep_chars
    head_empty_span_end = xml_start_empty_end or fw_start_empty_end or ang_start_empty_end
    is_phase2_head = (
        is_sep_head
        or head_empty_span_end is not None
        or (
            _is_empty_wrapper_token(tokens[start], _memo=_memo)
            and not (start + 1 < n_tokens and tokens[start + 1][0] == "assign")
        )
    )
    if is_phase2_head:
        skipped_barrier = False
        if head_empty_span_end is not None:
            if _span_has_barrier(tokens, start, head_empty_span_end, vocabulary_lower, _cache, _memo=_memo):
                skipped_barrier = True
            k = head_empty_span_end
        else:
            k = start + 1
        crossed_sep = is_sep_head
        while k < n_tokens:
            kt, kr = tokens[k]
            if kt == "separator" and kr in sep_chars:
                crossed_sep = True
                k += 1
                continue
            if has_src and kt in ("other", "opaque_key", "unknown") and ("<" in kr or not kr.isascii()):
                ex_k = _empty_xml_span_end_at(
                    tokens, k, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                if ex_k is not None and ex_k > k:
                    if _span_has_barrier(tokens, k, ex_k, vocabulary_lower, _cache, _memo=_memo):
                        skipped_barrier = True
                    k = ex_k
                    continue
                if not src_text.isascii() and not kr.isascii():
                    if fw_span_data is None:
                        fw_span_data = _get_cached_fw_spans(src_text, starts, start, _cache)
                    rfw_k = _resolve_fw_container_span(fw_span_data[0], fw_span_data[1], tokens, starts, ends, k)
                    if rfw_k is not None and rfw_k[0] > k + 1:
                        if hard_barriers is None:
                            hard_barriers = _get_cached_hard_barriers(
                                tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                            )
                        if not _has_hard_barrier_in_span(hard_barriers, k, rfw_k[0]) and _classify_empty_or_meta_span(
                            tokens, k, rfw_k[0], vocabulary_lower,
                            src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                        ) == "empty":
                            if _span_has_barrier(tokens, k, rfw_k[0], vocabulary_lower, _cache, _memo=_memo):
                                skipped_barrier = True
                            k = rfw_k[0]
                            continue
                if kt in ("other", "opaque_key") and (
                    ("<" in kr and (not kr.isascii() or kr.count("<") > kr.count(">")))
                    or (not kr.isascii() and _UNICODE_ANGLE_OPEN_RE.search(kr) is not None)
                ):
                    if angle_end_map is None:
                        angle_end_map = _get_cached_angle_ends(tokens, start, _cache)
                    ae_k = angle_end_map.get(k)
                    if ae_k is not None and ae_k > k + 1:
                        skip_ae_check = False
                        if angle_barriers:
                            em_one = _cache.get("em_tok_one")
                            if em_one:
                                ab_p = bisect.bisect_right(angle_barriers, k)
                                if ab_p < len(angle_barriers) and angle_barriers[ab_p] < ae_k and em_one.get(angle_barriers[ab_p]) == (None, None):
                                    skip_ae_check = True
                        if not skip_ae_check:
                            if hard_barriers is None:
                                hard_barriers = _get_cached_hard_barriers(
                                    tokens, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                                )
                            if not _has_hard_barrier_in_span(hard_barriers, k, ae_k) and _classify_empty_or_meta_span(
                                tokens, k, ae_k, vocabulary_lower,
                                src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache,
                            ) == "empty":
                                if _span_has_barrier(tokens, k, ae_k, vocabulary_lower, _cache, _memo=_memo):
                                    skipped_barrier = True
                                k = ae_k
                                continue
            if _is_empty_wrapper_token(tokens[k], _memo=_memo) and not (
                k + 1 < n_tokens and tokens[k + 1][0] == "assign"
            ):
                k += 1
                continue
            break
        if k >= n_tokens:
            return None
        nk, nr = tokens[k]
        if nk == "other" and has_src and xml_span_data is None:
            xml_span_data = _cache.get("xml")
        if (
            nk == "other"
            and has_src
            and xml_span_data is not None
            and xml_span_data[1]
            and starts[k] in xml_span_data[1]
            and (k + 1 >= n_tokens or tokens[k + 1][0] != "assign")
        ):
            resolved_k = _resolve_xml_meta_span(
                xml_span_data[0], xml_span_data[1], xml_span_data[2], tokens, starts, ends, k,
                src_text=src_text, trans_end_by_char=xml_span_data[3], _cache=_cache,
            )
            if (
                resolved_k is not None
                and not resolved_k[1]
                and resolved_k[2]
                and not resolved_k[3]
                and not resolved_k[4]
                and not _xml_span_starts_with_zone(
                    xml_span_data[0], resolved_k[5], resolved_k[6], resolved_k[7],
                    tokens, starts, ends, k, resolved_k[0], vocabulary_lower,
                    src_text=src_text, _depth=_depth + 1, _memo=_memo, _cache=_cache,
                )
            ):
                return None
        elif (
            nk == "word"
            and nr.isascii()
            and (
                (len(nr) == 1 and nr != "z" and nr != "Z")
                or nr.lower() in _LABELS
            )
            and (
                k + 1 >= n_tokens
                or (
                    tokens[k + 1][0] not in ("assign", "separator")
                    and not _is_empty_wrapper_token(tokens[k + 1], _memo=_memo)
                )
            )
        ):
            return None
        after_sep = _after_sep or crossed_sep
        q_cache_key = None
        if (
            nk == "quoted"
            and (k + 1 >= n_tokens or (tokens[k + 1][0] not in ("assign", "separator") and not _is_empty_wrapper_token(tokens[k + 1], _memo=_memo)))
            and _clean_meta_key(nr, _memo=_memo).lower() not in _ZONE_META_KEYS
        ):
            q_none = _cache.get("q_tail_none")
            q_cache_key = (nr, clocks_only)
            if q_none is not None and q_cache_key in q_none:
                return None
        sub_end = _zone_like_tail_end(
            tokens,
            k,
            vocabulary_lower,
            clocks_only=clocks_only,
            src_text=src_text,
            starts=starts,
            ends=ends,
            _after_sep=after_sep,
            _depth=_depth + 1,
            _memo=_memo,
            _cache=_cache,
        )
        if sub_end is not None:
            return start if skipped_barrier else sub_end
        if q_cache_key is not None:
            q_none = _cache.get("q_tail_none")
            if q_none is None:
                _cache["q_tail_none"] = {q_cache_key}
            else:
                q_none.add(q_cache_key)
        if nk == "annotation" and not _would_set_in_unsupported(tokens, k, vocabulary_lower):
            if skipped_barrier:
                return start
            j = k + 1
            while j < len(tokens) and not _would_set_in_unsupported(tokens, j, vocabulary_lower):
                if _is_bad_zone_pair(tokens, j):
                    j += 2
                    continue
                jk, jr = tokens[j]
                if (
                    jk == "annotation"
                    or (jk == "unknown" and (not after_sep or _is_zone_text(jr, vocabulary_lower, _memo=_memo)))
                    or (jk == "other" and _is_zone_other(jr, vocabulary_lower, _memo=_memo))
                    or (jk == "quoted" and _is_quoted_zone_token(jr, vocabulary_lower, _memo=_memo))
                    or (jk == "unclosed" and _is_zone_text(jr[1:], vocabulary_lower, _memo=_memo))
                    or (jk == "array" and _is_zone_array(jr, vocabulary_lower, _memo=_memo))
                    or (jk == "object" and _is_zone_object(jr, vocabulary_lower, _memo=_memo))
                ):
                    j += 1
                    continue
                break
            return j
        if (
            nk == "word"
            and nr.upper() in ("UTC", "GMT", "Z")
            and not (
                _is_real_assignment(tokens, k)
                and not _is_zone_value_at(
                    tokens,
                    k + 2,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                )
                and not _is_empty_rhs(
                    tokens, k + 2, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
            )
        ):
            return start if skipped_barrier else k
        return None

    # Phase 3: zone-contradicting tokens that WOULD set `in_unsupported = True` ->
    # refuse the clock AND leave `i = start` so the main loop sets `in_unsupported = True`.
    if (
        xml_start_end
        if xml_start_checked
        else (
            _xml_meta_span_end(
                tokens, start, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
            )
            if has_src
            and tok_kind in ("other", "opaque_key", "unknown")
            and ("<" in tok_raw or not tok_raw.isascii())
            else None
        )
    ) is not None:
        return start
    if (
        fw_start_end
        if fw_start_checked
        else (
            _fw_container_span_end(
                tokens, start, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
            )
            if has_src
            and not src_text.isascii()
            and tok_kind in ("other", "opaque_key", "unknown")
            and not tok_raw.isascii()
            else None
        )
    ) is not None:
        return start
    if (
        ang_start_end
        if ang_start_checked
        else (
            _angle_zone_span_end(
                tokens, start, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
            )
            if tok_kind in ("other", "opaque_key") and ("<" in tok_raw or not tok_raw.isascii())
            else None
        )
    ) is not None:
        return start
    if tok_kind == "assign":
        return (
            start
            if _is_zone_value_at(
                tokens, start + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
            )
            else None
        )
    if tok_kind == "key":
        key_raw = _decode_key_raw(tok_raw)
        if _is_empty_wrapper(key_raw):
            return (
                start
                if _is_zone_value_at(
                    tokens, start + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
                )
                else None
            )
        key_peeled = _clean_meta_key(key_raw, _memo=_memo)
        ckind = _classify_compound_text(key_raw, key_peeled, vocabulary_lower, _memo=_memo)
        if ckind == "meta_simple":
            if _is_zone_value_at(
                tokens,
                start + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            ):
                return start
            return None
        if ckind == "meta_compound":
            if _is_zone_value_at(
                tokens,
                start + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                allow_digit_tail=_zone_key_takes_digit_tail(key_peeled),
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            ):
                return start
            return None
        if ckind == "non_zone_compound":
            return None
        if ckind in ("zone", "simple_zone") or (
            key_peeled.lower() not in (_LABELS | vocabulary_lower)
            and _is_zone_text(key_raw, vocabulary_lower, _memo=_memo)
        ):
            if (
                _is_dangling_rhs(tokens, start + 1)
                or _is_empty_rhs(
                    tokens, start + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                or _is_zone_value_at(
                    tokens,
                    start + 1,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=_zone_key_takes_digit_tail(key_raw),
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                )
            ):
                return start
        return None
    if tok_kind == "opaque_key":
        lhs = _strip_trailing_assign_ops(tok_raw.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
        if lhs and _is_empty_wrapper(lhs):
            return (
                start
                if _is_zone_value_at(
                    tokens, start + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
                )
                else None
            )
        lhs_peeled = _clean_meta_key(lhs, _memo=_memo)
        ckind = _classify_compound_text(lhs, lhs_peeled, vocabulary_lower, _memo=_memo)
        if ckind == "meta_simple":
            if _is_zone_value_at(
                tokens,
                start + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            ):
                return start
            return None
        if ckind == "meta_compound":
            if _is_zone_value_at(
                tokens,
                start + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                allow_digit_tail=_zone_key_takes_digit_tail(lhs_peeled),
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            ):
                return start
            return None
        if ckind == "non_zone_compound":
            return None
        if ckind in ("zone", "simple_zone") or _is_zone_opaque_key(tok_raw, vocabulary_lower, _memo=_memo):
            if (
                _is_dangling_rhs(tokens, start + 1)
                or _is_empty_rhs(
                    tokens, start + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                or _is_zone_value_at(
                    tokens,
                    start + 1,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=_zone_key_takes_digit_tail(lhs),
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                )
            ):
                return start
        return None
    if start + 1 < len(tokens) and tokens[start + 1][0] == "assign":
        if _is_empty_key(tok_raw) or _is_empty_wrapper_token(tokens[start]):
            return (
                start
                if _is_zone_value_at(
                    tokens, start + 2, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _depth=_depth + 1, _memo=_memo, _cache=_cache
                )
                else None
            )
        meta_cand = None
        if tok_kind in ("word", "quoted", "other", "unknown"):
            meta_cand = tok_raw
        elif tok_kind == "array":
            meta_cand = _extract_wrapped_array_string(tok_raw)
        is_known_zone_lhs = False
        if meta_cand is not None:
            key_peeled = _clean_meta_key(meta_cand, _memo=_memo)
            ckind = _classify_compound_text(meta_cand, key_peeled, vocabulary_lower, _memo=_memo)
            if ckind == "meta_simple":
                if _is_zone_value_at(
                    tokens,
                    start + 2,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                ):
                    return start
                return None
            if ckind == "meta_compound":
                if _is_zone_value_at(
                    tokens,
                    start + 2,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=_zone_key_takes_digit_tail(key_peeled),
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                ):
                    return start
                return None
            if ckind == "non_zone_compound":
                return None
            if ckind in ("zone", "simple_zone"):
                is_known_zone_lhs = True
        if is_known_zone_lhs or _is_zone_lhs(tokens, start, vocabulary_lower, _memo=_memo):
            if (
                not _is_real_assignment(tokens, start)
                or _is_empty_rhs(
                    tokens, start + 2, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                or _is_zone_value_at(
                    tokens,
                    start + 2,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=(
                        tok_kind in ("word", "quoted", "other")
                        and _zone_key_takes_digit_tail(_unquote_json(tok_raw) if tok_kind == "quoted" else tok_raw)
                    ),
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                )
            ):
                return start
        return None
    iana_end = _iana_zone_end(tokens, start, vocabulary_lower, _memo=_memo) if start + 2 < len(tokens) else None
    if iana_end is not None:
        if tokens[iana_end - 1][0] in ("key", "opaque_key"):
            if (
                not _is_dangling_rhs(tokens, iana_end)
                and not _is_empty_rhs(
                    tokens, iana_end, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
                )
                and not _is_zone_value_at(
                    tokens,
                    iana_end,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _depth=_depth + 1,
                    _memo=_memo,
                    _cache=_cache,
                )
            ):
                return None
        elif (
            _is_real_assignment(tokens, iana_end - 1)
            and not _is_empty_rhs(
                tokens, iana_end + 1, vocabulary_lower, src_text=src_text, starts=starts, ends=ends, _memo=_memo, _cache=_cache
            )
            and not _is_zone_value_at(
                tokens,
                iana_end + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            )
        ):
            return None
        return start
    meta_cand = None
    if tok_kind in ("word", "quoted", "other", "unknown"):
        meta_cand = _extract_wrapped_array_from_text(tok_raw, _memo=_memo) if tok_kind in ("unknown", "other") else None
        if meta_cand is None:
            meta_cand = tok_raw
    elif tok_kind == "array":
        meta_cand = _extract_wrapped_array_string(tok_raw)
    if meta_cand is not None:
        key_peeled = _clean_meta_key(meta_cand, _memo=_memo)
        meta_name = key_peeled.lower()
        if meta_name in _ZONE_META_KEYS and meta_name not in vocabulary_lower:
            if _is_zone_value_at(
                tokens,
                start + 1,
                vocabulary_lower,
                allow_unsigned_clock=True,
                src_text=src_text,
                starts=starts,
                ends=ends,
                _depth=_depth + 1,
                _memo=_memo,
                _cache=_cache,
            ):
                return start
        elif start + 1 < len(tokens) and _is_empty_wrapper_token(tokens[start + 1]):
            non_empty = _get_cached_non_empty_tok_idx(tokens, _cache)
            next_pos = bisect.bisect_right(non_empty, start)
            if next_pos < len(non_empty):
                next_ne = non_empty[next_pos]
                if tokens[next_ne][0] == "assign":
                    ckind = _classify_compound_text(meta_cand, key_peeled, vocabulary_lower, _memo=_memo)
                    if ckind == "meta_compound" and _is_zone_value_at(
                        tokens,
                        next_ne + 1,
                        vocabulary_lower,
                        allow_unsigned_clock=True,
                        allow_digit_tail=_zone_key_takes_digit_tail(key_peeled),
                        src_text=src_text,
                        starts=starts,
                        ends=ends,
                        _depth=_depth + 1,
                        _memo=_memo,
                        _cache=_cache,
                    ):
                        return start
    if (
        tok_kind == "word"
        and tok_raw.lower() not in (_LABELS | vocabulary_lower)
        and (
            _is_tz_abbrev(tok_raw)
            or _is_compound_zone_name(tok_raw, vocabulary_lower, _memo=_memo)
            or (
                tok_raw.upper() in ("UTC", "GMT", "Z")
                and start + 1 < len(tokens)
                and _is_bad_zone_continuation(tokens[start + 1])
            )
            or (
                tok_raw.upper() == "UT"
                and start + 1 < len(tokens)
                and tokens[start + 1][0] == "other"
                and _is_bad_zone_continuation(tokens[start + 1])
            )
        )
    ):
        return start
    if tok_kind == "quoted" and _would_set_in_unsupported(tokens, start, vocabulary_lower) and _is_quoted_zone_token(
        tok_raw, vocabulary_lower, _memo=_memo
    ):
        return start
    return None


class _Receipt:
    def __init__(
        self,
        channels,
        *,
        _vocab_lower=None,
        _clock_memo=None,
        _sub_text_memo=None,
        _sub_obj_memo=None,
    ):
        self.vocabulary = channels if isinstance(channels, frozenset) else frozenset(channels)
        self.vocabulary_lower = (
            _vocab_lower if _vocab_lower is not None else frozenset(channel.lower() for channel in self.vocabulary)
        )
        self.channels = set()
        self.instants = set()
        self.invalid = False
        self.partial = False
        self.saw_clock_claim = False
        self._clock_memo = {} if _clock_memo is None else _clock_memo
        self._sub_text_memo = {} if _sub_text_memo is None else _sub_text_memo
        self._sub_obj_memo = {} if _sub_obj_memo is None else _sub_obj_memo

    def _spawn(self):
        return _Receipt(
            self.vocabulary,
            _vocab_lower=self.vocabulary_lower,
            _clock_memo=self._clock_memo,
            _sub_text_memo=self._sub_text_memo,
            _sub_obj_memo=self._sub_obj_memo,
        )

    def _run_sub_text(self, inner, clocks_only):
        mkey = (inner, clocks_only)
        cached = self._sub_text_memo.get(mkey)
        if cached is not None:
            return cached
        if clocks_only and inner and "0" <= inner[0] <= "9" and _INSTANT.fullmatch(inner):
            claim = self._clock_memo.get(inner, ...)
            if claim is ...:
                claim = _clock(inner)
                self._clock_memo[inner] = claim
            if claim is None:
                res = ((), (), False, True, True)
            else:
                instants, invalid = claim
                res = ((), tuple(instants), invalid, False, True)
            self._sub_text_memo[mkey] = res
            return res
        if not clocks_only and len(inner) >= 2 and inner[0] == "{" and inner[-1] == "}":
            k_j = 1
            n_in = len(inner)
            while k_j < n_in - 1 and inner[k_j] in _ASCII_SPACE:
                k_j += 1
            if k_j < n_in and (inner[k_j] == '"' or inner[k_j] == "}"):
                try:
                    jval, jend = _JSON.raw_decode(inner, 0)
                except (ValueError, RecursionError):
                    jval, jend = None, -1
                if jend == n_in:
                    ch_set = None
                    inst_set = None
                    inst_tup = ()
                    inv = False
                    part = False
                    saw = False
                    vocab = self.vocabulary
                    for k_o, v_o in jval:
                        name = k_o.strip().lower()
                        if name in _CHANNEL_LABELS:
                            if isinstance(v_o, str):
                                vs = v_o.strip()
                                if vs in vocab:
                                    if ch_set is None:
                                        ch_set = {vs}
                                    else:
                                        ch_set.add(vs)
                                else:
                                    inv = True
                            else:
                                inv = True
                        elif name in _CLOCK_LABELS:
                            saw = True
                            if isinstance(v_o, str):
                                _, s_inst, s_inv, s_part, _ = self._run_sub_text(v_o, True)
                                if not s_inst and not s_inv and not s_part:
                                    s_inv = True
                                if s_inst:
                                    if inst_set is not None:
                                        inst_set.update(s_inst)
                                    elif not inst_tup:
                                        inst_tup = s_inst
                                    else:
                                        inst_set = set(inst_tup)
                                        inst_set.update(s_inst)
                                inv |= s_inv
                                part |= s_part
                            else:
                                inv = True
                        else:
                            part = True
                    res = (
                        () if ch_set is None else tuple(ch_set),
                        inst_tup if inst_set is None else tuple(inst_set),
                        inv,
                        part,
                        saw,
                    )
                    self._sub_text_memo[mkey] = res
                    return res
        sub = self._spawn()
        sub.text(inner, clocks_only=clocks_only)
        res = (tuple(sub.channels), tuple(sub.instants), sub.invalid, sub.partial, sub.saw_clock_claim)
        self._sub_text_memo[mkey] = res
        return res

    def _run_sub_obj(self, raw):
        obj_key = None
        if len(raw) <= 8:
            ok_hash = True
            for _, v in raw:
                if isinstance(v, list):
                    ok_hash = False
                    break
            if ok_hash:
                obj_key = tuple((k, type(v), v) for k, v in raw)
                cached = self._sub_obj_memo.get(obj_key)
                if cached is not None:
                    return cached
        sub = self._spawn()
        sub.object(raw)
        res = (tuple(sub.channels), tuple(sub.instants), sub.invalid, sub.partial, sub.saw_clock_claim)
        if obj_key is not None:
            self._sub_obj_memo[obj_key] = res
        return res

    def channel(self, value):
        if isinstance(value, str):
            value = value.strip()
            if value in self.vocabulary:
                self.channels.add(value)
                return
        self.invalid = True

    def clock(self, value):
        self.saw_clock_claim = True
        claim = self._clock_memo.get(value, ...)
        if claim is ...:
            claim = _clock(value)
            self._clock_memo[value] = claim
        if claim is None:
            self.partial = True
            return False
        instants, invalid = claim
        self.instants.update(instants)
        self.invalid |= invalid
        return True

    def text(self, text, *, clocks_only=False):
        if clocks_only and _CLOCKS_ONLY_EMPTY_RE.fullmatch(text):
            self.saw_clock_claim = True
            self.invalid = True
            return
        src_text = _unquote(text)
        if not clocks_only and len(src_text) >= 2 and src_text[0] == "{" and src_text[-1] == "}":
            k_j = 1
            n_src = len(src_text)
            while k_j < n_src - 1 and src_text[k_j] in _ASCII_SPACE:
                k_j += 1
            if k_j < n_src and (src_text[k_j] == '"' or src_text[k_j] == "}"):
                try:
                    jval, jend = _JSON.raw_decode(src_text, 0)
                except (ValueError, RecursionError):
                    jval, jend = None, -1
                if jend == n_src:
                    self.object(jval)
                    return
        tokens, starts, ends = _tokens_with_spans(src_text)
        if not tokens:
            if clocks_only:
                self.saw_clock_claim = True
                self.invalid = True
            return
        if all(kind == "separator" for kind, _ in tokens):
            self.partial = True
        supported = _CLOCK_LABELS if clocks_only else _LABELS
        tail_memo = None
        tail_cache = None
        in_unsupported = False
        i = 0
        n_tokens = len(tokens)
        while i < n_tokens:
            kind, raw = tokens[i]
            i += 1
            if kind == "separator":
                continue
            if kind == "other" and not clocks_only and not in_unsupported and (i == n_tokens or tokens[i][0] != "assign"):
                self.partial = True
                continue
            label = None
            explicit_key = False
            if kind == "key":
                label = raw.lower()
                explicit_key = True
            elif kind == "opaque_key" or kind == "assign":
                label = ""
                explicit_key = True
            elif i < n_tokens and tokens[i][0] == "assign":
                i += 1
                label = ""
                explicit_key = True
            elif kind == "word" and _is_bad_zone_pair(tokens, i - 1):
                i += 1
                self.partial = True
                if clocks_only:
                    in_unsupported = True
                continue
            elif kind == "word":
                lowered = raw.lower()
                if clocks_only or lowered not in self.vocabulary_lower:
                    label = lowered
            elif kind == "quoted":
                # A quoted identifier can name a field here. Once a field
                # is waiting for a value, the same quoted spelling is literal.
                name = raw[1:-1].strip()
                if name and ("a" <= name[0] <= "z" or "A" <= name[0] <= "Z" or name[0] == "_"):
                    lowered = name.lower()
                    if ((clocks_only or lowered not in self.vocabulary_lower)
                            and _COMPOUND_NAME_RE.fullmatch(name)):
                        label = lowered
            if label is not None:
                if label not in supported:
                    in_unsupported = True
                if (i == n_tokens or tokens[i][0] in ("separator", "key", "opaque_key", "assign")
                        or (i + 1 < n_tokens and tokens[i + 1][0] == "assign")
                        or (not explicit_key and tokens[i][0] == "word" and tokens[i][1].lower() in _LABELS)):
                    self.partial = True
                    continue
                kind, raw = tokens[i]
                i += 1
            elif in_unsupported:
                label = ""
            if kind == "object" or kind == "array":
                if kind == "object" and label is None and not clocks_only:
                    sub_ch, sub_inst, sub_inv, sub_part, sub_saw = self._run_sub_obj(raw)
                    if sub_saw:
                        saw_zone = False
                        first_bare_zone_i = None
                        j = i
                        while j < n_tokens:
                            tok_kind, tok_raw = tokens[j]
                            nxt = tokens[j + 1] if j + 1 < n_tokens else None
                            if nxt is not None and nxt[0] == "assign":
                                break
                            if tok_kind == "annotation":
                                saw_zone = True
                            elif tok_kind == "word" and tok_raw.upper() in ("UTC", "Z"):
                                if nxt is not None and _is_bad_zone_continuation(nxt):
                                    break
                                saw_zone = True
                                if first_bare_zone_i is None:
                                    first_bare_zone_i = j
                            else:
                                break
                            j += 1
                        if j < n_tokens:
                            if tail_memo is None:
                                tail_memo = {}
                                tail_cache = {
                                    "angle_fail_barriers": [],
                                    "angle_span_ok": {},
                                    "fw_fail_barriers": [],
                                    "fw_span_ok": {},
                                }
                            bad_tail = _zone_like_tail_end(
                                tokens,
                                j,
                                self.vocabulary_lower,
                                src_text=src_text,
                                starts=starts,
                                ends=ends,
                                _memo=tail_memo,
                                _cache=tail_cache,
                            )
                        else:
                            bad_tail = None
                        if saw_zone or bad_tail is not None:
                            self.saw_clock_claim = True
                            self.partial = True
                            if first_bare_zone_i is not None:
                                i = first_bare_zone_i
                            elif bad_tail is not None:
                                i = bad_tail
                            else:
                                i = j
                            continue
                    if sub_ch:
                        self.channels.update(sub_ch)
                    if sub_inst:
                        self.instants.update(sub_inst)
                    self.invalid |= sub_inv
                    self.partial |= sub_part
                    self.saw_clock_claim |= sub_saw
                elif (not clocks_only and label in _CHANNEL_LABELS) or label in _CLOCK_LABELS:
                    if label in _CLOCK_LABELS:
                        self.saw_clock_claim = True
                    self.invalid = True
                    in_unsupported = False
                else:
                    self.partial = True
                    if clocks_only:
                        in_unsupported = True
                continue
            if kind == "unknown" or kind == "unclosed":
                self.partial = True
                if clocks_only:
                    in_unsupported = True
                continue
            if not clocks_only and label in _CHANNEL_LABELS:
                self.channel(_unquote(raw))
                in_unsupported = False
                continue
            # A zone annotation belongs to its clock, including a quoted
            # clock or an opaque value bound by an unsupported label.
            orig_raw = raw
            sub_q = None
            quoted_has_clock = False
            stripped_q = None
            unq_orig = None
            if kind == "quoted":
                unq_orig = orig_raw[1:-1].strip()
                stripped_q = unq_orig
                if stripped_q and (stripped_q[0] == '"' or stripped_q[0] == "'"):
                    while _is_full_quoted(stripped_q):
                        stripped_q = stripped_q[1:-1].strip()
                if label is None and not clocks_only:
                    if stripped_q and stripped_q[0] in "rRaA" and _CLOCK_LABEL.match(stripped_q):
                        quoted_has_clock = True
                    elif "{" in stripped_q or _CLOCK_WORD.search(stripped_q):
                        sub_q = self._run_sub_text(unq_orig, False)
                        quoted_has_clock = sub_q[4]
            is_empty_quote = kind == "quoted" and (
                not stripped_q
                or (clocks_only and _CLOCKS_ONLY_EMPTY_RE.fullmatch(unq_orig) is not None)
            )
            is_clock_value = (
                kind not in ("unknown", "unclosed")
                and not is_empty_quote
                and (
                    label in _CLOCK_LABELS
                    or (label is None and (clocks_only or (kind == "quoted" and quoted_has_clock)))
                )
            )
            attach_zone = is_clock_value or (label is not None and label not in _CLOCK_LABELS)
            first_bare_zone_i = None
            raw_parts = None
            while attach_zone and i < n_tokens:
                tok_kind, tok_raw = tokens[i]
                nxt = tokens[i + 1] if i + 1 < n_tokens else None
                if nxt is not None and nxt[0] == "assign":
                    break
                if tok_kind == "annotation":
                    pass
                elif tok_kind == "word" and tok_raw.upper() in ("UTC", "Z"):
                    if nxt is not None and _is_bad_zone_continuation(nxt):
                        break
                    if first_bare_zone_i is None:
                        first_bare_zone_i = i
                else:
                    break
                if raw_parts is None:
                    raw_parts = [raw]
                raw_parts.append(tok_raw)
                i += 1
            if raw_parts is not None:
                raw = " ".join(raw_parts)
            if is_clock_value and i < n_tokens:
                if tail_memo is None:
                    tail_memo = {}
                    tail_cache = {
                        "angle_fail_barriers": [],
                        "angle_span_ok": {},
                        "fw_fail_barriers": [],
                        "fw_span_ok": {},
                    }
                bad_tail = _zone_like_tail_end(
                    tokens,
                    i,
                    self.vocabulary_lower,
                    clocks_only=clocks_only,
                    src_text=src_text,
                    starts=starts,
                    ends=ends,
                    _memo=tail_memo,
                    _cache=tail_cache,
                )
            else:
                bad_tail = None
            if bad_tail is not None:
                self.saw_clock_claim = True
                next_i = first_bare_zone_i if first_bare_zone_i is not None else bad_tail
                if clocks_only and next_i > i:
                    for t_idx in range(i, next_i):
                        tk_b, tr_b = tokens[t_idx]
                        if tk_b == "separator":
                            continue
                        if tk_b == "quoted" and _CLOCKS_ONLY_EMPTY_RE.fullmatch(_unquote(tr_b)):
                            self.invalid = True
                            continue
                        break
                i = next_i
                self.partial = True
                if clocks_only:
                    in_unsupported = True
                continue
            if kind in ("other", "unknown", "unclosed"):
                if first_bare_zone_i is not None:
                    i = first_bare_zone_i
                self.partial = True
                if clocks_only:
                    in_unsupported = True
            elif label in _CLOCK_LABELS:
                if self.clock(raw):
                    in_unsupported = False
                else:
                    if clocks_only:
                        in_unsupported = True
                    if first_bare_zone_i is not None:
                        i = first_bare_zone_i
            elif label is not None:
                self.partial = True
            elif kind == "quoted":
                if raw == orig_raw:
                    inner = unq_orig
                    if not inner:
                        if clocks_only:
                            self.saw_clock_claim = True
                            self.invalid = True
                        else:
                            self.partial = True
                    elif clocks_only:
                        _, sub_inst, sub_inv, sub_part, sub_saw = self._run_sub_text(inner, True)
                        if sub_inst:
                            self.instants.update(sub_inst)
                        self.invalid |= sub_inv
                        self.partial |= sub_part
                        self.saw_clock_claim |= sub_saw
                        if sub_part and not sub_inst and not sub_inv:
                            in_unsupported = True
                    elif sub_q is not None:
                        if sub_q[0]:
                            self.channels.update(sub_q[0])
                        if sub_q[1]:
                            self.instants.update(sub_q[1])
                        self.invalid |= sub_q[2]
                        self.partial |= sub_q[3]
                        self.saw_clock_claim |= sub_q[4]
                    else:
                        sub_ch, sub_inst, sub_inv, sub_part, sub_saw = self._run_sub_text(inner, False)
                        if sub_ch:
                            self.channels.update(sub_ch)
                        if sub_inst:
                            self.instants.update(sub_inst)
                        self.invalid |= sub_inv
                        self.partial |= sub_part
                        self.saw_clock_claim |= sub_saw
                elif clocks_only or _CLOCK_LABEL.match(stripped_q):
                    if not self.clock(raw):
                        if clocks_only:
                            in_unsupported = True
                        if first_bare_zone_i is not None:
                            i = first_bare_zone_i
                else:
                    if first_bare_zone_i is not None:
                        i = first_bare_zone_i
                    self.partial = True
            elif clocks_only:
                if not self.clock(raw):
                    in_unsupported = True
                    if first_bare_zone_i is not None:
                        i = first_bare_zone_i
            else:
                self.partial = True

    def object(self, pairs):
        for key, value in pairs:
            name = key.strip().lower()
            if name in _CHANNEL_LABELS:
                self.channel(value)
            elif name in _CLOCK_LABELS:
                self.saw_clock_claim = True
                if isinstance(value, str):
                    _, sub_inst, sub_inv, sub_part, _ = self._run_sub_text(value, True)
                    if not sub_inst and not sub_inv and not sub_part:
                        sub_inv = True
                    if sub_inst:
                        self.instants.update(sub_inst)
                    self.invalid |= sub_inv
                    self.partial |= sub_part
                else:
                    self.invalid = True
            else:
                self.partial = True

    def result(self, coverage):
        return {"coverage": coverage, "channels": sorted(self.channels),
                "instants": sorted(self.instants), "invalid": self.invalid}


def recognize(value, channels):
    """Read only the acquired field and channel vocabulary. Ellipsis denotes no retained field."""
    receipt = _Receipt(channels)
    if value is not None and (not isinstance(value, str) or len(value) > 256):
        return receipt.result("unavailable")
    if value is not None:
        receipt.text(value)
    return receipt.result("partial" if receipt.partial else "complete")
