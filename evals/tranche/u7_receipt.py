"""Recognize the assertions in an already retained fictional U7 source field."""
import json
import re
from datetime import date, datetime, time as dt_time, timedelta, timezone


_CHANNEL_LABELS = {"channel", "source_channel", "source"}
_CLOCK_LABELS = {"received", "at"}
_LABELS = _CHANNEL_LABELS | _CLOCK_LABELS
_SIGN_UNAMBIG = r"[+\uff0b\ufe62−\uff0d\ufe63-]"
_SIGN = r"[+\uff0b\ufe62−\uff0d\ufe63\u2010-\u2015-]"
_ZSPACE_NON_ASCII_CHARS = (
    "\x1c\x1d\x1e\x1f\x85\u00a0\u00ad\u061c\u1680\u180e"
    "\u2000\u2001\u2002\u2003\u2004\u2005\u2006\u2007\u2008\u2009\u200a\u200b\u200c\u200d\u200e\u200f"
    "\u2028\u2029\u202a\u202b\u202c\u202d\u202e\u202f"
    "\u205f\u2060\u2066\u2067\u2068\u2069\u3000\ufeff"
)
_ZSPACE_NON_ASCII = r"[\x1c-\x1f\x85\u00a0\u00ad\u061c\u1680\u180e\u2000-\u200f\u2028-\u202f\u205f\u2060\u2066-\u2069\u3000\ufeff]"
_ZSPACE = r"[\s\x1c-\x1f\x85\u00a0\u00ad\u061c\u1680\u180e\u2000-\u200f\u2028-\u202f\u205f\u2060\u2066-\u2069\u3000\ufeff]"
_OFFSET = r"[+−-]\d{2}(?::?\d{2})?(?![:\d])"
_BASE_ZONE = rf"(?:UTC\s*{_OFFSET}|UTC(?!\s*[+−-]|[\d(])|Z(?!\s*[+−-]|[\d(])|{_OFFSET})"
_BAD_PAREN = rf"\s*\((?!\s*{_BASE_ZONE}\s*\))"
_ZONE = rf"(?:UTC\s*{_OFFSET}(?!{_BAD_PAREN})|(?:UTC|Z)(?!\s*[+−-]|[\d(]|{_BAD_PAREN})|{_OFFSET}(?!{_BAD_PAREN}))"
_PAREN_ANNOTATION = re.compile(rf"\(\s*{_BASE_ZONE}\s*\)(?=$|[\s,/])", re.I | re.ASCII)
_ANNOTATION_TOKEN = rf"(?:\(\s*{_BASE_ZONE}\s*\)|UTC\s*{_OFFSET}|{_OFFSET})"
_DATE = r"(?:\d{4}-\d{2}-\d{2}|\d{8})"
_CLOCK = r"(?:\d{2}(?::\d{2}){1,2}|\d{2}(?:\d{2}){0,2})"
_INSTANT = re.compile(
    rf"(?P<date>{_DATE})[T ](?P<clock>{_CLOCK})(?:[.,](?P<fraction>\d+))?"
    rf"(?:\s*(?P<zone>{_ZONE})|(?!\s*(?:UTC\b|Z\b|{_SIGN_UNAMBIG}|[\u2010-\u2015]\d|\((?!\s*{_BASE_ZONE}\s*\)))))",
    re.I | re.ASCII,
)
_ANNOTATION = re.compile(rf"(?:\s+\(\s*({_BASE_ZONE})\s*\)|\s+({_BASE_ZONE}))$", re.I | re.ASCII)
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
_TZ_SIGNED_OFFSET = (
    rf"(?:(?:{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T))(?:\d+(?:[A-Z]{{1,5}}\d*)?)?|(?:UTC|GMT|Z)\d+(?:[A-Z]{{1,5}}\d*)?)"
    rf"{_ZSPACE_NON_ASCII}*{_SIGN}+{_ZSPACE_NON_ASCII}*\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))"
)
_POSIX_TZ_COLON = (
    rf"(?:UTC|GMT|Z|{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T))"
    rf"\d+(?:[A-Z]{{1,5}}\d*)?:\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))"
)
_POSIX_ANGLE_TZ_BODY = (
    rf"(?:<{_ZSPACE_NON_ASCII}*{_SIGN}[0-9]{{1,4}}(?::[0-9]{{2}})?>[^\s,/=:'\"({{\[]*(?::\d+[^\s,/=:'\"({{\[]*)*"
    rf"|<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>{_SIGN}?\d+(?:[^\s,/=:'\"({{\[]|:(?=\d))*)"
)
_POSIX_ANGLE_TZ = rf"{_POSIX_ANGLE_TZ_BODY}(?=$|[\s,/=({{[\'\"]|:(?!\d))"
_BAD_ZONE = (
    rf"(?:(?!Z\s+{_OFFSET}(?=$|[\s,/]))"
    rf"(?:UTC|GMT|Z){_ZSPACE}*(?:{_SIGN}+{_ZSPACE}+\d(?:[^\s,/=:'\"({{\[]|:(?=\d))*|{_SIGN}(?:[^\s,/=:'\"({{\[]|:(?=\d))*)"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))|{_TZ_SIGNED_OFFSET}|{_POSIX_TZ_COLON}|{_POSIX_ANGLE_TZ})"
)
_ZONE_OTHER_PREFIX = (
    rf"(?:{_ZSPACE}*[.)\]}}]*(?:{_SIGN_UNAMBIG}|[\u2010-\u2015](?=\d)|(?:UTC|GMT|Z)\.+|{_POSIX_ANGLE_TZ_BODY})"
    rf"|(?:{_ZSPACE}+[.)\]}}]*|[.)\]}}]+)(?:UTC|GMT|Z|{_ZONE_ABBREV_ALT}|(?-i:[A-Z]{{2,4}}T)))"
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
_JSON = json.JSONDecoder(object_pairs_hook=list)  # preserves duplicate keys


_ASCII_SPACE = " \t\n\r\f\v"
_ZSPACE_CHARS = _ASCII_SPACE + _ZSPACE_NON_ASCII_CHARS


def _is_delim(ch):
    return ch in _ASCII_SPACE or ch in ",/:="


def _is_key_sep(ch):
    return ch in _ASCII_SPACE or ch in ",/"


def _skip_quoted_checked(text, pos):
    """Return `(end_pos, is_closed)` for a single- or double-quoted span, respecting backslash escapes."""
    quote = text[pos]
    pos += 1
    n = len(text)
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


def _consume_paren_group(text, pos):
    """Consume a non-annotation parenthesized group atomically across spaces, commas, nesting, and quotes."""
    n = len(text)
    depth = 0
    while pos < n:
        ch = text[pos]
        if ch in ("'", '"'):
            pos = _skip_quoted(text, pos)
            continue
        if ch == "(":
            depth += 1
        elif ch == ")":
            depth -= 1
            if depth == 0:
                return _consume_glued_run(text, pos + 1)
        pos += 1
    return n


_NO_GLUE_PREV = ("assign", "separator", "key", "opaque_key")


def _tokens(text):
    tokens = []
    starts = []
    pos = 0
    while pos < len(text):
        if text[pos] in "{[":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            # An object or array is one value. Claims inside an unsupported
            # value or glued structure cannot spill into the surrounding receipt.
            try:
                value, end = _JSON.raw_decode(text, pos)
            except ValueError:
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                tokens.append(("unknown", text[start:]))
                starts.append(start)
                break
            glued_right = end < len(text) and not _is_delim(text[end])
            if glued_left or glued_right:
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                end = _consume_glued_run(text, end)
                tokens.append(("unknown", text[start:end]))
                starts.append(start)
            else:
                kind = "object" if text[pos] == "{" else "array"
                tokens.append((kind, value))
                starts.append(pos)
            pos = end
        elif text[pos] == "(":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            ann = None if glued_left else _PAREN_ANNOTATION.match(text, pos)
            if ann:
                tokens.append(("annotation", ann[0]))
                starts.append(pos)
                pos = ann.end()
            else:
                start = pos
                if glued_left and tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                    tokens.pop()
                    start = starts.pop()
                end = _consume_paren_group(text, pos)
                tokens.append(("unknown", text[start:end]))
                starts.append(start)
                pos = end
        else:
            match = _TOKEN.match(text, pos)
            kind, raw = match.lastgroup, match[0]
            if kind == "key":
                glued_left = pos > 0 and not _is_key_sep(text[pos - 1])
                valid_op = match["key_op"].strip() in (":", "=")
                if glued_left:
                    start = pos
                    if tokens and tokens[-1][0] not in _NO_GLUE_PREV:
                        tokens.pop()
                        start = starts.pop()
                    tokens.append(("opaque_key", text[start:match.end()]))
                    starts.append(start)
                elif not valid_op:
                    tokens.append(("opaque_key", raw))
                    starts.append(pos)
                else:
                    tokens.append(("key", _unquote(match["key_name"])))
                    starts.append(pos)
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
                    end = _consume_glued_run(text, end)
                    tokens.append(("unknown", text[start:end]))
                    starts.append(start)
                    pos = end
                else:
                    tokens.append((kind, raw))
                    starts.append(pos)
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
                    tokens.append(("unknown", text[start:match.end()]))
                    starts.append(start)
                else:
                    tokens.append(("unclosed", raw))
                    starts.append(pos)
                pos = match.end()
            elif kind != "space":
                tokens.append((kind, raw))
                starts.append(pos)
                pos = match.end()
            else:
                pos = match.end()
    return tokens


def _is_full_quoted(text):
    return len(text) >= 2 and text[0] in ("'", '"') and _skip_quoted_checked(text, 0) == (len(text), True)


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


def _clock(text):
    """Return normalized assertions and intrinsic invalidity, or None for unknown syntax."""
    annotations = set()
    annotation_count = 0
    saw_bare_utc_z = False
    labeled = False
    while True:
        while re.fullmatch(_QUOTED, text.strip()):
            text = _unquote(text)
        text = text.strip()
        if not text:
            return None if annotations else (set(), True)
        label = _CLOCK_LABEL.match(text)
        if label and not labeled:
            labeled = True
            text = text[label.end():].strip()
            continue
        match = _INSTANT.fullmatch(text)
        if match:
            break
        extra = _ANNOTATION.search(text)
        if not extra:
            return None
        prefix = text[:extra.start()]
        if extra[2] and not _UTC_OFFSET.fullmatch(extra[2]) and _BARE_UTC_Z_END.search(prefix):
            return None
        if extra[2] and extra[2].upper() in ("UTC", "Z"):
            saw_bare_utc_z = True
        annotations.add(_offset(extra[1] or extra[2]))
        annotation_count += 1
        text = prefix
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
    "indian", "mexico", "pacific", "us",
})
_ZONE_META_KEYS = frozenset({"tz", "timezone"})
_UPPER_TZ_ABBREV = re.compile(r"^[A-Z]{2,4}T$")
_POSIX_TZ = re.compile(
    rf"^(?:(?i:UTC|GMT|Z|{_ZONE_ABBREV_ALT})|[A-Z]{{2,4}}T)"
    rf"(?:{_SIGN}?\d+(?::\d+){{0,2}})"
    rf"(?:(?i:[A-Z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?$"
)
_POSIX_RULE = rf"(?:M\d{{1,2}}\.\d\.\d|J?\d{{1,3}})(?:/{_SIGN}?\d+(?::\d+){{0,2}})?"
_POSIX_TZ_RULED = re.compile(
    rf"^(?:(?:(?i:UTC|GMT|Z|{_ZONE_ABBREV_ALT})|[A-Z]{{2,4}}T){_SIGN}?\d+(?::\d+){{0,2}}"
    rf"(?:(?i:[A-Z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?"
    rf"|<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>{_SIGN}?\d+(?::\d+){{0,2}}"
    rf"(?:(?:<[A-Za-z0-9+\uff0b\ufe62−\uff0d\ufe63-]{{2,8}}>|[A-Za-z]{{1,5}})(?:{_SIGN}?\d+(?::\d+){{0,2}})?)?)"
    rf"(?:,{_POSIX_RULE}){{1,2}}$"
)
_ZONE_LIKE_OTHER = re.compile(
    rf"^{_ZSPACE}*[.)\]}}]*(?:{_SIGN_UNAMBIG}|[\u2010-\u2015]\d|{_POSIX_ANGLE_TZ_BODY}"
    rf"|(?:UTC|GMT|Z|{_ZONE_ABBREV_ALT})(?![A-Za-z_])"
    rf"|(?-i:[A-Z]{{2,4}}T)(?={_ZSPACE}*{_SIGN}|\d|$))",
    re.I | re.ASCII,
)
_TRAILING_ASSIGN_OPS = re.compile(r"(?:\s*[:=])+$")
_CLOCK_WORD = re.compile(r"\b(?:received|at)\b", re.I | re.ASCII)
_IANA_OFFSET_STEM = re.compile(rf"(?:{_SIGN}|\.)\d+$")
_IANA_OFFSET_DIGITS = re.compile(
    rf"^{_ZSPACE_NON_ASCII}*\d+(?:{_ZSPACE_NON_ASCII}*:{_ZSPACE_NON_ASCII}*\d+)*",
    re.I | re.ASCII,
)
_NAME_HEAD = re.compile(rf"^{_NAME}", re.I | re.ASCII)
_COMPOUND_PART = re.compile(
    rf"(?P<dot>[.-])(?P<seg>[a-z_0-9]+)|\[\s*(?P<sub>\d+|{_NAME}(?:[.-][a-z_0-9]+)*|{_QUOTED})\s*\]",
    re.I | re.ASCII,
)


