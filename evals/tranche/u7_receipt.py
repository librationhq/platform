"""Recognize the assertions in an already retained fictional U7 source field."""
import json
import re
from datetime import date, datetime, time as dt_time, timedelta, timezone


_CHANNEL_LABELS = {"channel", "source_channel", "source"}
_CLOCK_LABELS = {"received", "at"}
_LABELS = _CHANNEL_LABELS | _CLOCK_LABELS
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
    rf"(?:\s*(?P<zone>{_ZONE})|(?!\s*(?:UTC\b|Z\b|[+−-]|\((?!\s*{_BASE_ZONE}\s*\)))))",
    re.I | re.ASCII,
)
_ANNOTATION = re.compile(rf"(?:\s+\(\s*({_BASE_ZONE})\s*\)|\s+({_BASE_ZONE}))$", re.I | re.ASCII)
_BARE_UTC_Z_END = re.compile(r"(?:UTC|Z)$", re.I | re.ASCII)
_UTC_OFFSET = re.compile(rf"UTC\s*{_OFFSET}$", re.I | re.ASCII)
_BAD_ZONE = (
    rf"(?!Z\s+{_OFFSET}(?=$|[\s,/]))"
    rf"(?:UTC|GMT|Z)\s*(?:[+−-]+\s+\d(?:[^\s,/=:'\"({{\[]|:(?=\d))*|[+−-](?:[^\s,/=:'\"({{\[]|:(?=\d))*)"
    rf"(?=$|[\s,/=({{[\'\"]|:(?!\d))"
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
    rf"(?P<other>(?:{_DATE}T|\d{{1,2}}:\d|[+−-]+\d{{1,2}}:\d)(?:[^\s,/({{[:='\"]|:(?=\d))*|[^\s,/({{[:='\"]+)",
    re.I | re.ASCII,
)
_JSON = json.JSONDecoder(object_pairs_hook=list)  # preserves duplicate keys


_ASCII_SPACE = " \t\n\r\f\v"


def _is_delim(ch):
    return ch in _ASCII_SPACE or ch in ",/:="


def _is_key_sep(ch):
    return ch in _ASCII_SPACE or ch in ",/"


def _skip_quoted(text, pos):
    """Advance past a single- or double-quoted span, respecting backslash escapes."""
    quote = text[pos]
    pos += 1
    n = len(text)
    while pos < n:
        ch = text[pos]
        if ch == "\\":
            pos += 2
            continue
        if ch == quote:
            return pos + 1
        pos += 1
    return n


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


def _tokens(text):
    tokens = []
    pos = 0
    while pos < len(text):
        if text[pos] in "{[":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            # An object or array is one value. Claims inside an unsupported
            # value or glued structure cannot spill into the surrounding receipt.
            try:
                value, end = _JSON.raw_decode(text, pos)
            except ValueError:
                if glued_left and tokens:
                    tokens.pop()
                tokens.append(("unknown", text[pos:]))
                break
            glued_right = end < len(text) and not _is_delim(text[end])
            if glued_left or glued_right:
                if glued_left and tokens:
                    tokens.pop()
                end = _consume_glued_run(text, end)
                tokens.append(("unknown", text[pos:end]))
            else:
                kind = "object" if text[pos] == "{" else "array"
                tokens.append((kind, value))
            pos = end
        elif text[pos] == "(":
            glued_left = pos > 0 and not _is_delim(text[pos - 1])
            ann = None if glued_left else _PAREN_ANNOTATION.match(text, pos)
            if ann:
                tokens.append(("annotation", ann[0]))
                pos = ann.end()
            else:
                if glued_left and tokens:
                    tokens.pop()
                end = _consume_paren_group(text, pos)
                tokens.append(("unknown", text[pos:end]))
                pos = end
        else:
            match = _TOKEN.match(text, pos)
            kind, raw = match.lastgroup, match[0]
            if kind == "key":
                glued_left = pos > 0 and not _is_key_sep(text[pos - 1])
                valid_op = match["key_op"].strip() in (":", "=")
                if glued_left:
                    if tokens:
                        tokens.pop()
                    tokens.append(("opaque_key", raw))
                elif not valid_op:
                    tokens.append(("opaque_key", raw))
                else:
                    tokens.append(("key", _unquote(match["key_name"]).lower()))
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
                    if not prev_ok and tokens:
                        tokens.pop()
                    end = _consume_glued_run(text, end)
                    tokens.append(("unknown", text[pos:end]))
                    pos = end
                else:
                    tokens.append((kind, raw))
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
                if not prev_ok and tokens:
                    tokens.pop()
                tokens.append(("unclosed", raw))
                pos = match.end()
            elif kind != "space":
                tokens.append((kind, raw))
                pos = match.end()
            else:
                pos = match.end()
    return tokens


def _unquote(text):
    text = text.strip()
    return text[1:-1].strip() if re.fullmatch(_QUOTED, text) else text


def _strip_quotes(text):
    text = text.strip()
    while re.fullmatch(_QUOTED, text):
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
        annotations.add(_offset(extra[1] or extra[2]))
        text = prefix
    offsets = {_offset(match["zone"])} if match["zone"] else annotations
    try:
        zones = offsets | annotations
        instants = {_utc(match, offset) for offset in offsets if offset is not None}
        return instants, None in zones or len(zones) != 1
    except (ValueError, OverflowError):
        return set(), True


_ZONE_ABBREVS = frozenset({
    "GMT", "EST", "EDT", "CST", "CDT", "MST", "MDT", "PST", "PDT",
    "CET", "CEST", "IST", "BST", "JST",
})
_ZONE_LIKE_OTHER = re.compile(
    rf"^(?:[+−-]|(?:UTC|Z|{'|'.join(sorted(_ZONE_ABBREVS))})(?![A-Za-z_]))",
    re.I | re.ASCII,
)