def _is_tz_abbrev(raw):
    upper = raw.upper()
    if upper in _ZONE_ABBREVS:
        return True
    if _POSIX_TZ.match(raw):
        return True
    return bool(_UPPER_TZ_ABBREV.match(raw)) and raw.lower() not in (_LABELS | {"via"})


def _is_zone_base_stem(stem, vocabulary_lower=frozenset()):
    if stem.lower() in (_LABELS | vocabulary_lower):
        return False
    return stem.upper() in ("UTC", "GMT", "Z") or _is_tz_abbrev(stem)


def _zone_key_takes_digit_tail(raw):
    s = raw.strip(_ZSPACE_CHARS)
    return bool(s) and (s[-1].isdigit() or bool(_POSIX_TZ.match(s)))


def _is_compound_zone_name(raw, vocabulary_lower=frozenset(), *, _depth=0):
    """Return True iff compound `word`/`key` (e.g. `UTC[\"-05:00\"]`, `UTC.UTC`, `UTC.UTC-05`) has a zone stem and zone-like segments."""
    if _depth > 64:
        return False
    head = _NAME_HEAD.match(raw)
    if not head or head.end() == len(raw):
        return False
    if not _is_zone_base_stem(head.group(0), vocabulary_lower):
        return False
    pos = head.end()
    n = len(raw)
    saw_part = False
    while pos < n:
        m = _COMPOUND_PART.match(raw, pos)
        if not m:
            return False
        saw_part = True
        if m.group("dot") is not None:
            seg = m.group("seg")
            if not (seg.isdigit() or _is_zone_base_stem(seg, vocabulary_lower)):
                return False
        else:
            sub = m.group("sub")
            sub_unq = _strip_quotes(sub).strip(_ZSPACE_CHARS) if _is_full_quoted(sub) else sub
            if sub_unq.isdigit() or _is_empty_wrapper(sub_unq):
                pos = m.end()
                continue
            if not (_is_zone_text(sub, vocabulary_lower, _depth=_depth + 1) or _is_unsigned_clock_text(sub)):
                return False
        pos = m.end()
    return saw_part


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


def _compute_wrapper_spans(text):
    """Map matched `(`, `[`, `{` pairs and empty closed quote spans in a single O(n) pass."""
    stacks = {"(": [], "[": [], "{": []}
    pairs = {}
    empty_q_end = {}
    empty_q_start = {}
    pos = 0
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch in ("'", '"'):
            end, closed = _skip_quoted_checked(text, pos)
            if closed and _is_empty_wrapper(text[pos + 1:end - 1]):
                empty_q_end[pos] = end
                empty_q_start[end - 1] = pos
            pos = end
            continue
        if ch in stacks:
            stacks[ch].append(pos)
        elif ch in _OPEN_FOR_CLOSE:
            st = stacks[_OPEN_FOR_CLOSE[ch]]
            if st:
                pairs[st.pop()] = pos
        pos += 1
    return pairs, empty_q_end, empty_q_start


def _compute_matching_closes(text):
    """Map each opener index `(`, `[`, `{` to its matching closer index in a single O(n) pass."""
    return _compute_wrapper_spans(text)[0]


def _is_full_json_object(text, lo, hi):
    """Return True iff `text[lo:hi + 1]` is a complete valid JSON object."""
    if text[lo] != "{" or text[hi] != "}":
        return False
    k = lo + 1
    while k < hi and text[k] in _ASCII_SPACE:
        k += 1
    if k > hi or text[k] not in ('"', "}"):
        return False
    try:
        _, end = _JSON.raw_decode(text, lo)
    except ValueError:
        return False
    return end == hi + 1


_WRAPPER_NOISE_CHARS = _ZSPACE_CHARS + ".;!?)]},/:="
_WRAPPER_TRAILING_NOISE = _ZSPACE_CHARS + ".;!?,/:="


def _peel_outer_wrappers(text):
    """Strip all consecutive full-span balanced `(...)`, `[...]`, and non-JSON `{...}` wrappers in O(n)."""
    text = text.strip(_ZSPACE_CHARS)
    if (
        len(text) < 2
        or text[-1] not in _WRAPPER_NOISE_CHARS
        or ("(" not in text and "[" not in text and "{" not in text)
    ):
        return text
    pairs, empty_q_end, empty_q_start = _compute_wrapper_spans(text)
    if not pairs:
        return text
    open_for_close = {c: o for o, c in pairs.items()}
    lo, hi = 0, len(text) - 1
    peeled_any = False
    while lo < hi:
        while lo <= hi:
            if text[lo] in _WRAPPER_NOISE_CHARS:
                lo += 1
                continue
            qend = empty_q_end.get(lo)
            if qend is not None and qend <= hi:
                lo = qend
                continue
            close = pairs.get(lo)
            if close is not None and close < hi and _is_empty_wrapper(text[lo + 1:close]):
                lo = close + 1
                continue
            break
        while lo <= hi:
            if text[hi] in _WRAPPER_TRAILING_NOISE or (text[hi] in ")]}" and hi not in open_for_close):
                hi -= 1
                continue
            qstart = empty_q_start.get(hi)
            if qstart is not None and qstart > lo:
                hi = qstart - 1
                continue
            op = open_for_close.get(hi)
            if op is not None and op > lo and _is_empty_wrapper(text[op + 1:hi]):
                hi = op - 1
                continue
            break
        if lo >= hi or pairs.get(lo) != hi:
            break
        if text[lo] == "{" and _is_full_json_object(text, lo, hi):
            break
        peeled_any = True
        lo += 1
        hi -= 1
    return text[lo:hi + 1] if peeled_any else text


def _peel_quotes_and_wrappers(text):
    """Iteratively peel outer quotes and full-span balanced `(...)`/`[...]`/non-JSON `{...}` wrappers in O(n)."""
    inner = text.strip(_ZSPACE_CHARS)
    while inner:
        unquoted = _strip_quotes(inner).strip(_ZSPACE_CHARS)
        if unquoted != inner:
            inner = unquoted
            continue
        peeled = _peel_outer_wrappers(inner).strip(_ZSPACE_CHARS)
        if peeled != inner:
            inner = peeled
            continue
        break
    return inner


def _is_empty_wrapper(text):
    return not text.strip(_ZSPACE_CHARS + "'\"()[]{}.;!?")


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
                if isinstance(v, list):
                    stack.append(v)
                elif isinstance(v, str):
                    if not _is_empty_wrapper(v):
                        return False
                else:
                    return False
            elif isinstance(elt, list):
                stack.append(elt)
            elif isinstance(elt, str):
                if not _is_empty_wrapper(elt):
                    return False
            else:
                return False
    return True


def _is_empty_wrapper_token(tok):
    tk, tr = tok
    if tk in ("array", "object"):
        return _is_empty_json_container(tr)
    if tk in ("unknown", "other"):
        return _is_empty_wrapper(tr)
    if tk == "quoted":
        if _is_empty_wrapper(tr):
            return True
        inner = _strip_quotes(tr).strip(_ZSPACE_CHARS)
        if inner.startswith(("{", "[")):
            try:
                val, end = _JSON.raw_decode(inner, 0)
            except ValueError:
                return False
            return end == len(inner) and _is_empty_json_container(val)
    return False


_UNSIGNED_OFFSET_CLOCK = re.compile(rf"^{_ZSPACE_NON_ASCII}*\d+:\d+(?::\d+)*{_ZSPACE_NON_ASCII}*$")


def _is_unsigned_clock_text(text):
    inner = _peel_quotes_and_wrappers(text)
    return bool(inner) and bool(_UNSIGNED_OFFSET_CLOCK.match(inner))


def _is_unsigned_clock_offset(tok, vocabulary_lower=frozenset(), *, _depth=0):
    tk, tr = tok
    if tk in ("other", "quoted", "unknown"):
        return _is_unsigned_clock_text(tr)
    if tk == "unclosed":
        return _is_unsigned_clock_text(tr[1:])
    if tk in ("array", "object"):
        return _is_zone_json_container(tr, vocabulary_lower, allow_unsigned_clock=True, _depth=_depth)
    return False


def _compute_angle_closes(text):
    stack = []
    pairs = {}
    for idx, ch in enumerate(text):
        if ch == "<":
            stack.append(idx)
        elif ch == ">" and stack:
            pairs[stack.pop()] = idx
    return pairs


def _is_angle_zone(raw, vocabulary_lower=frozenset(), *, _depth=0):
    if _depth > 64:
        return False
    s = raw.strip(_ZSPACE_CHARS)
    if not s.startswith("<") or ">" not in s:
        return False
    pairs = _compute_angle_closes(s)
    lo, hi = 0, len(s) - 1
    peeled = False
    while lo < hi:
        while lo <= hi and s[lo] in _ZSPACE_CHARS:
            lo += 1
        while lo <= hi and s[hi] in _ZSPACE_CHARS:
            hi -= 1
        if lo < hi and s[lo] == "<" and pairs.get(lo) == hi:
            peeled = True
            lo += 1
            hi -= 1
            continue
        break
    if peeled:
        inside = s[lo:hi + 1].strip(_ZSPACE_CHARS)
        return bool(inside) and _is_zone_text(inside, vocabulary_lower, _depth=_depth + 1)
    gt = pairs.get(0)
    if gt is None or gt <= 1:
        return False
    inside = s[1:gt].strip(_ZSPACE_CHARS)
    if not inside or not _is_zone_text(inside, vocabulary_lower, _depth=_depth + 1):
        return False
    rest = s[gt + 1:].strip(_ZSPACE_CHARS + ".;!?)]}>")
    if not rest:
        return True
    if re.fullmatch(rf"{_SIGN}?\d+(?::\d+)*", rest):
        return True
    return _is_zone_text(rest, vocabulary_lower, _depth=_depth + 1)