def _is_bad_zone_continuation(tok):
    return (
        (tok[0] == "other" and tok[1][:1] in "+−-")
        or (tok[0] == "unknown" and tok[1].startswith("("))
    )


def _is_bad_zone_pair(tokens, idx):
    return (
        idx + 1 < len(tokens)
        and tokens[idx][0] == "word"
        and tokens[idx][1].upper() in ("UTC", "GMT", "Z")
        and _is_bad_zone_continuation(tokens[idx + 1])
        and (idx + 2 >= len(tokens) or tokens[idx + 2][0] != "assign")
    )


def _is_well_formed_zone(tokens, idx):
    if idx >= len(tokens):
        return False
    if idx + 1 < len(tokens) and tokens[idx + 1][0] == "assign":
        return False
    tok_kind, tok_raw = tokens[idx]
    if tok_kind == "annotation":
        return True
    if tok_kind == "word" and tok_raw.upper() in ("UTC", "Z"):
        return not _is_bad_zone_pair(tokens, idx)
    return False


def _zone_like_tail_end(tokens, start):
    """If any zone-like malformed fragment, timezone abbreviation, or unattached
    well-formed zone/offset follows a clock's own zone in the same item (before
    any separator, JSON structure, quoted receipt, or supported label), return
    the index past that zone tail; otherwise return None."""
    j = start
    saw_bad = False
    while j < len(tokens):
        if _is_bad_zone_pair(tokens, j):
            saw_bad = True
            j += 2
            continue
        if j + 1 < len(tokens) and tokens[j + 1][0] == "assign":
            break
        tok_kind, tok_raw = tokens[j]
        if (
            tok_kind == "unknown"
            or (tok_kind == "other" and bool(_ZONE_LIKE_OTHER.match(tok_raw)))
            or (tok_kind == "word" and tok_raw.upper() in _ZONE_ABBREVS)
        ):
            saw_bad = True
            j += 1
            continue
        if saw_bad and _is_well_formed_zone(tokens, j):
            j += 1
            continue
        break
    if saw_bad:
        return j
    # Scan the rest of the same item for an unattached well-formed zone/offset
    # (e.g. after `UTC:`, `EST`, or intervening non-label tokens).
    k = start
    last_zone_end = None
    while k < len(tokens):
        tok_kind, tok_raw = tokens[k]
        if tok_kind in ("separator", "object", "array", "quoted", "unclosed", "instant"):
            break
        if tok_kind == "key" and tok_raw in _LABELS:
            break
        if tok_kind == "word" and tok_raw.lower() in _LABELS:
            break
        if _is_bad_zone_pair(tokens, k):
            last_zone_end = k + 2
            k += 2
            continue
        if _is_well_formed_zone(tokens, k):
            last_zone_end = k + 1
            k += 1
            continue
        if (
            (k + 1 >= len(tokens) or tokens[k + 1][0] != "assign")
            and (
                (tok_kind == "other" and bool(_ZONE_LIKE_OTHER.match(tok_raw)))
                or (tok_kind == "word" and tok_raw.upper() in _ZONE_ABBREVS)
            )
        ):
            last_zone_end = k + 1
            k += 1
            continue
        k += 1
    return last_zone_end


class _Receipt:
    def __init__(self, channels):
        self.vocabulary = frozenset(channels)
        self.vocabulary_lower = frozenset(channel.lower() for channel in self.vocabulary)
        self.channels = set()
        self.instants = set()
        self.invalid = False
        self.partial = False

    def channel(self, value):
        if isinstance(value, str):
            value = value.strip()
            if value in self.vocabulary:
                self.channels.add(value)
                return
        self.invalid = True

    def clock(self, value):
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
            self.invalid = True
            return
        tokens = _tokens(_unquote(text))
        if not tokens:
            if clocks_only:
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
                label = raw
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
                    self.object(raw)
                elif (not clocks_only and label in _CHANNEL_LABELS) or label in _CLOCK_LABELS:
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
            attach_zone = (
                kind != "quoted"
                or label is not None
                or clocks_only
                or bool(_CLOCK_LABEL.search(_strip_quotes(raw)))
            )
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
                else:
                    break
                raw += " " + tok_raw
                i += 1
            is_clock_value = (
                kind not in ("unknown", "unclosed")
                and (
                    label in _CLOCK_LABELS
                    or (label is None and (clocks_only or (kind == "quoted" and bool(_CLOCK_LABEL.search(_strip_quotes(orig_raw))))))
                )
            )
            bad_tail = _zone_like_tail_end(tokens, i) if is_clock_value else None
            if bad_tail is not None:
                i = bad_tail
                self.partial = True
                if clocks_only:
                    in_unsupported = True
                continue
            if kind in ("other", "unknown", "unclosed"):
                self.partial = True
                if clocks_only:
                    in_unsupported = True
            elif label in _CLOCK_LABELS:
                if self.clock(raw):
                    in_unsupported = False
            elif label is not None:
                self.partial = True
            elif kind == "quoted":
                if raw == orig_raw and re.fullmatch(_QUOTED, raw):
                    inner = _unquote(raw)
                    if not inner:
                        if clocks_only:
                            self.invalid = True
                        else:
                            self.partial = True
                    else:
                        self.text(inner, clocks_only=clocks_only)
                elif clocks_only or _CLOCK_LABEL.match(_strip_quotes(orig_raw)):
                    self.clock(raw)
                else:
                    self.partial = True
            elif clocks_only:
                self.clock(raw)
            else:
                self.partial = True

    def object(self, pairs):
        for key, value in pairs:
            name = key.strip().lower()
            if name in _CHANNEL_LABELS:
                self.channel(value)
            elif name in _CLOCK_LABELS:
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