def _angle_zone_span_end(tokens, idx, vocabulary_lower=frozenset(), *, _depth=0):
    """Return end index past a multi-token `<...>` zone span like `<UTC -05:00>`, or None."""
    if _depth > 64 or idx >= len(tokens):
        return None
    tk, tr = tokens[idx]
    if tk != "other":
        return None
    first = tr.lstrip(_ZSPACE_CHARS)
    if not first.startswith("<"):
        return None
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
    parts = [first]
    end = idx + 1
    while end < len(tokens) and depth > 0:
        ek, er = tokens[end]
        if ek in ("object", "array", "key", "opaque_key", "assign"):
            return None
        if ek == "separator" and er != "/":
            return None
        parts.append(er)
        for ch in er:
            if ch == "<":
                depth += 1
            elif ch == ">":
                depth -= 1
                if depth == 0:
                    break
        end += 1
    if depth != 0:
        return None
    joined = ""
    for p in parts:
        if not joined or p == "/" or joined.endswith("/"):
            joined += p
        else:
            joined += " " + p
    if not _is_angle_zone(joined, vocabulary_lower, _depth=_depth + 1):
        return None
    return end


def _is_zone_other(raw, vocabulary_lower=frozenset(), *, _depth=0):
    return bool(_ZONE_LIKE_OTHER.match(raw)) or _is_angle_zone(raw, vocabulary_lower, _depth=_depth)


def _skip_unclosed_prefix(text, pos, pairs):
    """Collapse unclosed openers/quotes, escaped quotes/backslashes, empty wrappers, and noise in O(n)."""
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch in _WRAPPER_NOISE_CHARS:
            pos += 1
            continue
        if ch == "\\" and pos + 1 < n and text[pos + 1] in ('"', "'", "\\"):
            pos += 2
            continue
        if ch in ("(", "[", "{"):
            inner_close = pairs.get(pos)
            if inner_close is None:
                pos += 1
                continue
            if _is_empty_wrapper(text[pos + 1:inner_close]):
                pos = inner_close + 1
                continue
        if ch in ('"', "'"):
            qend, closed = _skip_quoted_checked(text, pos)
            if not closed:
                pos += 1
                continue
            if _is_empty_wrapper(text[pos + 1:qend - 1]):
                pos = qend
                continue
        break
    return pos


def _split_glued_segments(text):
    """Split a glued opaque token at quote, paren, bracket, and brace boundaries in O(n)."""
    pairs = _compute_matching_closes(text)
    segs = []
    pos = 0
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch in ("(", "[", "{"):
            close = pairs.get(pos)
            if close is not None:
                segs.append(("wrap", text[pos + 1:close].strip(_ZSPACE_CHARS)))
                pos = close + 1
            else:
                pos = _skip_unclosed_prefix(text, pos + 1, pairs)
                segs.append(("unclosed", text[pos:].strip(_ZSPACE_CHARS)))
                break
        elif ch in ('"', "'"):
            end, closed = _skip_quoted_checked(text, pos)
            if closed:
                segs.append(("quote", text[pos:end]))
                pos = end
            else:
                pos = _skip_unclosed_prefix(text, pos + 1, pairs)
                segs.append(("unclosed", text[pos:].strip(_ZSPACE_CHARS)))
                break
        else:
            end = pos + 1
            while end < n and text[end] not in ("(", "[", "{", '"', "'"):
                end += 1
            segs.append(("plain", text[pos:end].strip(_ZSPACE_CHARS)))
            pos = end
    return segs


def _is_zone_glued(r, vocabulary_lower, _depth):
    segs = _split_glued_segments(r)
    if not segs:
        return False
    if len(segs) == 1 and segs[0][0] == "plain":
        return bool(re.fullmatch(_BAD_ZONE, r, re.I | re.ASCII) or _is_zone_other(r, vocabulary_lower, _depth=_depth))
    saw_quote_zone = False
    saw_nonzone_plain_after_quote = False
    seen_false = set()
    for kind, content in segs:
        if kind == "quote":
            inner = _strip_quotes(content).strip(_ZSPACE_CHARS)
            if _is_empty_wrapper(inner) or inner in seen_false:
                continue
            if _is_zone_text(inner, vocabulary_lower, _depth=_depth + 1):
                saw_quote_zone = True
            else:
                seen_false.add(inner)
        elif kind in ("unclosed", "wrap"):
            if _is_empty_wrapper(content) or content in seen_false:
                continue
            if _is_zone_text(content, vocabulary_lower, _depth=_depth + 1):
                return True
            seen_false.add(content)
        else:
            if not content or all(ch in _WRAPPER_NOISE_CHARS for ch in content):
                continue
            if content not in seen_false:
                if _is_zone_text(content, vocabulary_lower, _depth=_depth + 1):
                    return True
                seen_false.add(content)
            if saw_quote_zone:
                saw_nonzone_plain_after_quote = True
    return saw_quote_zone and not saw_nonzone_plain_after_quote


def _is_zone_opaque_key(raw, vocabulary_lower=frozenset(), *, _depth=0):
    stripped = raw.strip(_ZSPACE_CHARS)
    lhs = _TRAILING_ASSIGN_OPS.sub("", stripped).strip(_ZSPACE_CHARS)
    if not lhs or lhs == stripped:
        return False
    return _is_zone_text(lhs, vocabulary_lower, _depth=_depth + 1)


def _is_zone_text(text, vocabulary_lower=frozenset(), *, _depth=0):
    """Return True iff `text` (after peeling outer quotes/wrappers) tokenizes into non-empty zone-like tokens only."""
    if _depth > 64:
        return False
    inner = _peel_quotes_and_wrappers(text)
    if not inner:
        return False
    if _CLOCK_LABEL.match(inner):
        return False
    if _POSIX_TZ_RULED.fullmatch(inner):
        return True
    sub = _tokens(inner)
    if not sub:
        return False
    saw_zone = False
    idx = 0
    while idx < len(sub):
        iana_end = _iana_zone_end(sub, idx, vocabulary_lower, _depth=_depth)
        if iana_end is not None:
            saw_zone = True
            idx = iana_end
            continue
        angle_end = _angle_zone_span_end(sub, idx, vocabulary_lower, _depth=_depth)
        if angle_end is not None:
            saw_zone = True
            idx = angle_end
            continue
        if _is_bad_zone_pair(sub, idx):
            saw_zone = True
            idx += 2
            continue
        k, r = sub[idx]
        if k in ("assign", "separator") or _is_empty_wrapper_token(sub[idx]):
            idx += 1
            continue
        if k == "annotation":
            saw_zone = True
            idx += 1
            continue
        if k == "array":
            if not _is_zone_array(r, vocabulary_lower, _depth=_depth):
                return False
            saw_zone = True
            idx += 1
            continue
        if k == "object":
            if not _is_zone_object(r, vocabulary_lower, _depth=_depth):
                return False
            saw_zone = True
            idx += 1
            continue
        if k == "unknown":
            if not _is_zone_glued(r, vocabulary_lower, _depth):
                return False
            saw_zone = True
            idx += 1
            continue
        if k == "other" and _is_zone_other(r, vocabulary_lower, _depth=_depth):
            saw_zone = True
            idx += 1
            continue
        if k in ("word", "quoted", "other"):
            meta_name = _unquote(r).strip(_ZSPACE_CHARS).lower()
            if meta_name in _ZONE_META_KEYS and meta_name not in vocabulary_lower:
                nxt_idx = idx + 2 if (idx + 1 < len(sub) and sub[idx + 1][0] == "assign") else idx + 1
                val_idx = _skip_zone_value_prefix(sub, nxt_idx)
                if val_idx < len(sub):
                    if _is_unsigned_clock_offset(sub[val_idx], vocabulary_lower, _depth=_depth):
                        saw_zone = True
                        idx = val_idx + 1
                        continue
                    if _is_zone_value_at(sub, val_idx, vocabulary_lower, allow_unsigned_clock=True, _depth=_depth):
                        idx = val_idx
                        continue
        if (
            k == "word"
            and r.lower() not in (_LABELS | vocabulary_lower)
            and (
                r.upper() in ("UTC", "GMT", "Z")
                or _is_tz_abbrev(r)
                or _is_compound_zone_name(r, vocabulary_lower, _depth=_depth + 1)
            )
        ):
            saw_zone = True
            idx += 1
            continue
        if k == "key" and r.strip(_ZSPACE_CHARS).lower() in _ZONE_META_KEYS and r.strip(_ZSPACE_CHARS).lower() not in vocabulary_lower:
            val_idx = _skip_zone_value_prefix(sub, idx + 1)
            if val_idx < len(sub):
                if _is_unsigned_clock_offset(sub[val_idx], vocabulary_lower, _depth=_depth):
                    saw_zone = True
                    idx = val_idx + 1
                    continue
                if _is_zone_value_at(sub, val_idx, vocabulary_lower, allow_unsigned_clock=True, _depth=_depth):
                    idx = val_idx
                    continue
            return False
        if (
            k == "key"
            and r.lower() not in (_LABELS | vocabulary_lower)
            and (
                r.upper() in ("UTC", "GMT", "Z")
                or _is_tz_abbrev(r)
                or _is_compound_zone_name(r, vocabulary_lower, _depth=_depth + 1)
                or _is_zone_text(r, vocabulary_lower, _depth=_depth + 1)
            )
        ):
            saw_zone = True
            val_idx = _skip_zone_value_prefix(sub, idx + 1)
            if val_idx < len(sub) and (
                _is_unsigned_clock_offset(sub[val_idx], vocabulary_lower, _depth=_depth)
                or (_zone_key_takes_digit_tail(r) and _is_iana_offset_tail(sub[val_idx], vocabulary_lower, _depth=_depth))
            ):
                idx = val_idx + 1
            else:
                idx += 1
            continue
        if k == "opaque_key" and _is_zone_opaque_key(r, vocabulary_lower, _depth=_depth + 1):
            saw_zone = True
            lhs = _TRAILING_ASSIGN_OPS.sub("", r.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
            val_idx = _skip_zone_value_prefix(sub, idx + 1)
            if val_idx < len(sub) and (
                _is_unsigned_clock_offset(sub[val_idx], vocabulary_lower, _depth=_depth)
                or (_zone_key_takes_digit_tail(lhs) and _is_iana_offset_tail(sub[val_idx], vocabulary_lower, _depth=_depth))
            ):
                idx = val_idx + 1
            else:
                idx += 1
            continue
        if k == "quoted" and _is_zone_text(r, vocabulary_lower, _depth=_depth + 1):
            saw_zone = True
            idx += 1
            continue
        if k == "unclosed" and _is_zone_text(r[1:], vocabulary_lower, _depth=_depth + 1):
            saw_zone = True
            idx += 1
            continue
        return False
    return saw_zone


def _is_quoted_zone_token(raw, vocabulary_lower=frozenset()):
    return _is_zone_text(raw, vocabulary_lower)


def _is_zone_json_container(
    root,
    vocabulary_lower=frozenset(),
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
):
    """Iteratively validate a decoded JSON object/array tree for pure zone claims in O(n) with zero JSON recursion."""
    if _depth > 64 or not isinstance(root, list) or not root:
        return False
    root_req = [False, None]
    all_reqs = [root_req]
    stack = [(root, allow_unsigned_clock, allow_digit_tail, root_req)]

    def mark_zone(req):
        while req is not None and not req[0]:
            req[0] = True
            req = req[1]

    while stack:
        cur, allow_u, allow_d, req = stack.pop()
        if isinstance(cur, str):
            s = cur.strip(_ZSPACE_CHARS)
            if _is_empty_wrapper(s):
                continue
            if (
                _is_zone_text(s, vocabulary_lower, _depth=_depth + 1)
                or (allow_u and _is_unsigned_clock_text(s))
                or (allow_d and _is_digit_tail_text(s, vocabulary_lower, _depth=_depth + 1))
            ):
                mark_zone(req)
                continue
            return False
        if isinstance(cur, list):
            if not cur:
                continue
            if isinstance(cur[0], tuple):
                for entry in cur:
                    if not isinstance(entry, tuple) or len(entry) != 2:
                        return False
                    k, v = entry
                    if not isinstance(k, str):
                        return False
                    k_clean = k.strip(_ZSPACE_CHARS)
                    k_lower = k_clean.lower()
                    if k_lower in (_LABELS | vocabulary_lower):
                        return False
                    if _is_empty_wrapper(k):
                        stack.append((v, allow_u, allow_d, req))
                    elif k_lower in _ZONE_META_KEYS:
                        child_req = [False, req]
                        all_reqs.append(child_req)
                        stack.append((v, True, False, child_req))
                    elif _is_zone_text(k, vocabulary_lower, _depth=_depth + 1):
                        mark_zone(req)
                        stack.append((v, True, _zone_key_takes_digit_tail(k_clean), req))
                    else:
                        return False
            else:
                for elt in cur:
                    stack.append((elt, allow_u, allow_d, req))
            continue
        return False
    return all(r[0] for r in all_reqs)


def _is_zone_object(pairs, vocabulary_lower=frozenset(), *, _depth=0):
    """Return True iff decoded JSON object `pairs` contains only zone-claim entries (never labels/non-zone claims)."""
    return _is_zone_json_container(pairs, vocabulary_lower, _depth=_depth)


def _is_zone_array(arr, vocabulary_lower=frozenset(), *, _depth=0):
    return _is_zone_json_container(arr, vocabulary_lower, _depth=_depth)


def _is_digit_tail_text(text, vocabulary_lower=frozenset(), *, _depth=0):
    inner = _peel_quotes_and_wrappers(text)
    m = _IANA_OFFSET_DIGITS.match(inner)
    if not m:
        return False
    rest = inner[m.end():].strip(_ZSPACE_CHARS + "\"'()[]{}.;!?<>")
    if not rest:
        return True
    return _is_zone_text(rest, vocabulary_lower, _depth=_depth + 1)


def _is_iana_offset_tail(tok, vocabulary_lower=frozenset(), *, _depth=0):
    tk, tr = tok
    if tk in ("other", "unknown", "quoted"):
        return _is_digit_tail_text(tr, vocabulary_lower, _depth=_depth)
    if tk == "unclosed":
        return _is_digit_tail_text(tr[1:], vocabulary_lower, _depth=_depth)
    if tk in ("array", "object"):
        return _is_zone_json_container(
            tr, vocabulary_lower, allow_unsigned_clock=True, allow_digit_tail=True, _depth=_depth
        )
    return False


def _iana_zone_end(tokens, idx, vocabulary_lower=frozenset(), *, _depth=0):
    """Return the index past an IANA timezone sequence like `America/New_York` or `America/New_York-05:00`, or None."""
    if idx + 2 >= len(tokens):
        return None
    first_kind, first_raw = tokens[idx]
    if first_kind not in ("word", "other"):
        return None
    area_raw = first_raw.strip(_ZSPACE_CHARS)
    angle_wrapped = first_kind == "other" and area_raw.startswith("<")
    area_name = area_raw[1:].strip(_ZSPACE_CHARS) if angle_wrapped else area_raw
    if area_name.lower() not in _IANA_AREAS:
        return None
    if tokens[idx + 1] != ("separator", "/"):
        return None
    if tokens[idx + 2][0] not in ("word", "other", "unknown", "annotation", "key", "opaque_key"):
        return None
    end = idx + 3
    if (
        tokens[idx + 2][0] not in ("key", "opaque_key")
        and not (angle_wrapped and ">" in str(tokens[idx + 2][1]))
        and end + 1 < len(tokens)
        and tokens[end] == ("separator", "/")
        and (
            (tokens[end + 1][0] == "word" and tokens[end + 1][1].lower() not in _LABELS)
            or tokens[end + 1][0] in ("other", "unknown", "annotation")
            or (tokens[end + 1][0] == "key" and bool(_IANA_OFFSET_STEM.search(tokens[end + 1][1])))
            or (
                tokens[end + 1][0] == "opaque_key"
                and bool(_IANA_OFFSET_STEM.search(_TRAILING_ASSIGN_OPS.sub("", tokens[end + 1][1].strip()).strip()))
            )
        )
    ):
        end += 2
    last_kind, last_raw = tokens[end - 1]
    if (
        last_kind == "key"
        and _IANA_OFFSET_STEM.search(last_raw)
        and end < len(tokens)
        and _is_iana_offset_tail(tokens[end], vocabulary_lower, _depth=_depth)
    ):
        end += 1
    elif (
        last_kind == "opaque_key"
        and _IANA_OFFSET_STEM.search(_TRAILING_ASSIGN_OPS.sub("", last_raw.strip()).strip())
        and end < len(tokens)
        and _is_iana_offset_tail(tokens[end], vocabulary_lower, _depth=_depth)
    ):
        end += 1
    elif (
        last_kind in ("other", "word", "unknown")
        and _IANA_OFFSET_STEM.search(last_raw)
        and end + 1 < len(tokens)
        and tokens[end][0] == "assign"
        and tokens[end][1].strip() == ":"
        and _is_iana_offset_tail(tokens[end + 1], vocabulary_lower, _depth=_depth)
    ):
        end += 2
    if angle_wrapped and not any(">" in str(tokens[t][1]) for t in range(idx + 2, end)):
        return None
    return end


def _is_bad_zone_continuation(tok):
    if tok[0] == "other":
        s = tok[1].lstrip(_ZSPACE_CHARS)
        return (
            s[:1] in "+\uff0b\ufe62−\uff0d\ufe63-"
            or (s[:1] in "\u2010\u2011\u2012\u2013\u2014\u2015" and len(s) > 1 and s[1].isdigit())
        )
    return tok[0] == "unknown" and tok[1].startswith("(")


def _is_bad_zone_pair(tokens, idx):
    return (
        idx + 1 < len(tokens)
        and tokens[idx][0] == "word"
        and tokens[idx][1].upper() in ("UTC", "GMT", "Z")
        and _is_bad_zone_continuation(tokens[idx + 1])
        and not _is_real_assignment(tokens, idx + 1)
    )


def _would_set_in_unsupported(tokens, idx, vocabulary_lower):
    """Return True iff executing `tokens[idx]` in the main loop (at top level) sets `in_unsupported = True`."""
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "key":
        return tok_raw.lower() not in _LABELS
    if tok_kind in ("opaque_key", "assign"):
        return True
    if idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign":
        return True
    if _is_bad_zone_pair(tokens, idx):
        return False
    if tok_kind in ("word", "quoted"):
        name = _unquote(tok_raw)
        lowered = name.lower()
        if lowered not in (_LABELS | vocabulary_lower) and re.fullmatch(_COMPOUND_NAME, name, re.I | re.ASCII):
            return True
    return False


def _is_zone_lhs(tokens, idx, vocabulary_lower):
    """Return True if `tokens[idx]` itself is a zone-like LHS token before `assign`."""
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "annotation":
        return True
    if tok_kind == "unknown":
        return _is_zone_text(tok_raw, vocabulary_lower)
    if tok_kind == "other":
        return _is_zone_other(tok_raw, vocabulary_lower)
    if tok_kind == "word":
        return (
            tok_raw.lower() not in (_LABELS | vocabulary_lower)
            and (
                tok_raw.upper() in ("UTC", "GMT", "Z")
                or _is_tz_abbrev(tok_raw)
                or _is_compound_zone_name(tok_raw, vocabulary_lower)
            )
        )
    if tok_kind == "quoted":
        return _is_quoted_zone_token(tok_raw, vocabulary_lower)
    if tok_kind == "unclosed":
        return _is_zone_text(tok_raw[1:], vocabulary_lower)
    if tok_kind == "array":
        return _is_zone_array(tok_raw, vocabulary_lower)
    if tok_kind == "object":
        return _is_zone_object(tok_raw, vocabulary_lower)
    return False


def _is_empty_key(raw):
    return isinstance(raw, str) and not raw.strip(_ZSPACE_CHARS + "'\"")


def _skip_zone_value_prefix(tokens, idx):
    """Advance past empty wrappers, empty keys/opaque keys, assigns, and `/` before a zone value."""
    while idx < len(tokens):
        tk, tr = tokens[idx]
        if tk == "key" and _is_empty_wrapper(tr):
            idx += 1
            continue
        if tk == "opaque_key":
            lhs = _TRAILING_ASSIGN_OPS.sub("", tr.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
            if lhs and _is_empty_wrapper(lhs):
                idx += 1
                continue
        if tk == "assign" or (tk == "separator" and tr == "/") or _is_empty_wrapper_token(tokens[idx]):
            idx += 1
            continue
        break
    return idx


def _is_empty_rhs(tokens, rhs_idx):
    """Return True when a zone key's direct RHS is an empty wrapper/container (e.g. `UTC: ""`, `UTC: []`, `UTC: {}`)."""
    return (
        rhs_idx < len(tokens)
        and _is_empty_wrapper_token(tokens[rhs_idx])
        and not (rhs_idx + 1 < len(tokens) and tokens[rhs_idx + 1][0] == "assign")
    )


def _is_zone_value_at(
    tokens,
    idx,
    vocabulary_lower,
    *,
    allow_unsigned_clock=False,
    allow_digit_tail=False,
    _depth=0,
):
    """Return True if `tokens[idx]` starts a zone-like value (used for zone-key / zone-assign RHS)."""
    idx = _skip_zone_value_prefix(tokens, idx)
    if idx >= len(tokens):
        return False
    if (
        _iana_zone_end(tokens, idx, vocabulary_lower, _depth=_depth) is not None
        or _angle_zone_span_end(tokens, idx, vocabulary_lower, _depth=_depth) is not None
        or _is_bad_zone_pair(tokens, idx)
    ):
        return True
    tok = tokens[idx]
    if allow_unsigned_clock and _is_unsigned_clock_offset(tok, vocabulary_lower, _depth=_depth):
        return True
    if allow_digit_tail and _is_iana_offset_tail(tok, vocabulary_lower, _depth=_depth):
        return True
    tok_kind, tok_raw = tok
    if tok_kind == "annotation":
        return True
    if tok_kind == "unknown":
        return _is_zone_text(tok_raw, vocabulary_lower, _depth=_depth)
    if tok_kind == "other":
        return _is_zone_other(tok_raw, vocabulary_lower, _depth=_depth)
    if tok_kind == "word":
        return (
            tok_raw.lower() not in (_LABELS | vocabulary_lower)
            and (
                tok_raw.upper() in ("UTC", "GMT", "Z")
                or _is_tz_abbrev(tok_raw)
                or _is_compound_zone_name(tok_raw, vocabulary_lower, _depth=_depth)
            )
        )
    if tok_kind == "quoted":
        return _is_quoted_zone_token(tok_raw, vocabulary_lower)
    if tok_kind == "unclosed":
        return _is_zone_text(tok_raw[1:], vocabulary_lower, _depth=_depth)
    if tok_kind in ("array", "object"):
        return _is_zone_json_container(
            tok_raw,
            vocabulary_lower,
            allow_unsigned_clock=allow_unsigned_clock,
            allow_digit_tail=allow_digit_tail,
            _depth=_depth,
        )
    if tok_kind == "key":
        return tok_raw.lower() not in (_LABELS | vocabulary_lower) and _is_zone_text(tok_raw, vocabulary_lower, _depth=_depth)
    if tok_kind == "opaque_key":
        return _is_zone_opaque_key(tok_raw, vocabulary_lower, _depth=_depth)
    return False


def _zone_like_tail_end(tokens, start, vocabulary_lower=frozenset(), *, clocks_only=False, _after_sep=False):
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
    if start >= len(tokens):
        return None
    # Phase 1: consume pure non-unsupported zone tokens only.
    j = start
    saw_bad = False
    while j < len(tokens):
        if _would_set_in_unsupported(tokens, j, vocabulary_lower):
            break
        if _is_bad_zone_pair(tokens, j):
            saw_bad = True
            j += 2
            continue
        ang_end = _angle_zone_span_end(tokens, j, vocabulary_lower)
        if ang_end is not None and not any(
            _would_set_in_unsupported(tokens, t, vocabulary_lower) for t in range(j, ang_end)
        ):
            saw_bad = True
            j = ang_end
            continue
        tok_kind, tok_raw = tokens[j]
        if (
            (tok_kind == "unknown" and (not _after_sep or _is_zone_text(tok_raw, vocabulary_lower)))
            or (tok_kind == "other" and _is_zone_other(tok_raw, vocabulary_lower))
            or (tok_kind == "quoted" and _is_quoted_zone_token(tok_raw, vocabulary_lower))
            or (tok_kind == "unclosed" and _is_zone_text(tok_raw[1:], vocabulary_lower))
            or (tok_kind == "array" and _is_zone_array(tok_raw, vocabulary_lower))
            or (tok_kind == "object" and _is_zone_object(tok_raw, vocabulary_lower))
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

    # Phase 2: leading empty quote(s) `""`, empty wrapper(s) `()`/`[]`/`{}`/`"()"`/`{"": ""}`, or slash `/`
    # (or comma `,` in `clocks_only`) followed by a zone tail (e.g. `"" -05:00`, `STAMP / () -05:00`, `STAMP / -05:00`).
    tok_kind, tok_raw = tokens[start]
    sep_chars = ("/", ",") if clocks_only else ("/",)
    is_phase2_head = (
        (tok_kind == "separator" and tok_raw in sep_chars)
        or (
            _is_empty_wrapper_token(tokens[start])
            and not (start + 1 < len(tokens) and tokens[start + 1][0] == "assign")
        )
    )
    if is_phase2_head:
        k = start
        crossed_sep = False
        while k < len(tokens) and (
            (tokens[k][0] == "separator" and tokens[k][1] in sep_chars)
            or (
                _is_empty_wrapper_token(tokens[k])
                and not (k + 1 < len(tokens) and tokens[k + 1][0] == "assign")
            )
        ):
            if tokens[k][0] == "separator":
                crossed_sep = True
            k += 1
        if k >= len(tokens):
            return None
        after_sep = _after_sep or crossed_sep
        sub_end = _zone_like_tail_end(
            tokens, k, vocabulary_lower, clocks_only=clocks_only, _after_sep=after_sep
        )
        if sub_end is not None:
            return sub_end
        nk, nr = tokens[k]
        if nk == "annotation" and not _would_set_in_unsupported(tokens, k, vocabulary_lower):
            j = k + 1
            while j < len(tokens) and not _would_set_in_unsupported(tokens, j, vocabulary_lower):
                if _is_bad_zone_pair(tokens, j):
                    j += 2
                    continue
                jk, jr = tokens[j]
                if (
                    jk == "annotation"
                    or (jk == "unknown" and (not after_sep or _is_zone_text(jr, vocabulary_lower)))
                    or (jk == "other" and _is_zone_other(jr, vocabulary_lower))
                    or (jk == "quoted" and _is_quoted_zone_token(jr, vocabulary_lower))
                    or (jk == "unclosed" and _is_zone_text(jr[1:], vocabulary_lower))
                    or (jk == "array" and _is_zone_array(jr, vocabulary_lower))
                    or (jk == "object" and _is_zone_object(jr, vocabulary_lower))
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
                and not _is_zone_value_at(tokens, k + 2, vocabulary_lower, allow_unsigned_clock=True)
                and not _is_empty_rhs(tokens, k + 2)
            )
        ):
            return k
        return None

    # Phase 3: zone-contradicting tokens that WOULD set `in_unsupported = True` ->
    # refuse the clock AND leave `i = start` so the main loop sets `in_unsupported = True`.
    if tok_kind == "assign":
        return start if _is_zone_value_at(tokens, start + 1, vocabulary_lower) else None
    if tok_kind == "key":
        if _is_empty_wrapper(tok_raw):
            return start if _is_zone_value_at(tokens, start + 1, vocabulary_lower) else None
        key_clean = tok_raw.strip(_ZSPACE_CHARS).lower()
        if key_clean in _ZONE_META_KEYS and key_clean not in vocabulary_lower:
            if _is_zone_value_at(tokens, start + 1, vocabulary_lower, allow_unsigned_clock=True):
                return start
            return None
        if key_clean not in (_LABELS | vocabulary_lower) and _is_zone_text(tok_raw, vocabulary_lower):
            if (
                _is_dangling_rhs(tokens, start + 1)
                or _is_empty_rhs(tokens, start + 1)
                or _is_zone_value_at(
                    tokens,
                    start + 1,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=_zone_key_takes_digit_tail(tok_raw),
                )
            ):
                return start
        return None
    if tok_kind == "opaque_key":
        lhs = _TRAILING_ASSIGN_OPS.sub("", tok_raw.strip(_ZSPACE_CHARS)).strip(_ZSPACE_CHARS)
        if lhs and _is_empty_wrapper(lhs):
            return start if _is_zone_value_at(tokens, start + 1, vocabulary_lower) else None
        lhs_clean = lhs.strip(_ZSPACE_CHARS).lower()
        if lhs_clean in _ZONE_META_KEYS and lhs_clean not in vocabulary_lower:
            if _is_zone_value_at(tokens, start + 1, vocabulary_lower, allow_unsigned_clock=True):
                return start
            return None
        if _is_zone_opaque_key(tok_raw, vocabulary_lower):
            if (
                _is_dangling_rhs(tokens, start + 1)
                or _is_empty_rhs(tokens, start + 1)
                or _is_zone_value_at(
                    tokens,
                    start + 1,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=_zone_key_takes_digit_tail(lhs),
                )
            ):
                return start
        return None
    if start + 1 < len(tokens) and tokens[start + 1][0] == "assign":
        if _is_empty_key(tok_raw) or _is_empty_wrapper_token(tokens[start]):
            return start if _is_zone_value_at(tokens, start + 2, vocabulary_lower) else None
        if tok_kind in ("word", "quoted", "other"):
            key_name = _unquote(tok_raw).strip(_ZSPACE_CHARS).lower()
            if key_name in _ZONE_META_KEYS and key_name not in vocabulary_lower:
                if _is_zone_value_at(tokens, start + 2, vocabulary_lower, allow_unsigned_clock=True):
                    return start
                return None
        if _is_zone_lhs(tokens, start, vocabulary_lower):
            if (
                not _is_real_assignment(tokens, start)
                or _is_empty_rhs(tokens, start + 2)
                or _is_zone_value_at(
                    tokens,
                    start + 2,
                    vocabulary_lower,
                    allow_unsigned_clock=True,
                    allow_digit_tail=(
                        tok_kind in ("word", "quoted", "other")
                        and _zone_key_takes_digit_tail(_unquote(tok_raw))
                    ),
                )
            ):
                return start
        return None
    iana_end = _iana_zone_end(tokens, start, vocabulary_lower)
    if iana_end is not None:
        if tokens[iana_end - 1][0] in ("key", "opaque_key"):
            if (
                not _is_dangling_rhs(tokens, iana_end)
                and not _is_empty_rhs(tokens, iana_end)
                and not _is_zone_value_at(tokens, iana_end, vocabulary_lower, allow_unsigned_clock=True)
            ):
                return None
        elif (
            _is_real_assignment(tokens, iana_end - 1)
            and not _is_empty_rhs(tokens, iana_end + 1)
            and not _is_zone_value_at(tokens, iana_end + 1, vocabulary_lower, allow_unsigned_clock=True)
        ):
            return None
        return start
    if _angle_zone_span_end(tokens, start, vocabulary_lower) is not None:
        return start
    if tok_kind in ("word", "quoted", "other"):
        meta_name = _unquote(tok_raw).strip(_ZSPACE_CHARS).lower()
        if meta_name in _ZONE_META_KEYS and meta_name not in vocabulary_lower:
            if _is_zone_value_at(tokens, start + 1, vocabulary_lower, allow_unsigned_clock=True):
                return start
    if (
        tok_kind == "word"
        and tok_raw.lower() not in (_LABELS | vocabulary_lower)
        and (
            _is_tz_abbrev(tok_raw)
            or _is_compound_zone_name(tok_raw, vocabulary_lower)
            or (
                tok_raw.upper() in ("UTC", "GMT", "Z")
                and start + 1 < len(tokens)
                and _is_bad_zone_continuation(tokens[start + 1])
            )
        )
    ):
        return start
    if tok_kind == "quoted" and _is_quoted_zone_token(tok_raw, vocabulary_lower):
        return start
    return None


class _Receipt:
    def __init__(self, channels):
        self.vocabulary = frozenset(channels)
        self.vocabulary_lower = frozenset(channel.lower() for channel in self.vocabulary)
        self.channels = set()
        self.instants = set()
        self.invalid = False
        self.partial = False
        self.saw_clock_claim = False

    def channel(self, value):
        if isinstance(value, str):
            value = value.strip()
            if value in self.vocabulary:
                self.channels.add(value)
                return
        self.invalid = True

    def clock(self, value):
        self.saw_clock_claim = True
        claim = _clock(value)
        if claim is None:
            self.partial = True
            return False
        instants, invalid = claim
        self.instants.update(instants)
        self.invalid |= invalid
        return True

    def text(self, text, *, clocks_only=False):
        if clocks_only and re.fullmatch(r"""[\s,/'"]*""", text):
            self.saw_clock_claim = True
            self.invalid = True
            return
        tokens = _tokens(_unquote(text))
        if not tokens:
            if clocks_only:
                self.saw_clock_claim = True
                self.invalid = True
            return
        if all(kind == "separator" for kind, _ in tokens):
            self.partial = True
        supported = _CLOCK_LABELS if clocks_only else _LABELS
        in_unsupported = False
        i = 0
        while i < len(tokens):
            kind, raw = tokens[i]
            i += 1
            if kind == "separator":
                continue
            label = None
            explicit_key = False
            if kind == "key":
                label = raw.lower()
                explicit_key = True
            elif kind in ("opaque_key", "assign"):
                label = ""
                explicit_key = True
            elif i < len(tokens) and tokens[i][0] == "assign":
                i += 1
                label = ""
                explicit_key = True
            elif _is_bad_zone_pair(tokens, i - 1):
                i += 1
                self.partial = True
                if clocks_only:
                    in_unsupported = True
                continue
            elif kind in ("word", "quoted"):
                # A quoted identifier can name a field here. Once a field
                # is waiting for a value, the same quoted spelling is literal.
                name = _unquote(raw)
                lowered = name.lower()
                if ((clocks_only or lowered not in self.vocabulary_lower)
                        and re.fullmatch(_COMPOUND_NAME, name, re.I | re.ASCII)):
                    label = lowered
            if label is not None:
                if label not in supported:
                    in_unsupported = True
                if (i == len(tokens) or tokens[i][0] in ("separator", "key", "opaque_key", "assign")
                        or (i + 1 < len(tokens) and tokens[i + 1][0] == "assign")
                        or (not explicit_key and tokens[i][0] == "word" and tokens[i][1].lower() in _LABELS)):
                    self.partial = True
                    continue
                kind, raw = tokens[i]
                i += 1
            elif in_unsupported:
                label = ""
            if kind in ("object", "array"):
                if kind == "object" and label is None and not clocks_only:
                    sub_obj = _Receipt(self.vocabulary)
                    sub_obj.object(raw)
                    if sub_obj.saw_clock_claim:
                        saw_zone = False
                        first_bare_zone_i = None
                        j = i
                        while j < len(tokens):
                            tok_kind, tok_raw = tokens[j]
                            nxt = tokens[j + 1] if j + 1 < len(tokens) else None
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
                        bad_tail = _zone_like_tail_end(tokens, j, self.vocabulary_lower)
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
                    self.channels.update(sub_obj.channels)
                    self.instants.update(sub_obj.instants)
                    self.invalid |= sub_obj.invalid
                    self.partial |= sub_obj.partial
                    self.saw_clock_claim |= sub_obj.saw_clock_claim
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
            if kind in ("unknown", "unclosed"):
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
            quoted_has_clock = False
            if kind == "quoted" and label is None and not clocks_only:
                stripped_q = _strip_quotes(orig_raw)
                if _CLOCK_LABEL.match(stripped_q):
                    quoted_has_clock = True
                elif "{" in stripped_q or _CLOCK_WORD.search(stripped_q):
                    sub_q = _Receipt(self.vocabulary)
                    sub_q.text(_unquote(orig_raw))
                    quoted_has_clock = sub_q.saw_clock_claim
            is_empty_quote = kind == "quoted" and not _strip_quotes(orig_raw)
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
            while attach_zone and i < len(tokens):
                tok_kind, tok_raw = tokens[i]
                nxt = tokens[i + 1] if i + 1 < len(tokens) else None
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
                raw += " " + tok_raw
                i += 1
            bad_tail = (
                _zone_like_tail_end(tokens, i, self.vocabulary_lower, clocks_only=clocks_only)
                if is_clock_value
                else None
            )
            if bad_tail is not None:
                self.saw_clock_claim = True
                i = first_bare_zone_i if first_bare_zone_i is not None else bad_tail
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
                if raw == orig_raw and re.fullmatch(_QUOTED, raw):
                    inner = _unquote(raw)
                    if not inner:
                        if clocks_only:
                            self.saw_clock_claim = True
                            self.invalid = True
                        else:
                            self.partial = True
                    elif clocks_only:
                        sub = _Receipt(self.vocabulary)
                        sub.text(inner, clocks_only=True)
                        self.instants.update(sub.instants)
                        self.invalid |= sub.invalid
                        self.partial |= sub.partial
                        self.saw_clock_claim |= sub.saw_clock_claim
                        if sub.partial and not sub.instants and not sub.invalid:
                            in_unsupported = True
                    else:
                        self.text(inner, clocks_only=False)
                elif clocks_only or _CLOCK_LABEL.match(_strip_quotes(orig_raw)):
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
                    sub = _Receipt(self.vocabulary)
                    sub.text(value, clocks_only=True)
                    if not sub.instants and not sub.invalid and not sub.partial:
                        sub.invalid = True
                    self.instants.update(sub.instants)
                    self.invalid |= sub.invalid
                    self.partial |= sub.partial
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
